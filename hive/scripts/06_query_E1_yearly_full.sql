-- Hive Script 06 (Analysis E): Year-wise Delay Trends (Full Period & Fair Jan-Apr Comparison)
USE airline_analytics;

-- E1: Full available period per year (Note: 2008 is Jan-Apr only)
SELECT
    year,
    CASE WHEN year = 2008 THEN 'Jan-Apr Only' ELSE 'Full Year (Jan-Dec)' END AS period_coverage,
    COUNT(*) AS total_flights,
    SUM(CASE WHEN cancelled = 1 THEN 1 ELSE 0 END) AS cancelled_flights,
    ROUND(AVG(CASE WHEN cancelled = 0 THEN arrdelay END), 2) AS avg_arr_delay_min,
    ROUND(AVG(CASE WHEN cancelled = 0 THEN depdelay END), 2) AS avg_dep_delay_min,
    ROUND(100.0 * SUM(CASE WHEN cancelled = 0 AND arrdelay <= 15 THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN cancelled = 0 AND arrdelay IS NOT NULL THEN 1 ELSE 0 END), 0), 2) AS on_time_arr_pct
FROM flights_parquet
GROUP BY year
ORDER BY year ASC;
