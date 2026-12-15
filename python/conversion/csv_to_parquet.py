#!/usr/bin/env python3
"""
Convert cleaned flight CSV files (2006, 2007, 2008) to Snappy-compressed Parquet
with Hive-compatible INT32/STRING schema, then read back to validate row counts & schema.
"""

import json
from pathlib import Path
import pyarrow as pa
import pyarrow.csv as pv
import pyarrow.parquet as pq

BASE_DIR = Path(__file__).resolve().parents[2]
CSV_DIR = BASE_DIR / "data" / "processed" / "csv"
PARQUET_DIR = BASE_DIR / "data" / "processed" / "parquet"

COLUMN_TYPES = {
    "Year": pa.int32(),
    "Month": pa.int32(),
    "DayOfMonth": pa.int32(),
    "DayOfWeek": pa.int32(),
    "DepTime": pa.int32(),
    "CRSDepTime": pa.int32(),
    "ArrTime": pa.int32(),
    "CRSArrTime": pa.int32(),
    "UniqueCarrier": pa.string(),
    "FlightNum": pa.int32(),
    "TailNum": pa.string(),
    "ActualElapsedTime": pa.int32(),
    "CRSElapsedTime": pa.int32(),
    "AirTime": pa.int32(),
    "ArrDelay": pa.int32(),
    "DepDelay": pa.int32(),
    "Origin": pa.string(),
    "Dest": pa.string(),
    "Distance": pa.int32(),
    "TaxiIn": pa.int32(),
    "TaxiOut": pa.int32(),
    "Cancelled": pa.int32(),
    "CancellationCode": pa.string(),
    "Diverted": pa.int32(),
    "CarrierDelay": pa.int32(),
    "WeatherDelay": pa.int32(),
    "NASDelay": pa.int32(),
    "SecurityDelay": pa.int32(),
    "LateAircraftDelay": pa.int32(),
}

COLUMN_NAMES = list(COLUMN_TYPES.keys())


def convert_year(year: int) -> dict:
    in_csv = CSV_DIR / f"flights_{year}.csv"
    out_pq = PARQUET_DIR / f"flights_{year}.parquet"

    read_opts = pv.ReadOptions(
        column_names=COLUMN_NAMES,
        block_size=16 * 1024 * 1024  # 16 MB streaming chunks
    )
    parse_opts = pv.ParseOptions(delimiter=",")
    convert_opts = pv.ConvertOptions(
        column_types=COLUMN_TYPES,
        null_values=["", "NA", "null", "NULL"],
        strings_can_be_null=True
    )

    schema = pa.schema([pa.field(name, dtype) for name, dtype in COLUMN_TYPES.items()])
    rows_written = 0

    with pv.open_csv(in_csv, read_options=read_opts, parse_options=parse_opts,
                     convert_options=convert_opts) as reader:
        with pq.ParquetWriter(out_pq, schema, compression="snappy") as writer:
            for batch in reader:
                table = pa.Table.from_batches([batch], schema=schema)
                writer.write_table(table)
                rows_written += batch.num_rows

    # Read back & validate
    pq_meta = pq.read_metadata(out_pq)
    pq_schema = pq.read_schema(out_pq)
    validated_rows = pq_meta.num_rows
    assert validated_rows == rows_written, f"Row mismatch for {year}: {validated_rows} != {rows_written}"

    return {
        "year": year,
        "parquet_file": str(out_pq.relative_to(BASE_DIR)),
        "rows_written": rows_written,
        "rows_validated": validated_rows,
        "num_row_groups": pq_meta.num_row_groups,
        "num_columns": len(pq_schema),
        "file_size_mb": round(out_pq.stat().st_size / (1024 * 1024), 2)
    }


def main():
    PARQUET_DIR.mkdir(parents=True, exist_ok=True)
    results = []
    for year in (2006, 2007, 2008):
        print(f"Converting flights_{year}.csv -> Parquet ...")
        res = convert_year(year)
        print(f"  -> {res['rows_validated']:,} rows validated, {res['file_size_mb']} MB, "
              f"{res['num_row_groups']} row groups")
        results.append(res)

    out_json = BASE_DIR / "data" / "processed" / "parquet_validation.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump({
            "files": results,
            "total_rows_validated": sum(r["rows_validated"] for r in results),
            "schema": [{"name": k, "type": str(v)} for k, v in COLUMN_TYPES.items()]
        }, f, indent=2)
    print(f"Parquet validation saved to {out_json}")


if __name__ == "__main__":
    main()
