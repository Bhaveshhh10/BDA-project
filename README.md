# P6: Airline Delay Analysis — Big Data Analytics End-Semester Project

End-to-end distributed Big Data Analytics pipeline analysing **16,984,354** US commercial flight records (2006, 2007, and January–April 2008) using **Docker, Apache Hadoop 3.3.6 (HDFS & YARN), Java 8 MapReduce, Apache Pig 0.17.0, Apache Hive 4.0.0, Parquet, and Python**.

> **Important Dataset Limitation:** The 2008 dataset (`2008.csv.bz2`) contains **January–April only** (months 1–4). All year-over-year comparisons explicitly separate partial 2008 from full-year 2006–2007 and include a fair January–April comparison across all three years.

> **GitHub Storage Note:** Source code, scripts, configurations, charts, screenshots, small analytical CSV/TSV outputs, and the final PDF report are stored in GitHub. Large raw `.csv.bz2` files, cleaned CSVs, and Parquet files are excluded via `.gitignore` and are downloaded/generated locally using `scripts/download_data.sh` and the preprocessing pipeline.

---

## 1. Project Overview & Objectives

Commercial flight delays and cancellations create major operational and passenger costs. This project implements a complete, reproducible Big Data workflow to:
1. Deploy a containerized multi-node Hadoop 3.3.6 + YARN + Hive 4.0.0 + Pig 0.17.0 cluster.
2. Manage distributed storage in HDFS (replication factor tuning and non-default block sizing).
3. Preprocess raw bzip2 CSV datasets and convert them into validated Snappy-compressed Parquet.
4. Implement Java 8 MapReduce jobs using a custom `Writable`, `Combiner`, `Partitioner`, and `Counters`.
5. Execute Apache Pig relational dataflows and Apache Hive analytical queries over a dynamic-partitioned Parquet warehouse.
6. Benchmark sample (1%) vs. full-dataset execution and generate publication-ready visualizations and a PDF report.

---

## 2. Technologies Used & Architecture

| Component | Version / Image | Role |
|---|---|---|
| **HDFS** | `apache/hadoop:3.3.6` | `namenode` + 2 DataNodes (`datanode1`, `datanode2`) |
| **YARN & MapReduce** | `apache/hadoop:3.3.6` | `resourcemanager`, `nodemanager` (3072 MB, 4 vCores), `historyserver` |
| **Apache Hive** | `apache/hive:4.0.0` + PostgreSQL 15 | `hive-metastore`, `hiveserver2` (Beeline JDBC + PostgreSQL JDBC) |
| **Apache Pig** | `0.17.0` on Hadoop 3.3.6 | `pig-client` executing Pig Latin scripts in MapReduce mode on YARN |
| **Java MapReduce** | Java 8 + Maven (`hadoop-client 3.3.6`) | `CarrierDelayAvg` & `RouteFlightCount` |
| **Python Analytics** | `python:3.11-slim` (`python-worker`) | Pandas, PyArrow (Parquet), Matplotlib, Seaborn, ReportLab |

---

## 3. Repository Directory Structure

```text
BDA_Project/
├── data/
│   ├── raw/                  # Raw Harvard Dataverse .bz2 & reference CSVs (downloaded locally)
│   ├── sample/               # 1% deterministic sample (generated locally)
│   ├── processed/            # Cleaned CSVs, Parquet files (generated locally), & validation JSONs
│   └── reference/            # Clean tab-separated carriers & airports lookup files
├── docker/
│   ├── docker-compose.yml    # 11-container Big Data stack
│   ├── Dockerfiles/          # Dockerfile.hive, Dockerfile.pig, Dockerfile.python
│   ├── hadoop/               # core-site.xml, hdfs-site.xml, yarn-site.xml, mapred-site.xml
│   ├── hive/                 # hive-site.xml & PostgreSQL JDBC driver
│   ├── start.sh / stop.sh    # Cluster startup & shutdown helpers
├── mapreduce/                # Maven Java 8 project (pom.xml, src/, scripts/)
├── pig/                      # Pig 0.17.0 scripts & exported TSV outputs
├── hive/                     # HiveQL DDL, dynamic partition load, & analytical queries A–F
├── python/                   # Preprocessing, Parquet conversion, & visualization scripts
├── scripts/
│   ├── download_data.sh      # Automated Harvard Dataverse download & bzip2 verification
│   └── setup_project.sh      # First-time onboarding setup script
├── results/                  # MapReduce, Pig, Hive outputs, 5 PNG charts, & benchmarks
├── evidence/                 # Captured logs & genuine Web UI PNG screenshots
├── report/
│   ├── BDA_Airline_Delay_Analysis_Report.pdf
│   ├── FINAL_PROJECT_AUDIT.md
│   └── report_source/generate_report.py
├── requirements.txt
└── run_all.sh                # Full end-to-end execution script
```

