-- Hive Script 05 (Analysis D): Top 10 Airports by Average Departure Delay (>= 10,000 flights)
USE airline_analytics;
SET hive.auto.convert.join=false;

SELECT
    f.origin AS iata,
    COALESCE(a.airport, f.origin) AS airport_name,
    COALESCE(a.city, '') AS city,
    COALESCE(a.state, '') AS state,
    COUNT(*) AS total_departures,
    ROUND(AVG(f.depdelay), 2) AS avg_dep_delay_min,
    ROUND(AVG(f.arrdelay), 2) AS avg_arr_delay_min
FROM flights_parquet f
LEFT JOIN airports_ref a ON f.origin = a.iata
WHERE f.depdelay IS NOT NULL AND f.cancelled = 0
GROUP BY f.origin, COALESCE(a.airport, f.origin), COALESCE(a.city, ''), COALESCE(a.state, '')
HAVING COUNT(*) >= 10000
ORDER BY avg_dep_delay_min DESC
LIMIT 10;
