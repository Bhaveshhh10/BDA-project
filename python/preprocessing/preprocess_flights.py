#!/usr/bin/env python3
"""
Preprocess raw Airline On-Time Performance (.csv.bz2) and reference CSVs.
- Preserves raw files in data/raw/ untouched.
- Cleans missing/NA/malformed values, normalizes headers, and outputs:
  - data/processed/csv/flights_2006.csv (no header, clean CSV for Hadoop/Pig/Hive)
  - data/processed/csv/flights_2007.csv
  - data/processed/csv/flights_2008.csv
  - data/sample/flights_sample.csv (1% deterministic systematic sample across 2006-2008)
  - data/reference/carriers_clean.tsv & airports_clean.tsv (tab-separated, quotes stripped)
  - data/processed/preprocessing_summary.json
"""

import bz2
import csv
import json
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_CSV_DIR = BASE_DIR / "data" / "processed" / "csv"
SAMPLE_DIR = BASE_DIR / "data" / "sample"
REF_DIR = BASE_DIR / "data" / "reference"

TARGET_COLUMNS = [
    "Year", "Month", "DayOfMonth", "DayOfWeek", "DepTime", "CRSDepTime",
    "ArrTime", "CRSArrTime", "UniqueCarrier", "FlightNum", "TailNum",
    "ActualElapsedTime", "CRSElapsedTime", "AirTime", "ArrDelay", "DepDelay",
    "Origin", "Dest", "Distance", "TaxiIn", "TaxiOut", "Cancelled",
    "CancellationCode", "Diverted", "CarrierDelay", "WeatherDelay",
    "NASDelay", "SecurityDelay", "LateAircraftDelay"
]

INT_INDICES = {
    0, 1, 2, 3, 4, 5, 6, 7, 9, 11, 12, 13, 14, 15, 18, 19, 20, 21, 23, 24, 25, 26, 27, 28
}


def clean_int(val: str) -> str:
    val = val.strip()
    if not val or val.upper() == "NA":
        return ""
    try:
        return str(int(round(float(val))))
    except ValueError:
        return ""


def clean_str(val: str) -> str:
    val = val.strip().replace(",", " ").replace("\t", " ")
    if val.upper() == "NA":
        return ""
    return val


def process_reference_files():
    REF_DIR.mkdir(parents=True, exist_ok=True)

    # Clean carriers.csv -> carriers_clean.tsv
    carriers_in = RAW_DIR / "carriers.csv"
    carriers_out = REF_DIR / "carriers_clean.tsv"
    carrier_count = 0
    with open(carriers_in, "r", encoding="utf-8", errors="replace", newline="") as fin, \
         open(carriers_out, "w", encoding="utf-8", newline="\n") as fout:
        reader = csv.reader(fin)
        header = next(reader, None)
        for row in reader:
            if len(row) >= 2:
                code = row[0].strip()
                desc = row[1].strip().replace("\t", " ")
                if code:
                    fout.write(f"{code}\t{desc}\n")
                    carrier_count += 1

    # Clean airports.csv -> airports_clean.tsv
    airports_in = RAW_DIR / "airports.csv"
    airports_out = REF_DIR / "airports_clean.tsv"
    airport_count = 0
    with open(airports_in, "r", encoding="utf-8", errors="replace", newline="") as fin, \
         open(airports_out, "w", encoding="utf-8", newline="\n") as fout:
        reader = csv.reader(fin)
        header = next(reader, None)
        for row in reader:
            if len(row) >= 7:
                fields = [f.strip().replace("\t", " ") for f in row[:7]]
                if fields[0]:
                    fout.write("\t".join(fields) + "\n")
                    airport_count += 1

    return {"carriers": carrier_count, "airports": airport_count}


def process_year(year: int, sample_writer) -> dict:
    in_path = RAW_DIR / f"{year}.csv.bz2"
    out_path = PROCESSED_CSV_DIR / f"flights_{year}.csv"

    total_rows = 0
    valid_rows = 0
    malformed_rows = 0
    sample_rows = 0
    months_seen = set()

    with bz2.open(in_path, "rt", encoding="latin-1", errors="replace") as fin, \
         open(out_path, "w", encoding="utf-8", newline="\n") as fout:
        header_line = fin.readline()
        for line in fin:
            total_rows += 1
            parts = line.rstrip("\r\n").split(",")
            if len(parts) < 29:
                malformed_rows += 1
                continue

            # Ensure Year and Month are valid integers
            yr = clean_int(parts[0])
            mo = clean_int(parts[1])
            if not yr or not mo:
                malformed_rows += 1
                continue

            cleaned = []
            for idx in range(29):
                if idx in INT_INDICES:
                    cleaned.append(clean_int(parts[idx]))
                else:
                    cleaned.append(clean_str(parts[idx]))

            out_line = ",".join(cleaned) + "\n"
            fout.write(out_line)
            valid_rows += 1
            months_seen.add(int(mo))

            # 1% systematic sample (every 100th valid record)
            if valid_rows % 100 == 0:
                sample_writer.write(out_line)
                sample_rows += 1

    return {
        "year": year,
        "raw_data_rows": total_rows,
        "valid_rows": valid_rows,
        "malformed_rows": malformed_rows,
        "sample_rows": sample_rows,
        "months_present": sorted(months_seen),
        "output_file": str(out_path.relative_to(BASE_DIR))
    }


def main():
    PROCESSED_CSV_DIR.mkdir(parents=True, exist_ok=True)
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)

    ref_stats = process_reference_files()
    sample_path = SAMPLE_DIR / "flights_sample.csv"

    year_stats = []
    with open(sample_path, "w", encoding="utf-8", newline="\n") as sample_out:
        # Write header to sample? Keep headerless for uniform Hadoop/Pig/Hive ingestion,
        # and also write a headered copy for convenience if needed.
        for year in (2006, 2007, 2008):
            print(f"Processing {year}.csv.bz2 ...")
            stats = process_year(year, sample_out)
            print(f"  -> {stats['valid_rows']:,} valid rows, {stats['malformed_rows']:,} malformed, "
                  f"{stats['sample_rows']:,} sampled, months={stats['months_present']}")
            year_stats.append(stats)

    summary = {
        "schema": TARGET_COLUMNS,
        "reference": ref_stats,
        "years": year_stats,
        "total_valid_rows": sum(y["valid_rows"] for y in year_stats),
        "total_sample_rows": sum(y["sample_rows"] for y in year_stats),
        "note": "2008 dataset covers January-April (months 1-4) only."
    }
    summary_path = BASE_DIR / "data" / "processed" / "preprocessing_summary.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"Preprocessing complete. Summary saved to {summary_path}")


if __name__ == "__main__":
    main()
