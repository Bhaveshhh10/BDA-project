"""Cached data loaders reading directly from saved project outputs and evidence."""

import json
import shutil
import subprocess
from pathlib import Path
from typing import Dict, List
import pandas as pd
import streamlit as st

from config.settings import (
    DATA_PROCESSED,
    EVIDENCE_HDFS,
    EVIDENCE_HIVE,
    EVIDENCE_MR,
    RESULTS_BENCHMARKS,
    RESULTS_CHARTS,
    RESULTS_HIVE,
    RESULTS_MR,
    RESULTS_PIG,
)


@st.cache_data(ttl=3600)
def load_json(path_str: str) -> dict:
    p = Path(path_str)
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}


@st.cache_data(ttl=3600)
def load_text(path_str: str) -> str:
    p = Path(path_str)
    if not p.exists():
        return ""
    return p.read_text(encoding="utf-8", errors="replace")


@st.cache_data(ttl=3600)
def load_csv(path_str: str) -> pd.DataFrame:
    p = Path(path_str)
    if not p.exists():
        return pd.DataFrame()
    try:
        df = pd.read_csv(p)
        # Clean Hive table-prefixed column names like agg_top5_routes_per_carrier.origin
        df.columns = [c.split(".")[-1] if "." in c else c for c in df.columns]
        return df
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=3600)
def load_pig_tsv(filename: str, columns: List[str]) -> pd.DataFrame:
    p = RESULTS_PIG / filename
    if not p.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(p, sep="\t", names=columns)
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=3600)
def load_mr_job1(scope: str = "full") -> pd.DataFrame:
    """Load MapReduce Job 1 (CarrierDelayAvg) part-r-* outputs."""
    folder = RESULTS_MR / f"{scope}_job1"
    if not folder.exists():
        return pd.DataFrame()
    rows = []
    for part in sorted(folder.glob("part-r-*")):
        reducer_id = part.name
        for line in part.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.strip():
                continue
            cols = line.split("\t")
            if len(cols) >= 4:
                rows.append({
                    "carrier_code": cols[0],
                    "total_arr_delay_min": int(cols[1]),
                    "valid_flight_count": int(cols[2]),
                    "avg_arr_delay_min": float(cols[3]),
                    "output_partition": reducer_id,
                })
    df = pd.DataFrame(rows)
    if not df.empty:
        df = df.sort_values("avg_arr_delay_min", ascending=False).reset_index(drop=True)
    return df


@st.cache_data(ttl=3600)
def load_mr_job2(scope: str = "full") -> pd.DataFrame:
    """Load MapReduce Job 2 (RouteFlightCount) part-r-* outputs."""
    folder = RESULTS_MR / f"{scope}_job2"
    if not folder.exists():
        return pd.DataFrame()
    rows = []
    for part in sorted(folder.glob("part-r-*")):
        for line in part.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.strip():
                continue
            cols = line.split("\t")
            if len(cols) >= 4:
                route = cols[0]
                orig, dest = (route.split("-", 1) + [""])[:2]
                rows.append({
                    "route": route,
                    "origin": orig,
                    "dest": dest,
                    "year": int(cols[1]),
                    "month": int(cols[2]),
                    "flight_count": int(cols[3]),
                })
    df = pd.DataFrame(rows)
    if not df.empty:
        df = df.sort_values("flight_count", ascending=False).reset_index(drop=True)
    return df


def get_preprocessing_summary() -> dict:
    return load_json(str(DATA_PROCESSED / "preprocessing_summary.json"))


def get_parquet_validation() -> dict:
    return load_json(str(DATA_PROCESSED / "parquet_validation.json"))


def get_benchmarks() -> pd.DataFrame:
    return load_csv(str(RESULTS_BENCHMARKS / "mapreduce_benchmarks.csv"))


def get_hive_table(filename: str) -> pd.DataFrame:
    return load_csv(str(RESULTS_HIVE / filename))


def get_saved_charts() -> List[Path]:
    if not RESULTS_CHARTS.exists():
        return []
    return sorted(RESULTS_CHARTS.glob("*.png"))


def check_live_docker_containers() -> List[Dict[str, str]]:
    """Safely inspect current Docker container states without modifying anything."""
    docker_bin = shutil.which("docker") or shutil.which("docker.exe")
    if not docker_bin:
        return []
    try:
        out = subprocess.check_output(
            [docker_bin, "ps", "-a", "--filter", "name=bda-", "--format", "{{.Names}}|{{.Status}}|{{.Ports}}"],
            stderr=subprocess.DEVNULL,
            timeout=5,
        ).decode("utf-8", errors="replace")
        rows = []
        for line in out.splitlines():
            if "|" in line:
                name, status, ports = (line.split("|") + ["", ""])[:3]
                rows.append({"container": name, "status": status, "ports": ports})
        return sorted(rows, key=lambda r: r["container"])
    except Exception:
        return []
