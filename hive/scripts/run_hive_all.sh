#!/usr/bin/env bash
set -euo pipefail

BEELINE="beeline -u jdbc:hive2://localhost:10000 -n hive"
EVIDENCE_DIR="/workspace/evidence/hive"
RESULTS_DIR="/workspace/results/hive"
HIVE_OUT_LOCAL="/workspace/hive/output"

mkdir -p "$EVIDENCE_DIR" "$RESULTS_DIR" "$HIVE_OUT_LOCAL"

if [ "${SKIP_HIVE_LOAD:-0}" != "1" ]; then
    echo "=== Running Hive Script 01: Create Tables, Load Parquet & Verify Partitions ==="
    $BEELINE -f /workspace/hive/scripts/01_create_tables_and_load.sql > "$EVIDENCE_DIR/01_create_tables_and_load.log" 2>&1
    echo "Hive Script 01 completed."
fi

run_query() {
    local sql_file="$1"
    local out_csv="$2"
    local log_file="$3"
    echo "Running $sql_file -> $out_csv ..."
    $BEELINE --outputformat=csv2 --silent=true -f "$sql_file" > "$RESULTS_DIR/$out_csv" 2> "$EVIDENCE_DIR/$log_file"
    cp "$RESULTS_DIR/$out_csv" "$HIVE_OUT_LOCAL/$out_csv"
    echo "  -> $(wc -l < "$RESULTS_DIR/$out_csv") lines"
}

run_query "/workspace/hive/scripts/02_query_A_top5_routes.sql" "A_top5_routes_per_carrier.csv" "02_query_A_top5_routes.log"
run_query "/workspace/hive/scripts/03_query_B_carrier_punctuality.sql" "B_carrier_punctuality.csv" "03_query_B_carrier_punctuality.log"
run_query "/workspace/hive/scripts/04_query_C1_worst_months.sql" "C1_worst_months.csv" "04_query_C1_worst_months.log"
run_query "/workspace/hive/scripts/04_query_C2_worst_hours.sql" "C2_worst_hours.csv" "04_query_C2_worst_hours.log"
run_query "/workspace/hive/scripts/05_query_D_top10_airports.sql" "D_top10_airports.csv" "05_query_D_top10_airports.log"
run_query "/workspace/hive/scripts/06_query_E1_yearly_full.sql" "E1_yearly_full.csv" "06_query_E1_yearly_full.log"
run_query "/workspace/hive/scripts/06_query_E2_yearly_jan_apr.sql" "E2_yearly_jan_apr.csv" "06_query_E2_yearly_jan_apr.log"
run_query "/workspace/hive/scripts/07_query_F1_cancel_monthly.sql" "F1_cancel_monthly.csv" "07_query_F1_cancel_monthly.log"
run_query "/workspace/hive/scripts/07_query_F2_cancel_reasons.sql" "F2_cancel_reasons.csv" "07_query_F2_cancel_reasons.log"

echo "All Hive scripts completed."
