"""Page 2: Data & HDFS Explorer — Dataset composition, Parquet, and HDFS operations."""

import pandas as pd
import streamlit as st
from components.charts import bar_vertical
from components.ui import concept_guide, faculty_qa, interactive_table, kpi_row, section_header
from config.settings import EVIDENCE_HDFS, WEB_UIS
from data.loader import get_parquet_validation, get_preprocessing_summary, load_text
from utils.parsers import parse_hdfs_ls_lines


def render() -> None:
    section_header(
        "STORAGE & DATA LAYER",
        "Data & HDFS Explorer",
        "Inspect dataset composition, CSV-to-Parquet conversion, and distributed HDFS storage across 2 DataNodes.",
    )

    concept_guide(
        topic="Hadoop Distributed File System (HDFS)",
        what="HDFS is a fault-tolerant distributed filesystem that splits large files into fixed-size blocks (default 128 MB) and stores replicas across DataNodes.",
        why="Storing 1.5+ GB of cleaned flight CSVs and raw .bz2 archives in HDFS enables data-local parallel reads for MapReduce, Pig, and Hive.",
        how="The NameNode tracks filesystem metadata and block-to-DataNode mappings in memory; DataNodes store actual blocks on disk and report heartbeats.",
        project_use="We deployed 1 NameNode + 2 DataNodes (default replication=2, 128 MB blocks), uploaded raw/processed/sample/reference datasets under /airline/, and tested -setrep and 64 MB blocks.",
        output="Healthy HDFS namespace verified by `hdfs fsck /airline` with 0 missing, corrupt, or under-replicated blocks.",
        takeaway="bzip2 is splittable in HDFS/MapReduce via 900 KB block sync markers, whereas ordinary gzip streams are non-splittable.",
    )

    prep = get_preprocessing_summary()
    pq = get_parquet_validation()
    years = prep.get("years", [])
    pq_files = pq.get("files", [])

    kpi_row([
        ("Total Valid Rows", f"{prep.get('total_valid_rows', 0):,}", "0 malformed"),
        ("Sample Rows (1%)", f"{prep.get('total_sample_rows', 0):,}", "Every 100th row"),
        ("Parquet Size (Total)", f"{sum(f['file_size_mb'] for f in pq_files):.2f} MB", "Snappy compressed"),
        ("HDFS DataNodes", "2 Live", "Default repl = 2"),
    ])

    tab1, tab2, tab3 = st.tabs(["Dataset & Parquet", "Interactive HDFS Explorer", "Replication & Block-Size Evidence"])

    with tab1:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### Year-wise Cleaned Dataset Composition")
            if years:
                y_df = pd.DataFrame(years)
                st.dataframe(y_df[["year", "raw_data_rows", "valid_rows", "malformed_rows", "sample_rows", "months_present"]], use_container_width=True, hide_index=True)
                st.plotly_chart(
                    bar_vertical(y_df, x="year", y="valid_rows", title="Valid Flight Records by Year (2008 = Jan–Apr Only)", x_title="Year", y_title="Flight Records"),
                    use_container_width=True,
                )
        with c2:
            st.markdown("#### CSV vs. Snappy Parquet Validation")
            if pq_files:
                pq_df = pd.DataFrame(pq_files)
                st.dataframe(pq_df, use_container_width=True, hide_index=True)
            st.info(
                "**Why bzip2 is splittable (unlike gzip):** bzip2 compresses data in independent 100–900 KB blocks with 48-bit sync markers (`0x314159265359`). "
                "Hadoop's `BZip2Codec` seeks to these markers across HDFS split boundaries so multiple mappers run in parallel. "
                "Ordinary gzip uses a sequential LZ77 stream from byte 0, forcing a single mapper per file."
            )

    with tab2:
        st.markdown("#### Inspect Saved HDFS Directory Listings")
        st.caption(f"These listings come from captured `hdfs dfs -ls` evidence files (static snapshots). Live UI: {WEB_UIS['HDFS NameNode UI']}")
        dir_choice = st.selectbox(
            "Select HDFS directory snapshot",
            [
                "/airline (Top-level tree)",
                "/airline/raw & /airline/reference",
                "/airline/processed/csv, /airline/sample & /airline/reference",
            ],
        )
        file_map = {
            "/airline (Top-level tree)": EVIDENCE_HDFS / "01_hdfs_directories.txt",
            "/airline/raw & /airline/reference": EVIDENCE_HDFS / "02_hdfs_raw_upload_ls.txt",
            "/airline/processed/csv, /airline/sample & /airline/reference": EVIDENCE_HDFS / "06_hdfs_processed_upload_ls.txt",
        }
        rows = parse_hdfs_ls_lines(file_map[dir_choice])
        if rows:
            interactive_table(pd.DataFrame(rows), key_prefix="hdfs_ls", download_name="hdfs_listing.csv", height=280)
        else:
            st.code(load_text(str(file_map[dir_choice])), language="text")

        with st.expander("View HDFS dfsadmin & fsck raw reports"):
            st.code(load_text(str(EVIDENCE_HDFS / "00_hdfs_dfsadmin_report.txt"))[:3000], language="text")

    with tab3:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### Replication Factor Change (`2 -> 1 -> 2`)")
            st.caption("Demonstrated on `/airline/raw/2008.csv.bz2` (39,277,452 bytes) using `hdfs dfs -setrep -w`.")
            st.code(load_text(str(EVIDENCE_HDFS / "04_hdfs_replication_change.txt")), language="text")
        with c2:
            st.markdown("#### Non-Default Block Size (`64 MB` vs `128 MB`)")
            st.caption("Uploading `2006.csv.bz2` (115,019,195 B) with `-Ddfs.blocksize=67108864` splits it into 2 blocks instead of 1.")
            st.code(load_text(str(EVIDENCE_HDFS / "05_hdfs_blocksize_demo.txt")), language="text")

    faculty_qa([
        ("Why did you run 2 DataNodes in Docker?", "With 2 DataNodes, we can genuinely demonstrate replication factor 2 (`Live_repl=2`) and observe `setrep -w 1` reducing block replicas to 1 DataNode."),
        ("Why convert cleaned CSVs to Parquet for Hive?", "Parquet stores data column-wise with Snappy compression (~275 MB total vs ~1.5 GB CSV), letting Hive skip unused columns and reduce disk/network I/O."),
    ])