---

## 4. Prerequisites & Installation

Teammates **do not** need local Hadoop, Hive, Pig, Java, Maven, or PostgreSQL installations—everything runs inside Docker containers:
- **OS:** Windows 10/11 with **WSL2 (Ubuntu 24.04)**, or native Linux/macOS.
- **Docker:** **Docker Desktop** (with WSL2 integration enabled on Windows) and Docker Compose v2+.
- **CLI Tools (WSL/Linux):** `git`, `curl`, `bzip2`, `bash`.
- **Hardware:** Minimum **8 GB RAM** allocated to Docker (10+ GB recommended), **4+ CPU cores**, and **~15 GB free disk space**.

---

## 5. Dataset Source & Download Instructions

Datasets originate from the **Harvard Dataverse Airline On-Time Performance** repository (`DOI: 10.7910/DVN/HG7NV7`):
- `2006.csv.bz2` (110 MB, 7,141,922 rows)
- `2007.csv.bz2` (116 MB, 7,453,215 rows)
- `2008.csv.bz2` (38 MB, 2,389,217 rows — **January–April only**)
- `airports.csv` (239 KB, 3,376 airports)
- `carriers.csv` (43 KB, 1,491 carriers)

Run the automated download script:
```bash
chmod +x scripts/download_data.sh
./scripts/download_data.sh
```
The script skips files that already exist and pass validation, rejects HTML error pages, and verifies `.bz2` archives.

---

## 6. Dataset Integrity Verification

To manually verify compressed dataset integrity at any time:
```bash
bzip2 -t data/raw/2006.csv.bz2 data/raw/2007.csv.bz2 data/raw/2008.csv.bz2 && echo "All bzip2 archives OK"
```

---

## 7. Docker Setup (First-Time Onboarding)

Run the one-command onboarding script (checks prerequisites, downloads missing datasets, builds images, and starts all 11 containers without destroying existing volumes):
```bash
chmod +x scripts/setup_project.sh
./scripts/setup_project.sh
```
Or start/stop the cluster directly:
```bash
./docker/start.sh
# Check container health:
docker compose -f docker/docker-compose.yml ps
# Stop safely (preserves HDFS & Metastore volumes):
./docker/stop.sh
```

**Web UIs:**
- HDFS NameNode: http://localhost:9870
- YARN ResourceManager: http://localhost:8088
- MapReduce JobHistory: http://localhost:19888
- HiveServer2 UI: http://localhost:10002

---

## 8. Data Preprocessing & Parquet Conversion

Clean the raw `.bz2` files, generate the 1% deterministic sample (`169,843` rows), and convert to validated Snappy Parquet:
```bash
docker exec bda-python-worker python /workspace/python/preprocessing/preprocess_flights.py
docker exec bda-python-worker python /workspace/python/conversion/csv_to_parquet.py
```

---

## 9. Hadoop & HDFS Setup

