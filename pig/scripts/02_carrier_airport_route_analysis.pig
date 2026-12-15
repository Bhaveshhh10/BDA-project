-- Pig Script 02: Carrier Names, Airport Names, and Route Delay/Cancellation Analysis
-- Operators used: LOAD, FILTER, FOREACH, GROUP, JOIN, ORDER, LIMIT

SET job.name 'Pig_02_Carrier_Airport_Route_Analysis';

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

carriers = LOAD '/airline/reference/carriers_clean.tsv'
    USING PigStorage('\t')
    AS (Code:chararray, Description:chararray);

airports = LOAD '/airline/reference/airports_clean.tsv'
    USING PigStorage('\t')
    AS (iata:chararray, airport:chararray, city:chararray, state:chararray, country:chararray, lat:double, lon:double);

-- C. Carrier-level delay joined with carrier names
valid_arr = FILTER flights BY UniqueCarrier IS NOT NULL AND ArrDelay IS NOT NULL;
grp_carrier = GROUP valid_arr BY UniqueCarrier;
carrier_stats = FOREACH grp_carrier GENERATE
    group AS UniqueCarrier,
    COUNT_STAR(valid_arr) AS ValidFlights,
    ROUND(AVG(valid_arr.ArrDelay) * 100.0) / 100.0 AS AvgArrDelay,
    ROUND(AVG(valid_arr.DepDelay) * 100.0) / 100.0 AS AvgDepDelay;

carrier_joined = JOIN carrier_stats BY UniqueCarrier LEFT OUTER, carriers BY Code;
carrier_named = FOREACH carrier_joined GENERATE
    carrier_stats::UniqueCarrier AS CarrierCode,
    (carriers::Description IS NOT NULL ? carriers::Description : carrier_stats::UniqueCarrier) AS CarrierName,
    carrier_stats::ValidFlights AS ValidFlights,
    carrier_stats::AvgArrDelay AS AvgArrDelay,
    carrier_stats::AvgDepDelay AS AvgDepDelay;

carrier_ordered = ORDER carrier_named BY AvgArrDelay DESC;

rmf /airline/output/pig/carrier_delay_named;
STORE carrier_ordered INTO '/airline/output/pig/carrier_delay_named' USING PigStorage('\t');

-- D & E. Route analysis with origin and destination airport names/cities/states
route_valid = FILTER flights BY Origin IS NOT NULL AND Dest IS NOT NULL AND ArrDelay IS NOT NULL;
grp_route = GROUP route_valid BY (Origin, Dest);
route_agg = FOREACH grp_route GENERATE
    group.Origin AS Origin,
    group.Dest AS Dest,
    COUNT_STAR(route_valid) AS FlightCount,
    ROUND(AVG(route_valid.ArrDelay) * 100.0) / 100.0 AS AvgArrDelay,
    ROUND(AVG(route_valid.DepDelay) * 100.0) / 100.0 AS AvgDepDelay;

-- Filter to routes with at least 1000 flights for statistical reliability
major_routes = FILTER route_agg BY FlightCount >= 1000;

-- Join Origin airport details
join_orig = JOIN major_routes BY Origin LEFT OUTER, airports BY iata;
with_orig = FOREACH join_orig GENERATE
    major_routes::Origin AS Origin,
    (airports::airport IS NOT NULL ? airports::airport : major_routes::Origin) AS OriginAirport,
    (airports::city IS NOT NULL ? airports::city : '') AS OriginCity,
    (airports::state IS NOT NULL ? airports::state : '') AS OriginState,
    major_routes::Dest AS Dest,
    major_routes::FlightCount AS FlightCount,
    major_routes::AvgArrDelay AS AvgArrDelay,
    major_routes::AvgDepDelay AS AvgDepDelay;

-- Join Destination airport details
airports_dest = FOREACH airports GENERATE iata, airport, city, state;
join_dest = JOIN with_orig BY Dest LEFT OUTER, airports_dest BY iata;
routes_named = FOREACH join_dest GENERATE
    with_orig::Origin AS Origin,
    with_orig::OriginAirport AS OriginAirport,
    with_orig::OriginCity AS OriginCity,
    with_orig::OriginState AS OriginState,
    with_orig::Dest AS Dest,
    (airports_dest::airport IS NOT NULL ? airports_dest::airport : with_orig::Dest) AS DestAirport,
    (airports_dest::city IS NOT NULL ? airports_dest::city : '') AS DestCity,
    (airports_dest::state IS NOT NULL ? airports_dest::state : '') AS DestState,
    with_orig::FlightCount AS FlightCount,
    with_orig::AvgArrDelay AS AvgArrDelay,
    with_orig::AvgDepDelay AS AvgDepDelay;

top_delayed_routes = LIMIT (ORDER routes_named BY AvgArrDelay DESC) 25;

rmf /airline/output/pig/top_delayed_routes_named;
STORE top_delayed_routes INTO '/airline/output/pig/top_delayed_routes_named' USING PigStorage('\t');
