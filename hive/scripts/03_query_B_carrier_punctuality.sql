-- Hive Script 03 (Analysis B): Carrier Punctuality
-- On-time arrival defined as ArrDelay <= 15 minutes
USE airline_analytics;
SET hive.auto.convert.join=false;

SELECT
    f.uniquecarrier AS carrier_code,
    COALESCE(c.description, f.uniquecarrier) AS carrier_name,
    COUNT(*) AS valid_flights,
    ROUND(AVG(f.arrdelay), 2) AS avg_arr_delay_min,
    ROUND(AVG(f.depdelay), 2) AS avg_dep_delay_min,
    ROUND(100.0 * SUM(CASE WHEN f.arrdelay <= 15 THEN 1 ELSE 0 END) / COUNT(*), 2) AS on_time_arr_pct
FROM flights_parquet f
LEFT JOIN carriers_ref c ON f.uniquecarrier = c.code
WHERE f.arrdelay IS NOT NULL AND f.cancelled = 0
GROUP BY f.uniquecarrier, COALESCE(c.description, f.uniquecarrier)
ORDER BY avg_arr_delay_min ASC;
