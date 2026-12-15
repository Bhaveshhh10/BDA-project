-- Hive Script 01: Database, External Tables, Managed Partitioned Parquet Table, and Partition Loading
CREATE DATABASE IF NOT EXISTS airline_analytics;
USE airline_analytics;

-- 1. External Reference Table: Carriers
DROP TABLE IF EXISTS carriers_ref;
CREATE EXTERNAL TABLE carriers_ref (
    code STRING,
    description STRING
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/airline/reference_tsv/carriers';

-- 2. External Reference Table: Airports
DROP TABLE IF EXISTS airports_ref;
CREATE EXTERNAL TABLE airports_ref (
    iata STRING,
    airport STRING,
    city STRING,
    state STRING,
    country STRING,
    lat DOUBLE,
    lon DOUBLE
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/airline/reference_tsv/airports';

-- 3. External Staging Table: Cleaned Flight CSVs
DROP TABLE IF EXISTS flights_staging_ext;
CREATE EXTERNAL TABLE flights_staging_ext (
    year INT,
    month INT,
    dayofmonth INT,
    dayofweek INT,
    deptime INT,
    crsdeptime INT,
    arrtime INT,
    crsarrtime INT,
    uniquecarrier STRING,
    flightnum INT,
    tailnum STRING,
    actualelapsedtime INT,
    crselapsedtime INT,
    airtime INT,
    arrdelay INT,
    depdelay INT,
    origin STRING,
    dest STRING,
    distance INT,
    taxiin INT,
    taxiout INT,
    cancelled INT,
    cancellationcode STRING,
    diverted INT,
    carrierdelay INT,
    weatherdelay INT,
    nasdelay INT,
    securitydelay INT,
    lateaircraftdelay INT
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/airline/processed/csv';

-- 4. Managed Partitioned Parquet Table
DROP TABLE IF EXISTS flights_parquet;
CREATE TABLE flights_parquet (
    dayofmonth INT,
    dayofweek INT,
    deptime INT,
    crsdeptime INT,
    arrtime INT,
    crsarrtime INT,
    uniquecarrier STRING,
    flightnum INT,
    tailnum STRING,
    actualelapsedtime INT,
    crselapsedtime INT,
    airtime INT,
    arrdelay INT,
    depdelay INT,
    origin STRING,
    dest STRING,
    distance INT,
    taxiin INT,
    taxiout INT,
    cancelled INT,
    cancellationcode STRING,
    diverted INT,
    carrierdelay INT,
    weatherdelay INT,
    nasdelay INT,
    securitydelay INT,
    lateaircraftdelay INT
)
PARTITIONED BY (year INT, month INT)
STORED AS PARQUET
TBLPROPERTIES ('parquet.compression'='SNAPPY');

SET hive.exec.dynamic.partition=true;
SET hive.exec.dynamic.partition.mode=nonstrict;
SET hive.exec.max.dynamic.partitions=2000;
SET hive.exec.max.dynamic.partitions.pernode=500;

INSERT OVERWRITE TABLE flights_parquet PARTITION (year, month)
SELECT
    dayofmonth, dayofweek, deptime, crsdeptime, arrtime, crsarrtime,
    uniquecarrier, flightnum, tailnum, actualelapsedtime, crselapsedtime,
    airtime, arrdelay, depdelay, origin, dest, distance, taxiin, taxiout,
    cancelled, cancellationcode, diverted, carrierdelay, weatherdelay,
    nasdelay, securitydelay, lateaircraftdelay,
    year, month
FROM flights_staging_ext
WHERE year IS NOT NULL AND month IS NOT NULL;

SHOW TABLES;
SHOW PARTITIONS flights_parquet;
SELECT year, month, COUNT(*) AS flight_count
FROM flights_parquet
GROUP BY year, month
ORDER BY year, month;
