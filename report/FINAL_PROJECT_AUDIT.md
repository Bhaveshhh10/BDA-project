# Final Project Audit — BDA End-Semester Project (P6: Airline Delay Analysis)

**Audit Date:** 2026-12-15  
**Workspace:** `/home/bhavesh/BDA_Project` (Ubuntu 24.04 WSL2 + Docker Desktop)  
**Overall Status:** **READY FOR SUBMISSION & DEMONSTRATION (No Remaining Blockers)**

---

## 1. Assignment Requirement Checklist

| Requirement | Status | Verification & Evidence |
|---|---|---|
| Raw datasets preserved (`2006.csv.bz2`, `2007.csv.bz2`, `2008.csv.bz2`, `airports.csv`, `carriers.csv`) | PASS | Verified `bzip2 -t` OK; untouched in `data/raw/` |
| Partial 2008 (Jan–Apr) explicitly documented & handled | PASS | Documented in `README.md`, `preprocessing_summary.json`, Hive `E1`/`E2`, and PDF report |
| Reproducible Docker Big Data environment (Hadoop, HDFS, YARN, MR, Pig, Hive, Postgres) | PASS | 11 containers running in `docker/docker-compose.yml` |
| Data preprocessing & Snappy Parquet conversion + read-back validation | PASS | `16,984,354` rows validated in `data/processed/parquet_validation.json` |
| `bzip2` vs `gzip` technical explanation | PASS | Covered in PDF report Section 6 with project file sizes |
| HDFS directories, upload, `fsck`, replication change, non-default block size | PASS | 2 DataNodes; `-setrep 2->1->2` & 64 MB block demo in `evidence/hdfs/` |
| Java MapReduce Job 1 (`CarrierDelayAvg`) with Combiner, Partitioner, Counters | PASS | `DelaySumCountWritable`, `DelaySumCountCombiner`, `CarrierPartitioner`, `FlightCounters` |
| Java MapReduce Job 2 (`RouteFlightCount`) | PASS | `Origin-Dest, Year, Month` flight counts |
| Sample vs. Full MapReduce benchmarks | PASS | Sample (`21s`/`22s`) vs Full (`56s`/`62s`) in `results/benchmarks/mapreduce_benchmarks.csv` |
| Apache Pig scripts (>=6 operators, cancellations, carrier/airport joins, routes) | PASS | 2 scripts (`11` operators used) executed on YARN; 6 TSVs in `results/pig/` |
| Apache Hive DB, external/managed/partitioned/Parquet tables, joins, queries A–F | PASS | `airline_analytics.flights_parquet` (28 partitions); 9 CSVs in `results/hive/` |
| All 5 project questions answered with real outputs | PASS | Answered in PDF report Section 10 using actual Hive/Pig outputs |
| >=3 Visualizations from actual outputs | PASS | 5 PNG charts in `results/charts/` via `python/visualization/generate_charts.py` |
| Genuine Web UI screenshots & execution logs | PASS | Screenshots for ports `9870`, `8088`, `19888`, `10002` + logs in `evidence/` |
| Final PDF report, `README.md`, `run_all.sh` | PASS | `report/BDA_Airline_Delay_Analysis_Report.pdf`, `README.md`, `run_all.sh` |

---

## 2. Infrastructure Status & Root-Cause Fix

- **Root Cause Fixed (`bda-resourcemanager` unhealthy):**  
  Setting `yarn.resourcemanager.hostname=resourcemanager` in `docker/hadoop/yarn-site.xml` caused YARN's Jetty HTTP server to bind only to the container's bridge IP (`172.18.0.9:8088`), leaving `127.0.0.1:8088` unbound and causing the container health check (`curl -sf http://localhost:8088/cluster`) to fail.  
  **Fix:** Added `<property><name>yarn.resourcemanager.bind-host</name><value>0.0.0.0</value></property>` to `docker/hadoop/yarn-site.xml` and restarted `bda-resourcemanager`.  
  **Verification:** `bda-resourcemanager` is now `healthy`, `http://localhost:8088/ws/v1/cluster/info` returns HTTP `200`, and `nodemanager:41469` is `RUNNING`.

- **Container Health Summary (Verified):**
  - `bda-namenode`: Up, `(healthy)` — port `9870` HTTP 200
  - `bda-datanode1` & `bda-datanode2`: Up — 2 live DataNodes
  - `bda-resourcemanager`: Up, `(healthy)` — port `8088` HTTP 200
  - `bda-nodemanager`: Up — `RUNNING`
  - `bda-historyserver`: Up — port `19888` HTTP 200
  - `bda-postgres-metastore`: Up, `(healthy)`
  - `bda-hive-metastore` & `bda-hiveserver2`: Up — port `10002` HTTP 200
  - `bda-pig-client` & `bda-python-worker`: Up

---

## 3. Tests Executed & Analytical Cross-Audit Outcomes

1. **HDFS Integrity:** `hdfs fsck /airline` returned `HEALTHY` (0 missing, 0 corrupt, 0 under-replicated blocks).
2. **Row Count Consistency:** `16,984,354` total rows match identically across `preprocessing_summary.json`, `parquet_validation.json`, and Hive `E1_yearly_full.csv` (`2006`: `7,141,922`; `2007`: `7,453,215`; `2008`: `2,389,217`).
3. **MapReduce vs. Hive Cross-Check (21 Carriers):** `max_count_diff = 0`, `max_avg_diff = 0.0000` min between `results/mapreduce/full_job1/part-r-*` and `results/hive/B_carrier_punctuality.csv`.
4. **Pig vs. Hive Cancellation Cross-Check:** Identical total cancellations (`347,124`) across `results/pig/cancellation_reasons.tsv` and `results/hive/F2_cancel_reasons.csv` (`A`: 42.78%, `B`: 36.18%, `C`: 20.98%, `D`: 0.06%).
5. **Airport Threshold Check:** All 10 airports in `results/hive/D_top10_airports.csv` have `>= 10,000` departures (minimum `15,822`).
6. **Top 5 Routes per Carrier:** `results/hive/A_top5_routes_per_carrier.csv` verified with 105 data rows (21 carriers × 5 routes).

---

## 4. Known Limitations

- **Partial 2008 Dataset:** The Harvard Dataverse `2008.csv.bz2` file covers January–April (months 1–4) only; full-year 2008 metrics are unavailable.
- **Single-Host Resource Allocation:** YARN NodeManager is configured with `3072 MB` RAM and `4` vCores to run safely on a student laptop.
- **Hive Reduce-Side Joins:** `hive.auto.convert.join=false` is used in join queries to avoid local MapJoin (`MapredLocalTask`) memory failures in MR mode.

---

## 5. Key Files Generated / Updated

- `docker/hadoop/yarn-site.xml` (added `yarn.resourcemanager.bind-host=0.0.0.0`)
- `evidence/hdfs/namenode_ui_overview.png`, `evidence/hdfs/namenode_ui_datanodes.png`
- `evidence/mapreduce/yarn_resourcemanager_ui.png`, `evidence/mapreduce/jobhistory_ui.png`, `evidence/mapreduce/verify_ui_run.log`
- `evidence/hive/hiveserver2_ui.png`
- `report/report_source/generate_report.py` (updated to embed Web UI screenshots)
- `report/BDA_Airline_Delay_Analysis_Report.pdf` (regenerated)
- `report/FINAL_PROJECT_AUDIT.md` (this audit report)

## 6. Remaining Blockers

**None.** All services, datasets, jobs, queries, charts, screenshots, and reports are verified and ready for demonstration.