Create HDFS directories, upload datasets, and verify cluster health:
```bash
docker exec bda-namenode bash -c "
  hdfs dfs -mkdir -p /airline/raw /airline/processed/csv /airline/reference /airline/reference_tsv/carriers /airline/reference_tsv/airports /airline/sample /airline/output
  hdfs dfs -put -f /workspace/data/raw/*.bz2 /airline/raw/
  hdfs dfs -put -f /workspace/data/processed/csv/flights_*.csv /airline/processed/csv/
  hdfs dfs -put -f /workspace/data/sample/flights_sample.csv /airline/sample/
  hdfs dfs -put -f /workspace/data/reference/carriers_clean.tsv /airline/reference_tsv/carriers/
  hdfs dfs -put -f /workspace/data/reference/airports_clean.tsv /airline/reference_tsv/airports/
  hdfs dfs -put -f /workspace/data/reference/carriers_clean.tsv /workspace/data/reference/airports_clean.tsv /airline/reference/
  hdfs fsck /airline
"
```

---

## 10. Java MapReduce Execution

Build the Java 8 JAR using the Maven Docker image and run both jobs (`CarrierDelayAvg` and `RouteFlightCount`) on sample and full datasets:
```bash
docker run --rm -v "$(pwd)/mapreduce:/usr/src/mymaven" -w /usr/src/mymaven maven:3.9.6-eclipse-temurin-8 mvn -q clean package
docker exec bda-namenode /workspace/mapreduce/scripts/run_mapreduce_benchmarks.sh
```

---

## 11. Apache Pig Execution

Run both Pig 0.17.0 scripts in MapReduce mode on YARN and export TSV results:
```bash
docker exec bda-pig-client /workspace/pig/scripts/run_pig_all.sh
```

---

## 12. Apache Hive Setup & Analytical Queries

Create `airline_analytics`, load all 28 dynamic `(year, month)` partitions into `flights_parquet`, and execute queries A–F:
```bash
docker exec bda-hiveserver2 /workspace/hive/scripts/run_hive_all.sh
```
*(To re-run only the analytical queries without reloading partitions, pass `-e SKIP_HIVE_LOAD=1`.)*

---

## 13. Chart Generation

Generate all 5 PNG charts from the Hive and Pig outputs:
```bash
docker exec bda-python-worker python /workspace/python/visualization/generate_charts.py
```

---

## 14. Report Generation

Regenerate [BDA_Airline_Delay_Analysis_Report.pdf](report/BDA_Airline_Delay_Analysis_Report.pdf) from the actual results, benchmarks, charts, and screenshots:
```bash
docker exec bda-python-worker python /workspace/report/report_source/generate_report.py
```

Or run the entire end-to-end pipeline in one command:
```bash
./run_all.sh
```

---

## 15. Troubleshooting

- **ResourceManager `8088` connection refused inside container:** Ensure `yarn.resourcemanager.bind-host` is set to `0.0.0.0` in `docker/hadoop/yarn-site.xml`.
- **Hive Join `MapredLocalTask` error:** `SET hive.auto.convert.join=false;` is already configured in join scripts to use reliable reduce-side joins on YARN.
- **Docker command not found in WSL:** Ensure Docker Desktop's **WSL Integration** is enabled for `Ubuntu-24.04` (the project scripts also fall back to `docker.exe` automatically).

---

## 16. Team Collaboration Workflow

> **Code vs. Datasets:** Cloning from GitHub downloads **source code, configurations, scripts, results, and the PDF report** (~5 MB). Raw `.bz2` and Parquet datasets (~2 GB total) are **not** stored in GitHub and must be fetched locally via `./scripts/download_data.sh`.

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Bhaveshhh10/BDA-project.git
   cd BDA-project
   ```
2. **Run first-time setup (downloads datasets & starts cluster):**
   ```bash
   ./scripts/setup_project.sh
   ```
3. **Create a feature branch before making changes:**
   ```bash
   git checkout -b feature/<your-name>-<topic>
   ```
4. **Test your changes, then stage, commit, and push:**
   ```bash
   git status
   git add <modified-files>
   git commit -m "Describe your change"
   git push -u origin feature/<your-name>-<topic>
   ```
5. **Open a Pull Request** against `main` on GitHub for team review.
