"""Central configuration and path registry for the Airline Intelligence dashboard."""

from pathlib import Path

DASHBOARD_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = DASHBOARD_DIR.parent

DATA_DIR = ROOT_DIR / "data"
DATA_PROCESSED = DATA_DIR / "processed"
DATA_REFERENCE = DATA_DIR / "reference"
DATA_RAW = DATA_DIR / "raw"

RESULTS_DIR = ROOT_DIR / "results"
RESULTS_HIVE = RESULTS_DIR / "hive"
RESULTS_PIG = RESULTS_DIR / "pig"
RESULTS_MR = RESULTS_DIR / "mapreduce"
RESULTS_CHARTS = RESULTS_DIR / "charts"
RESULTS_BENCHMARKS = RESULTS_DIR / "benchmarks"

EVIDENCE_DIR = ROOT_DIR / "evidence"
EVIDENCE_HDFS = EVIDENCE_DIR / "hdfs"
EVIDENCE_MR = EVIDENCE_DIR / "mapreduce"
EVIDENCE_PIG = EVIDENCE_DIR / "pig"
EVIDENCE_HIVE = EVIDENCE_DIR / "hive"

MAPREDUCE_DIR = ROOT_DIR / "mapreduce"
PIG_DIR = ROOT_DIR / "pig"
HIVE_DIR = ROOT_DIR / "hive"
PYTHON_DIR = ROOT_DIR / "python"
DOCKER_DIR = ROOT_DIR / "docker"
REPORT_DIR = ROOT_DIR / "report"

PAGES = [
    "Executive Overview",
    "Data & HDFS Explorer",
    "MapReduce Analytics",
    "Apache Pig Analytics",
    "Apache Hive Analytics",
    "Visual Analytics",
    "Performance & Benchmarking",
    "System Architecture",
    "Documentation & Report",
]

PALETTE = {
    "bg_primary": "#0b111e",
    "bg_secondary": "#11192c",
    "bg_card": "#152038",
    "border": "#243452",
    "text_primary": "#eef2f8",
    "text_muted": "#93a4bf",
    "accent_teal": "#2dd4bf",
    "accent_blue": "#38bdf8",
    "accent_amber": "#f59e0b",
    "accent_red": "#f87171",
    "accent_green": "#34d399",
}

WEB_UIS = {
    "HDFS NameNode UI": "http://localhost:9870",
    "YARN ResourceManager UI": "http://localhost:8088",
    "MapReduce JobHistory UI": "http://localhost:19888",
    "HiveServer2 Web UI": "http://localhost:10002",
}
