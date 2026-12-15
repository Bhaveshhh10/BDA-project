-- Hive Script 02: Analytical Queries (A through F)
USE airline_analytics;
SET hive.auto.convert.join=false;

-- A. Top 5 most delayed routes for each carrier (min 100 valid flights per carrier-route)
DROP TABLE IF EXISTS agg_top5_routes_per_carrier;
CREATE TABLE agg_top5_routes_per_carrier
STORED AS PARQUET AS
WITH route_delays AS (
    SELECT
        f.uniquecarrier,
        COALESCE(c.description, f.uniquecarrier) AS carrier_name,
        f.origin,
        f.dest,
        COUNT(*) AS flight_count,
        ROUND(AVG(f.arrdelay), 2) AS avg_arr_delay
    FROM flights_parquet f
    LEFT JOIN carriers_ref c ON f.uniquecarrier = c.code
    WHERE f.arrdelay IS NOT NULL AND f.cancelled = 0
    GROUP BY f.uniquecarrier, COALESCE(c.description, f.uniquecarrier), f.origin, f.dest
    HAVING COUNT(*) >= 100
),
ranked AS (
    SELECT
        uniquecarrier,
        carrier_name,
        origin,
        dest,
        flight_count,
        avg_arr_delay,
        ROW_NUMBER() OVER (PARTITION BY uniquecarrier ORDER BY avg_arr_delay DESC) AS rn
    FROM route_delays
)
SELECT uniquecarrier, carrier_name, origin, dest, flight_count, avg_arr_delay, rn AS rank_in_carrier
FROM ranked
WHERE rn <= 5
ORDER BY uniquecarrier, rank_in_carrier;

SELECT * FROM agg_top5_routes_per_carrier ORDER BY uniquecarrier, rank_in_carrier;
