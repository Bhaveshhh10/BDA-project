#!/usr/bin/env bash
set -euo pipefail

JAR="/workspace/mapreduce/target/airline-delay-mapreduce-1.0.0.jar"
EVIDENCE_DIR="/workspace/evidence/mapreduce"
RESULTS_DIR="/workspace/results/mapreduce"
BENCH_FILE="/workspace/results/benchmarks/mapreduce_benchmarks.csv"

mkdir -p "$EVIDENCE_DIR" "$RESULTS_DIR" "/workspace/results/benchmarks"
echo "job,dataset,input_path,elapsed_seconds,status" > "$BENCH_FILE"

run_mr() {
    local job_name="$1"
    local main_class="$2"
    local dataset_label="$3"
    local input_path="$4"
    local hdfs_out="$5"
    local local_out="$6"
    local log_file="$7"

    echo "=========================================="
    echo "Running $job_name ($dataset_label)..."
    echo "Input: $input_path | Output: $hdfs_out"
    hdfs dfs -rm -r -f "$hdfs_out" >/dev/null 2>&1 || true

    local start_ts
    start_ts=$(date +%s)
    if hadoop jar "$JAR" "$main_class" "$input_path" "$hdfs_out" 2 >"$log_file" 2>&1; then
        local end_ts elapsed
        end_ts=$(date +%s)
        elapsed=$((end_ts - start_ts))
        echo "  -> SUCCESS in ${elapsed}s (log: $log_file)"
        echo "${job_name},${dataset_label},${input_path},${elapsed},SUCCEEDED" >> "$BENCH_FILE"
        rm -rf "$local_out"
        mkdir -p "$local_out"
        hdfs dfs -get "$hdfs_out/part-r-*" "$local_out/"
    else
        local end_ts elapsed
        end_ts=$(date +%s)
        elapsed=$((end_ts - start_ts))
        echo "  -> FAILED after ${elapsed}s (see $log_file)"
        echo "${job_name},${dataset_label},${input_path},${elapsed},FAILED" >> "$BENCH_FILE"
        return 1
    fi
}

run_mr "Job1_CarrierDelayAvg" "com.airline.delay.CarrierDelayAvg" "sample" \
    "/airline/sample/flights_sample.csv" \
    "/airline/output/mr_job1_sample" \
    "$RESULTS_DIR/sample_job1" \
    "$EVIDENCE_DIR/job1_sample.log"

run_mr "Job2_RouteFlightCount" "com.airline.delay.RouteFlightCount" "sample" \
    "/airline/sample/flights_sample.csv" \
    "/airline/output/mr_job2_sample" \
    "$RESULTS_DIR/sample_job2" \
    "$EVIDENCE_DIR/job2_sample.log"

run_mr "Job1_CarrierDelayAvg" "com.airline.delay.CarrierDelayAvg" "full" \
    "/airline/processed/csv" \
    "/airline/output/mr_job1_full" \
    "$RESULTS_DIR/full_job1" \
    "$EVIDENCE_DIR/job1_full.log"

run_mr "Job2_RouteFlightCount" "com.airline.delay.RouteFlightCount" "full" \
    "/airline/processed/csv" \
    "/airline/output/mr_job2_full" \
    "$RESULTS_DIR/full_job2" \
    "$EVIDENCE_DIR/job2_full.log"

echo "All MapReduce benchmarks finished."
cat "$BENCH_FILE"
