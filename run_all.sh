#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DOCKER_CMD="docker"
if ! command -v docker >/dev/null 2>&1 || ! docker info >/dev/null 2>&1; then
    if command -v docker.exe >/dev/null 2>&1; then
        DOCKER_CMD="docker.exe"
    fi
fi

echo "=== [1/8] Checking raw datasets ==="
for f in 2006.csv.bz2 2007.csv.bz2 2008.csv.bz2 airports.csv carriers.csv; do
    if [ ! -f "$ROOT_DIR/data/raw/$f" ]; then
        echo "ERROR: Missing raw dataset $ROOT_DIR/data/raw/$f"
        exit 1
    fi
done

echo "=== [2/8] Starting Docker Big Data Cluster ==="
"$ROOT_DIR/docker/start.sh"

echo "=== [3/8] Preprocessing & Parquet Conversion ==="
if [ ! -f "$ROOT_DIR/data/processed/parquet/flights_2008.parquet" ]; then
    $DOCKER_CMD exec bda-python-worker python /workspace/python/preprocessing/preprocess_flights.py
    $DOCKER_CMD exec bda-python-worker python /workspace/python/conversion/csv_to_parquet.py
else
    echo "Processed CSVs and Parquet files already exist; skipping preprocessing."
fi

echo "=== [4/8] Uploading Data to HDFS ==="
$DOCKER_CMD exec bda-namenode bash -c "
    hdfs dfs -mkdir -p /airline/raw /airline/processed/csv /airline/reference /airline/reference_tsv/carriers /airline/reference_tsv/airports /airline/sample /airline/output
    hdfs dfs -put -f /workspace/data/raw/*.bz2 /airline/raw/
    hdfs dfs -put -f /workspace/data/raw/airports.csv /workspace/data/raw/carriers.csv /airline/reference/
    hdfs dfs -put -f /workspace/data/processed/csv/flights_*.csv /airline/processed/csv/
    hdfs dfs -put -f /workspace/data/sample/flights_sample.csv /airline/sample/
    hdfs dfs -put -f /workspace/data/reference/carriers_clean.tsv /airline/reference_tsv/carriers/
    hdfs dfs -put -f /workspace/data/reference/airports_clean.tsv /airline/reference_tsv/airports/
    hdfs dfs -put -f /workspace/data/reference/carriers_clean.tsv /workspace/data/reference/airports_clean.tsv /airline/reference/
"

echo "=== [5/8] Running Java MapReduce Benchmarks ==="
$DOCKER_CMD exec bda-namenode /workspace/mapreduce/scripts/run_mapreduce_benchmarks.sh

echo "=== [6/8] Running Apache Pig Scripts ==="
$DOCKER_CMD exec bda-pig-client /workspace/pig/scripts/run_pig_all.sh

echo "=== [7/8] Running Apache Hive Scripts ==="
$DOCKER_CMD exec bda-hiveserver2 /workspace/hive/scripts/run_hive_all.sh

echo "=== [8/8] Generating Visualizations & PDF Report ==="
$DOCKER_CMD exec bda-python-worker python /workspace/python/visualization/generate_charts.py
$DOCKER_CMD exec bda-python-worker python /workspace/report/report_source/generate_report.py

echo "Pipeline completed successfully! Report: $ROOT_DIR/report/BDA_Airline_Delay_Analysis_Report.pdf"
