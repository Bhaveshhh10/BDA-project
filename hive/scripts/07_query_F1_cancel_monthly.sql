-- Hive Script 07 (Analysis F): Cancellation Analysis by Month and Reason
USE airline_analytics;

-- F1: Monthly cancellation rate
SELECT
    year,
    month,
    COUNT(*) AS total_flights,
    SUM(CASE WHEN cancelled = 1 THEN 1 ELSE 0 END) AS cancelled_flights,
    ROUND(100.0 * SUM(CASE WHEN cancelled = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS cancellation_pct
FROM flights_parquet
GROUP BY year, month
ORDER BY year ASC, month ASC;
