-- Hive Script 07b (Analysis F2): Cancellation Reasons
USE airline_analytics;

WITH total_c AS (
    SELECT COUNT(*) AS total_cancelled
    FROM flights_parquet
    WHERE cancelled = 1
)
SELECT
    COALESCE(NULLIF(TRIM(f.cancellationcode), ''), 'Unknown') AS cancellation_code,
    CASE
        WHEN TRIM(f.cancellationcode) = 'A' THEN 'Carrier'
        WHEN TRIM(f.cancellationcode) = 'B' THEN 'Weather'
        WHEN TRIM(f.cancellationcode) = 'C' THEN 'NAS'
        WHEN TRIM(f.cancellationcode) = 'D' THEN 'Security'
        ELSE 'Unknown/Blank'
    END AS reason_description,
    COUNT(*) AS cancel_count,
    ROUND(100.0 * COUNT(*) / MAX(t.total_cancelled), 2) AS pct_of_cancelled
FROM flights_parquet f
CROSS JOIN total_c t
WHERE f.cancelled = 1
GROUP BY
    COALESCE(NULLIF(TRIM(f.cancellationcode), ''), 'Unknown'),
    CASE
        WHEN TRIM(f.cancellationcode) = 'A' THEN 'Carrier'
        WHEN TRIM(f.cancellationcode) = 'B' THEN 'Weather'
        WHEN TRIM(f.cancellationcode) = 'C' THEN 'NAS'
        WHEN TRIM(f.cancellationcode) = 'D' THEN 'Security'
        ELSE 'Unknown/Blank'
    END
ORDER BY cancel_count DESC;
