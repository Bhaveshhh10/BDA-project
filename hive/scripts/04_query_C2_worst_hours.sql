-- Hive Script 04b (Analysis C2): Worst Scheduled Departure Hours (CRSDepTime)
USE airline_analytics;

SELECT
    CASE
        WHEN crsdeptime = 2400 THEN 0
        ELSE CAST(FLOOR(crsdeptime / 100) AS INT)
    END AS sched_dep_hour,
    COUNT(*) AS valid_flights,
    ROUND(AVG(arrdelay), 2) AS avg_arr_delay_min,
    ROUND(AVG(depdelay), 2) AS avg_dep_delay_min,
    ROUND(100.0 * SUM(CASE WHEN depdelay > 15 THEN 1 ELSE 0 END) / COUNT(*), 2) AS dep_delayed_over_15m_pct
FROM flights_parquet
WHERE crsdeptime IS NOT NULL
  AND crsdeptime >= 0
  AND crsdeptime <= 2400
  AND (crsdeptime % 100) < 60
  AND depdelay IS NOT NULL
  AND cancelled = 0
GROUP BY
    CASE
        WHEN crsdeptime = 2400 THEN 0
        ELSE CAST(FLOOR(crsdeptime / 100) AS INT)
    END
ORDER BY sched_dep_hour ASC;
