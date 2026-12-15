-- Hive Script 04 (Analysis C): Worst Months and Scheduled Departure Hours
USE airline_analytics;

-- C1: Monthly average delays (all available years combined)
SELECT
    month,
    COUNT(*) AS valid_flights,
    ROUND(AVG(arrdelay), 2) AS avg_arr_delay_min,
    ROUND(AVG(depdelay), 2) AS avg_dep_delay_min,
    ROUND(100.0 * SUM(CASE WHEN arrdelay > 15 THEN 1 ELSE 0 END) / COUNT(*), 2) AS delayed_over_15m_pct
FROM flights_parquet
WHERE arrdelay IS NOT NULL AND cancelled = 0
GROUP BY month
ORDER BY avg_arr_delay_min DESC;
