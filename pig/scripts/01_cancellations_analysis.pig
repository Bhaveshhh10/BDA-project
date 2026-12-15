-- Pig Script 01: Monthly Cancellation Rate & Cancellation Reasons
-- Operators used: LOAD, FILTER, SPLIT, FOREACH, GROUP, CROSS, ORDER, DISTINCT, UNION

SET job.name 'Pig_01_Cancellations_Analysis';

flights = LOAD '/airline/processed/csv/flights_*.csv'
    USING PigStorage(',')
    AS (
        Year:int, Month:int, DayOfMonth:int, DayOfWeek:int,
        DepTime:int, CRSDepTime:int, ArrTime:int, CRSArrTime:int,
        UniqueCarrier:chararray, FlightNum:int, TailNum:chararray,
        ActualElapsedTime:int, CRSElapsedTime:int, AirTime:int,
        ArrDelay:int, DepDelay:int, Origin:chararray, Dest:chararray,
        Distance:int, TaxiIn:int, TaxiOut:int, Cancelled:int,
        CancellationCode:chararray, Diverted:int,
        CarrierDelay:int, WeatherDelay:int, NASDelay:int,
        SecurityDelay:int, LateAircraftDelay:int
    );

-- Filter valid year/month records
valid_flights = FILTER flights BY Year IS NOT NULL AND Month IS NOT NULL AND Cancelled IS NOT NULL;

-- A1. Year-Month Cancellation Rate
grp_ym = GROUP valid_flights BY (Year, Month);
monthly_ym_cancel = FOREACH grp_ym {
    total = COUNT_STAR(valid_flights);
    cancelled = SUM(valid_flights.Cancelled);
    pct = (total > 0 ? ((double)cancelled * 100.0 / (double)total) : 0.0);
    GENERATE
        group.Year AS Year,
        group.Month AS Month,
        total AS TotalFlights,
        cancelled AS CancelledFlights,
        ROUND(pct * 100.0) / 100.0 AS CancellationPct;
};
ordered_ym_cancel = ORDER monthly_ym_cancel BY Year ASC, Month ASC;

rmf /airline/output/pig/monthly_ym_cancellation_rate;
STORE ordered_ym_cancel INTO '/airline/output/pig/monthly_ym_cancellation_rate' USING PigStorage('\t');

-- A2. Overall Calendar Month (1-12) Cancellation Rate
grp_m = GROUP valid_flights BY Month;
monthly_cancel = FOREACH grp_m {
    total = COUNT_STAR(valid_flights);
    cancelled = SUM(valid_flights.Cancelled);
    pct = (total > 0 ? ((double)cancelled * 100.0 / (double)total) : 0.0);
    GENERATE
        group AS Month,
        total AS TotalFlights,
        cancelled AS CancelledFlights,
        ROUND(pct * 100.0) / 100.0 AS CancellationPct;
};
ordered_m_cancel = ORDER monthly_cancel BY Month ASC;

rmf /airline/output/pig/monthly_cancellation_rate;
STORE ordered_m_cancel INTO '/airline/output/pig/monthly_cancellation_rate' USING PigStorage('\t');

-- B. Cancellation Reasons (using SPLIT and UNION to classify known vs unknown codes)
cancelled_only = FILTER valid_flights BY Cancelled == 1;

SPLIT cancelled_only INTO
    code_a IF CancellationCode == 'A',
    code_b IF CancellationCode == 'B',
    code_c IF CancellationCode == 'C',
    code_d IF CancellationCode == 'D',
    code_other OTHERWISE;

labeled_a = FOREACH code_a GENERATE 'A' AS Code, 'Carrier' AS Reason;
labeled_b = FOREACH code_b GENERATE 'B' AS Code, 'Weather' AS Reason;
labeled_c = FOREACH code_c GENERATE 'C' AS Code, 'NAS' AS Reason;
labeled_d = FOREACH code_d GENERATE 'D' AS Code, 'Security' AS Reason;
labeled_o = FOREACH code_other GENERATE 'Unknown' AS Code, 'Unknown/Blank' AS Reason;

all_labeled = UNION labeled_a, labeled_b, labeled_c, labeled_d, labeled_o;

grp_all = GROUP all_labeled ALL;
total_cancelled_rel = FOREACH grp_all GENERATE COUNT_STAR(all_labeled) AS TotalCancelled;

grp_reason = GROUP all_labeled BY (Code, Reason);
reason_counts = FOREACH grp_reason GENERATE
    group.Code AS Code,
    group.Reason AS Reason,
    COUNT_STAR(all_labeled) AS CancelCount;

reason_with_total = CROSS reason_counts, total_cancelled_rel;
reason_pct = FOREACH reason_with_total GENERATE
    reason_counts::Code AS Code,
    reason_counts::Reason AS Reason,
    reason_counts::CancelCount AS CancelCount,
    ROUND(((double)reason_counts::CancelCount * 100.0 / (double)total_cancelled_rel::TotalCancelled) * 100.0) / 100.0 AS PctOfCancelled;

ordered_reasons = ORDER reason_pct BY CancelCount DESC;

rmf /airline/output/pig/cancellation_reasons;
STORE ordered_reasons INTO '/airline/output/pig/cancellation_reasons' USING PigStorage('\t');

-- Distinct cancellation codes observed
distinct_codes = DISTINCT (FOREACH cancelled_only GENERATE CancellationCode);
rmf /airline/output/pig/distinct_cancel_codes;
STORE distinct_codes INTO '/airline/output/pig/distinct_cancel_codes' USING PigStorage('\t');
