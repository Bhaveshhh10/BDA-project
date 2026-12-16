"""Page 1: Executive Overview — 30-second project brief, architecture, and verified findings."""

import streamlit as st
from components.architecture import render_pipeline_graphviz
from components.ui import concept_guide, info_card, kpi_row
from config.settings import REPORT_DIR
from data.loader import (
    get_benchmarks,
    get_hive_table,
    get_parquet_validation,
    get_preprocessing_summary,
    get_saved_charts,
    load_pig_tsv,
)


def render() -> None:
    st.markdown(
        '<div class="ai-hero">'
        '<div class="ai-kicker">BIG DATA ANALYTICS · END-SEMESTER PROJECT (P6)</div>'
        '<h1 style="margin:6px 0 8px 0;">Airline Intelligence — Distributed Flight Delay Analysis</h1>'
        '<p style="color:#cbd5e1;margin:0;font-size:1.0rem;">'
        'End-to-end distributed analytics over <b>16,984,354</b> US commercial flight records (2006–Apr 2008) '
        'built on Apache Hadoop 3.3.6 (HDFS &amp; YARN), Java 8 MapReduce, Apache Pig 0.17.0, Apache Hive 4.0.0, and Snappy Parquet.'
        '</p>'
        '</div>',
        unsafe_allow_html=True,
    )

    prep = get_preprocessing_summary()
    pq = get_parquet_validation()
    b_df = get_hive_table("B_carrier_punctuality.csv")
    d_df = get_hive_table("D_top10_airports.csv")
    f2_df = get_hive_table("F2_cancel_reasons.csv")
    e2_df = get_hive_table("E2_yearly_jan_apr.csv")
    charts = get_saved_charts()

    total_rows = prep.get("total_valid_rows", 16984354)
    sample_rows = prep.get("total_sample_rows", 169843)
    ref_counts = prep.get("reference", {})

    kpi_row([
        ("Verified Flight Records", f"{total_rows:,}", "2006–Apr 2008"),
        ("1% Systematic Sample", f"{sample_rows:,}", "Scale benchmark"),
        ("Ref Carriers / Airports", f"{ref_counts.get('carriers', 1491):,} / {ref_counts.get('airports', 3376):,}", "Lookup tables"),
        ("Parquet Validated", f"{pq.get('total_rows_validated', 0):,}", "28 Hive partitions"),
    ])

    concept_guide(
        topic="Big Data Analytics & Distributed Flight Telemetry",
        what="Big Data Analytics applies distributed storage and parallel compute engines to datasets too large or slow for single-threaded tools.",
        why="Nearly 17 million multi-year flight records (~1.5 GB uncompressed CSV, 29 columns) require repeatable cleaning, columnar compression, and multi-stage joins/aggregations.",
        how="Raw .csv.bz2 archives are cleaned into CSV and Snappy Parquet, stored in HDFS across 2 DataNodes, and queried in parallel by MapReduce, Pig, and Hive on YARN.",
        project_use="We compare carrier punctuality, seasonal & hourly delay propagation, cancellation causes, airport congestion (>=10k departures), and 2006–2008 trends.",
        output="Verified Java MapReduce outputs, 6 Pig TSV tables, 9 Hive analytical CSVs, 5 Matplotlib charts, and a complete PDF report.",
        takeaway="2008 covers January–April only; all year-over-year comparisons explicitly isolate Jan–Apr across 2006, 2007, and 2008.",
        expanded=False,
    )

    st.subheader("End-to-End Processing Architecture")
    render_pipeline_graphviz()

    stage = st.selectbox(
        "Inspect pipeline stage",
        [
            "1. Raw Data (Harvard Dataverse .bz2)",
            "2. Python Preprocessing & Parquet Conversion",
            "3. HDFS Distributed Storage (2 DataNodes)",
            "4. Java 8 MapReduce (CarrierDelayAvg & RouteFlightCount)",
            "5. Apache Pig 0.17.0 (Dataflow Analytics)",
            "6. Apache Hive 4.0.0 (28-Partition Parquet Warehouse)",
            "7. Visualizations & Final PDF Report",
        ],
    )
    stage_details = {
        "1. Raw Data (Harvard Dataverse .bz2)": "3 compressed archives: 2006.csv.bz2 (110 MB), 2007.csv.bz2 (116 MB), 2008.csv.bz2 (38 MB, Jan–Apr only), plus carriers.csv and airports.csv. Verified with `bzip2 -t`.",
        "2. Python Preprocessing & Parquet Conversion": "python/preprocessing/preprocess_flights.py cleans NA/empty numeric fields, strips headers, builds a 1% sample (169,843 rows), and csv_to_parquet.py writes Snappy Parquet (~275 MB total) with 100% row validation.",
        "3. HDFS Distributed Storage (2 DataNodes)": "Stores raw, processed CSV, sample, and reference TSVs under /airline/ with default replication=2 and 128 MB blocks (plus 64 MB block-size & setrep demos).",
        "4. Java 8 MapReduce (CarrierDelayAvg & RouteFlightCount)": "Compiled with Maven (hadoop-client 3.3.6). Job 1 uses custom DelaySumCountWritable, Combiner, alphabetical CarrierPartitioner, and FlightCounters.",
        "5. Apache Pig 0.17.0 (Dataflow Analytics)": "2 Pig Latin scripts executed on YARN using 11 operators (LOAD, FILTER, SPLIT, FOREACH, GROUP, JOIN, CROSS, ORDER, LIMIT, DISTINCT, UNION).",
        "6. Apache Hive 4.0.0 (28-Partition Parquet Warehouse)": "PostgreSQL-backed Metastore + HiveServer2. External staging/reference tables feed managed dynamic-partitioned Parquet table flights_parquet (28 partitions).",
        "7. Visualizations & Final PDF Report": f"{len(charts)} Matplotlib charts in results/charts/ and final PDF report at report/BDA_Airline_Delay_Analysis_Report.pdf.",
    }
    info_card("Selected Stage Details", f"<p style='margin:0;color:#cbd5e1'>{stage_details[stage]}</p>")

    st.subheader("Key Analytical Findings (From Verified Outputs)")
    c1, c2 = st.columns(2)
    with c1:
        if not b_df.empty:
            best = b_df.sort_values("avg_arr_delay_min").iloc[0]
            worst = b_df.sort_values("avg_arr_delay_min", ascending=False).iloc[0]
            info_card(
                "Carrier Punctuality (Hive Query B)",
                f"<p style='margin:0'><b>Lowest Avg Arrival Delay:</b> {best['carrier_name']} ({best['carrier_code']}) at <b>{best['avg_arr_delay_min']:.2f} min</b> (OTP {best['on_time_arr_pct']:.2f}%).</p>"
                f"<p style='margin:6px 0 0 0'><b>Highest Avg Arrival Delay:</b> {worst['carrier_name']} ({worst['carrier_code']}) at <b>{worst['avg_arr_delay_min']:.2f} min</b> (OTP {worst['on_time_arr_pct']:.2f}%).</p>",
            )
        if not f2_df.empty:
            top_c = f2_df.iloc[0]
            total_c = int(f2_df["cancel_count"].sum())
            info_card(
                "Cancellation Drivers (Pig & Hive F2)",
                f"<p style='margin:0'>Total cancellations across dataset: <b>{total_c:,}</b>.</p>"
                f"<p style='margin:6px 0 0 0'>Top cause: <b>Code {top_c['cancellation_code']} ({top_c['reason_description']})</b> — <b>{int(top_c['cancel_count']):,}</b> flights (<b>{top_c['pct_of_cancelled']:.2f}%</b>), followed closely by Weather (B).</p>",
            )
    with c2:
        if not d_df.empty:
            top_ap = d_df.iloc[0]
            info_card(
                "Most Congested Airport >=10k Departures (Hive Query D)",
                f"<p style='margin:0'><b>{top_ap['iata']} — {top_ap['airport_name']}</b> ({top_ap['city']}, {top_ap['state']})</p>"
                f"<p style='margin:6px 0 0 0'>Average departure delay: <b>{top_ap['avg_dep_delay_min']:.2f} min</b> across <b>{int(top_ap['total_departures']):,}</b> departures.</p>",
            )
        if not e2_df.empty:
            r06 = e2_df[e2_df["year"] == 2006].iloc[0]
            r07 = e2_df[e2_df["year"] == 2007].iloc[0]
            r08 = e2_df[e2_df["year"] == 2008].iloc[0]
            info_card(
                "Fair Jan–Apr Year-over-Year Trend (Hive Query E2)",
                f"<p style='margin:0'>Avg arrival delay (Jan–Apr): <b>2006:</b> {r06['avg_arr_delay_min']:.2f}m → <b>2007:</b> {r07['avg_arr_delay_min']:.2f}m → <b>2008:</b> {r08['avg_arr_delay_min']:.2f}m.</p>"
                f"<p style='margin:6px 0 0 0;color:#93a4bf'>Cancellation rate rose from {r06['cancellation_pct']:.2f}% (2006) to {r08['cancellation_pct']:.2f}% (Jan–Apr 2008).</p>",
            )

    st.subheader("Verified Output & Artifact Inventory")
    bench = get_benchmarks()
    pig_m = load_pig_tsv("monthly_cancellation_rate.tsv", ["month", "total", "cancelled", "pct"])
    inv_cols = st.columns(4)
    inv_cols[0].metric("MapReduce Benchmarks", f"{len(bench)} runs", "Sample + Full")
    inv_cols[1].metric("Pig Monthly Rows", f"{len(pig_m)} months", "6 TSV outputs")
    inv_cols[2].metric("Hive Query CSVs", "9 files", "Queries A–F")
    inv_cols[3].metric("Final PDF Report", "Ready" if (REPORT_DIR / "BDA_Airline_Delay_Analysis_Report.pdf").exists() else "Missing", "report/")
    st.caption("Note: Metrics on this page are read from saved project outputs and validated JSON metadata; no background jobs are triggered on page load.")
