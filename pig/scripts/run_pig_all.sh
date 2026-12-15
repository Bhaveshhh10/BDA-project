#!/usr/bin/env bash
set -euo pipefail

EVIDENCE_DIR="/workspace/evidence/pig"
RESULTS_DIR="/workspace/results/pig"
PIG_OUT_LOCAL="/workspace/pig/output"

mkdir -p "$EVIDENCE_DIR" "$RESULTS_DIR" "$PIG_OUT_LOCAL"

echo "=== Running Pig Script 01: Cancellations Analysis ==="
pig -x mapreduce -f /workspace/pig/scripts/01_cancellations_analysis.pig > "$EVIDENCE_DIR/pig_01_cancellations.log" 2>&1
echo "Pig Script 01 completed."

echo "=== Running Pig Script 02: Carrier, Airport & Route Analysis ==="
pig -x mapreduce -f /workspace/pig/scripts/02_carrier_airport_route_analysis.pig > "$EVIDENCE_DIR/pig_02_carrier_airport_route.log" 2>&1
echo "Pig Script 02 completed."

# Export Pig results from HDFS to results/pig and pig/output
for dir in monthly_ym_cancellation_rate monthly_cancellation_rate cancellation_reasons distinct_cancel_codes carrier_delay_named top_delayed_routes_named; do
    hdfs dfs -getmerge "/airline/output/pig/${dir}/part-*" "${RESULTS_DIR}/${dir}.tsv"
    cp "${RESULTS_DIR}/${dir}.tsv" "${PIG_OUT_LOCAL}/${dir}.tsv"
    echo "Exported ${dir}.tsv ($(wc -l < "${RESULTS_DIR}/${dir}.tsv") lines)"
done
