"""Parsers for MapReduce logs, HDFS evidence files, and Hive partition logs."""

import re
from pathlib import Path
from typing import Dict, List


def parse_mapreduce_log(log_path: Path) -> Dict[str, str]:
    """Extract job ID, task counts, record counters, and custom counters from a Hadoop MR log."""
    if not log_path.exists():
        return {}
    text = log_path.read_text(encoding="utf-8", errors="replace")
    patterns = {
        "job_id": r"Running job:\s*(job_\S+)",
        "app_id": r"Submitted application\s*(application_\S+)",
        "splits": r"number of splits:\s*(\d+)",
        "launched_maps": r"Launched map tasks=(\d+)",
        "launched_reduces": r"Launched reduce tasks=(\d+)",
        "map_input_records": r"Map input records=(\d+)",
        "map_output_records": r"Map output records=(\d+)",
        "combine_input_records": r"Combine input records=(\d+)",
        "combine_output_records": r"Combine output records=(\d+)",
        "reduce_input_groups": r"Reduce input groups=(\d+)",
        "reduce_input_records": r"Reduce input records=(\d+)",
        "reduce_output_records": r"Reduce output records=(\d+)",
        "header_records": r"HEADER_RECORDS=(\d+)",
        "processed_records": r"PROCESSED_FLIGHT_RECORDS=(\d+)",
        "valid_records": r"VALID_RECORDS=(\d+)",
        "invalid_records": r"INVALID_RECORDS=(\d+)",
        "missing_delay": r"MISSING_DELAY_VALUES=(\d+)",
    }
    parsed: Dict[str, str] = {}
    for key, pat in patterns.items():
        m = re.search(pat, text)
        if m:
            parsed[key] = m.group(1)
    return parsed


def parse_hdfs_ls_lines(txt_path: Path) -> List[Dict[str, str]]:
    """Parse saved `hdfs dfs -ls` output lines into structured rows."""
    if not txt_path.exists():
        return []
    rows = []
    for line in txt_path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("Found ") or line.startswith("===") or line.startswith("Connecting"):
            continue
        parts = line.split()
        if len(parts) >= 8 and (parts[0].startswith("-") or parts[0].startswith("d")):
            rows.append({
                "permissions": parts[0],
                "replication": parts[1],
                "owner": parts[2],
                "group": parts[3],
                "size": parts[4],
                "date": f"{parts[5]} {parts[6]}",
                "path": " ".join(parts[7:]),
            })
    return rows


def parse_hive_partitions(log_path: Path) -> List[Dict[str, str]]:
    """Extract year/month partitions and row counts from Hive 01_create_tables_and_load.log."""
    if not log_path.exists():
        return []
    text = log_path.read_text(encoding="utf-8", errors="replace")
    rows = []
    # Match Beeline table rows like: | 2006  | 1      | 581287        |
    for m in re.finditer(r"^\|\s*(200[6-8])\s*\|\s*(\d{1,2})\s*\|\s*(\d+)\s*\|$", text, re.MULTILINE):
        rows.append({
            "year": int(m.group(1)),
            "month": int(m.group(2)),
            "partition": f"year={m.group(1)}/month={m.group(2)}",
            "flight_count": int(m.group(3)),
        })
    return rows
