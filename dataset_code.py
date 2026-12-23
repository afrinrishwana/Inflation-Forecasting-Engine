"""
Inflation Forecasting Engine - Data cleaning script
Reads the 4 raw FRED files, merges them by month, calculates MoM / YoY
and saves cleaned_data/inflation_economic_indicators.csv

Folder structure needed (script can be in the main folder):
    Inflation_Forecasting_Engine/
        dataset_code.py
        raw_data/      CPIAUCSL.csv, FEDFUNDS.csv, UNRATE.csv, WTISPLC.csv,
                       CPIAUCSL_2014.csv, WTISPLC_2014.csv
        cleaned_data/
"""
from pathlib import Path
import pandas as pd

# ---- Folder paths (works on any laptop, no fixed D:\ path needed) ----
BASE = Path(__file__).resolve().parent
if not (BASE / "raw_data").exists():          # if script is inside a sub-folder
    BASE = BASE.parent
RAW = BASE / "raw_data"
OUT = BASE / "cleaned_data"
OUT.mkdir(exist_ok=True)

needed = ["CPIAUCSL.csv", "FEDFUNDS.csv", "UNRATE.csv", "WTISPLC.csv",
          "CPIAUCSL_2014.csv", "WTISPLC_2014.csv"]
missing = [f for f in needed if not (RAW / f).exists()]
if missing:
    raise SystemExit(f"These files are missing in raw_data folder: {missing}")

# 1. Read the raw FRED files (raw files are never modified)
def read(name):
    return pd.read_csv(RAW / name, parse_dates=["observation_date"])

cpi, fed, unr, wti = read("CPIAUCSL.csv"), read("FEDFUNDS.csv"), read("UNRATE.csv"), read("WTISPLC.csv")
cpi14, wti14 = read("CPIAUCSL_2014.csv"), read("WTISPLC_2014.csv")   # 2014 data: only to calculate 2015 MoM/YoY

# 2. Merge by month (outer join so no month is lost)
df = (cpi.merge(fed, on="observation_date", how="outer")
         .merge(unr, on="observation_date", how="outer")
         .merge(wti, on="observation_date", how="outer"))
df = df.rename(columns={"observation_date": "date", "CPIAUCSL": "cpi",
                        "FEDFUNDS": "fed_funds_rate", "UNRATE": "unemployment_rate",
                        "WTISPLC": "wti_oil_price"})
df = df.sort_values("date").reset_index(drop=True)

# 3. CPI MoM (vs previous month) and YoY (vs same month last year = inflation rate)
cpi14 = cpi14.rename(columns={"observation_date": "date", "CPIAUCSL": "cpi"})
full = pd.concat([cpi14, df[["date", "cpi"]]]).sort_values("date").reset_index(drop=True)
full["cpi_mom_pct"] = (full["cpi"].pct_change(1) * 100).round(2)
full["cpi_yoy_pct"] = (full["cpi"].pct_change(12) * 100).round(2)
df = df.merge(full[["date", "cpi_mom_pct", "cpi_yoy_pct"]], on="date", how="left")

# 4. Extra columns
df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month
df["month_name"] = df["date"].dt.strftime("%b")
df["quarter"] = "Q" + df["date"].dt.quarter.astype(str)
df["real_interest_rate"] = (df["fed_funds_rate"] - df["cpi_yoy_pct"]).round(2)

wti14 = wti14.rename(columns={"observation_date": "date", "WTISPLC": "wti_oil_price"})
wfull = pd.concat([wti14, df[["date", "wti_oil_price"]]]).sort_values("date").reset_index(drop=True)
wfull["wti_mom_pct"] = (wfull["wti_oil_price"].pct_change() * 100).round(2)
df = df.merge(wfull[["date", "wti_mom_pct"]], on="date", how="left")

df["inflation_category"] = pd.cut(df["cpi_yoy_pct"], [-100, 2, 4, 100],
        labels=["Low (<=2%)", "Moderate (2-4%)", "High (>4%)"]).astype(object)

# Missing months are NOT estimated; they stay blank with a note
df["data_note"] = ""
df.loc[df["cpi"].isna() | df["unemployment_rate"].isna(), "data_note"] = \
    "Source value not published by FRED; left blank (not estimated)"

# 5. Save
df["date"] = df["date"].dt.strftime("%Y-%m-%d")
cols = ["date", "year", "month", "month_name", "quarter", "cpi", "cpi_mom_pct", "cpi_yoy_pct",
        "fed_funds_rate", "real_interest_rate", "unemployment_rate", "wti_oil_price",
        "wti_mom_pct", "inflation_category", "data_note"]
df[cols].to_csv(OUT / "inflation_economic_indicators.csv", index=False)
print("Saved:", OUT / "inflation_economic_indicators.csv", "| rows, columns =", df[cols].shape)