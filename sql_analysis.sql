SELECT `year`, AVG(cpi_yoy_pct) AS avg_inflation
FROM inflation_analytics.economic_indicators_final
GROUP BY `year`;
SELECT `year`,
       ROUND(AVG(cpi_yoy_pct), 2) AS avg_inflation,
       ROUND(AVG(fed_funds_rate), 2) AS avg_interest
FROM inflation_analytics.economic_indicators_final
GROUP BY `year`;
SELECT
    `year`,
    ROUND(AVG(cpi_yoy_pct), 2) AS avg_inflation,
    ROUND(AVG(unemployment_rate), 2) AS avg_unemployment
FROM inflation_analytics.economic_indicators_final
GROUP BY `year`
ORDER BY `year`;
SELECT
    `year`,
    ROUND(AVG(cpi_yoy_pct), 2) AS avg_inflation,
    ROUND(AVG(wti_oil_price), 2) AS avg_oil_price
FROM inflation_analytics.economic_indicators_final
GROUP BY `year`
ORDER BY `year`;
-- Top 5 high inflation months
SELECT `year`, month_name, cpi_yoy_pct
FROM inflation_analytics.economic_indicators_final
WHERE cpi_yoy_pct IS NOT NULL
ORDER BY cpi_yoy_pct DESC
LIMIT 5;

-- Top 5 low inflation months
SELECT `year`, month_name, cpi_yoy_pct
FROM inflation_analytics.economic_indicators_final
WHERE cpi_yoy_pct IS NOT NULL
ORDER BY cpi_yoy_pct ASC
LIMIT 5;