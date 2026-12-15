-- Hive Script 06b (Analysis E2): Fair Jan-Apr Comparison Across 2006, 2007, 2008
USE airline_analytics;

SELECT
    year,
    'Jan-Apr (Months 1-4)' AS period_coverage,
    COUNT(*) AS total_flights,
    SUM(CASE WHEN cancelled = 1 THEN 1 ELSE 0 END) AS cancelled_flights,
    ROUND(100.0 * SUM(CASE WHEN cancelled = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS cancellation_pct,
    ROUND(AVG(CASE WHEN cancelled = 0 THEN arrdelay END), 2) AS avg_arr_delay_min,
    ROUND(AVG(CASE WHEN cancelled = 0 THEN depdelay END), 2) AS avg_dep_delay_min,
    ROUND(100.0 * SUM(CASE WHEN cancelled = 0 AND arrdelay <= 15 THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN cancelled = 0 AND arrdelay IS NOT NULL THEN 1 ELSE 0 END), 0), 2) AS on_time_arr_pct
FROM flights_parquet
WHERE month BETWEEN 1 AND 4
GROUP BY year
ORDER BY year ASC;
