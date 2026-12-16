"""Faculty Presentation Mode — Guided 9-slide demonstration with presenter notes."""

import pandas as pd
import streamlit as st
from components.architecture import render_pipeline_graphviz
from components.charts import bar_horizontal, bar_vertical, line_multi
from components.ui import info_card, kpi_row
from config.settings import EVIDENCE_MR, RESULTS_CHARTS
from data.loader import get_benchmarks, get_hive_table, get_parquet_validation, get_preprocessing_summary, load_mr_job1, load_pig_tsv
from utils.parsers import parse_mapreduce_log

SLIDES = [
    ("1. Project Overview", "What problem we solved and our 11-container Big Data stack"),
    ("2. Dataset & Scope", "16,984,354 flight records across 2006, 2007, and Jan–Apr 2008"),
    ("3. HDFS Architecture", "2 DataNodes, replication tuning (2->1->2), and 64 MB block split"),
    ("4. Java MapReduce", "CarrierDelayAvg (Combiner + Partitioner + Counters) & RouteFlightCount"),
    ("5. Apache Pig Analysis", "11 Pig Latin operators for cancellations, carrier/airport joins & routes"),
    ("6. Apache Hive Warehouse", "28-partition Snappy Parquet table & analytical queries A–F"),
    ("7. Visual Insights", "Key operational patterns across carriers, hours, airports & years"),
    ("8. Performance Comparison", "Sample (1%) vs. Full (16.98M rows) runtime & YARN overhead"),
    ("9. Conclusion & Q&A", "Summary of verified deliverables, limitations & takeaways"),
]


def render() -> None:
    if "pres_slide" not in st.session_state:
        st.session_state.pres_slide = 0

    idx = st.session_state.pres_slide
    title, subtitle = SLIDES[idx]

    top_l, top_c, top_r = st.columns([1, 3, 1])
    if top_l.button("← Previous", disabled=(idx == 0), use_container_width=True):
        st.session_state.pres_slide -= 1
        st.rerun()
    top_c.markdown(
        f"<div style='text-align:center'><span class='ai-badge'>PRESENTATION MODE · SLIDE {idx + 1} / {len(SLIDES)}</span>"
        f"<h2 style='margin:6px 0 0 0'>{title}</h2><p class='ai-subtitle' style='margin:0'>{subtitle}</p></div>",
        unsafe_allow_html=True,
    )
    if top_r.button("Next →", disabled=(idx == len(SLIDES) - 1), use_container_width=True):
        st.session_state.pres_slide += 1
        st.rerun()

    st.divider()

    prep = get_preprocessing_summary()
    pq = get_parquet_validation()
    b_df = get_hive_table("B_carrier_punctuality.csv")
    d_df = get_hive_table("D_top10_airports.csv")
    e2_df = get_hive_table("E2_yearly_jan_apr.csv")
    c2_df = get_hive_table("C2_worst_hours.csv")
    bench = get_benchmarks()

    if idx == 0:
        kpi_row([
            ("Total Flights", f"{prep.get('total_valid_rows', 16984354):,}", "Harvard Dataverse"),
            ("Compute Engines", "3", "MapReduce · Pig · Hive"),
            ("Docker Services", "11", "Hadoop 3.3.6 + Hive 4.0"),
            ("Verified Outputs", "20+", "CSVs, Charts, PDF"),
        ])
        render_pipeline_graphviz()
        with st.expander("Presenter Notes"):
            st.write("Introduce the problem: analysing ~17M US flights (2006–Apr 2008) using a reproducible Dockerized Hadoop cluster rather than single-node scripts.")

    elif idx == 1:
        y_df = pd.DataFrame(prep.get("years", []))
        pq_df = pd.DataFrame(pq.get("files", []))
        c1, c2 = st.columns(2)
        c1.dataframe(y_df[["year", "valid_rows", "sample_rows", "months_present"]], use_container_width=True, hide_index=True)
        c2.dataframe(pq_df[["year", "rows_validated", "file_size_mb", "num_row_groups"]], use_container_width=True, hide_index=True)
        st.warning("Important: 2008 contains January–April (months 1–4) only. All yearly comparisons control for this.")
        with st.expander("Presenter Notes"):
            st.write("Highlight 0 malformed rows across 16.98M records, the 1% deterministic sample (169,843 rows), and 100% row-validated Snappy Parquet (~275 MB).")

    elif idx == 2:
        kpi_row([
            ("DataNodes", "2 Live", "Replication = 2"),
            ("Default Block", "128 MB", "2006.csv.bz2 -> 1 block"),
            ("64 MB Demo", "2 Blocks", "67.1 MB + 47.9 MB"),
            ("HDFS Health", "HEALTHY", "0 missing/corrupt blocks"),
        ])
        info_card("bzip2 vs. gzip in HDFS", "<p style='margin:0'>bzip2 uses independent 900 KB blocks with sync markers, making it splittable across parallel mappers—unlike sequential gzip streams.</p>")
        with st.expander("Presenter Notes"):
            st.write("Point out the real `-setrep -w 1` -> `-setrep -w 2` test on 2008.csv.bz2 and the 64 MB block-size split on 2006.csv.bz2.")

    elif idx == 3:
        mr1 = load_mr_job1("full")
        log1 = parse_mapreduce_log(EVIDENCE_MR / "job1_full.log")
        kpi_row([
            ("Job 1 Maps / Reduces", f"{log1.get('launched_maps', '?')} / {log1.get('launched_reduces', '?')}", "CarrierPartitioner"),
            ("Valid ArrDelay Rows", f"{int(log1.get('valid_records', 0)):,}", "Custom Counter"),
            ("Combiner Compression", f"{int(log1.get('combine_input_records', 0)):,} -> {log1.get('combine_output_records', '?')}", "(sum, count) Writable"),
            ("Job 1 / Job 2 Full", "56s / 62s", "On YARN"),
        ])
        if not mr1.empty:
            st.plotly_chart(bar_horizontal(mr1.sort_values("avg_arr_delay_min", ascending=True), x="avg_arr_delay_min", y="carrier_code", title="MapReduce Job 1: Average Arrival Delay by Carrier", x_title="Minutes", height=420), use_container_width=True)
        with st.expander("Presenter Notes"):
            st.write("Emphasize why `DelaySumCountWritable` stores (sum, count) so the Combiner never averages intermediate averages, and how `CarrierPartitioner` splits A–M and N–Z across 2 reducers.")

    elif idx == 4:
        reasons = load_pig_tsv("cancellation_reasons.tsv", ["Code", "Reason", "CancelCount", "Pct"])
        monthly = load_pig_tsv("monthly_cancellation_rate.tsv", ["Month", "Total", "Cancelled", "Pct"])
        c1, c2 = st.columns(2)
        if not reasons.empty:
            c1.plotly_chart(bar_vertical(reasons, x="Reason", y="Pct", title="Pig: Cancellation Reasons (%)", x_title="Reason", y_title="% of Cancelled", color="#f87171"), use_container_width=True)
        if not monthly.empty:
            c2.plotly_chart(bar_vertical(monthly.sort_values("Month"), x="Month", y="Pct", title="Pig: Monthly Cancellation Rate (%)", x_title="Month", y_title="Cancel %", color="#f59e0b"), use_container_width=True)
        with st.expander("Presenter Notes"):
            st.write("Explain that Pig compiled 11 operators (including SPLIT, UNION, CROSS, and JOIN against clean TSV lookups) into YARN MapReduce jobs. Carrier (42.78%) and Weather (36.18%) dominate cancellations.")

    elif idx == 5:
        kpi_row([
            ("Warehouse DB", "airline_analytics", "PostgreSQL Metastore"),
            ("Main Table", "flights_parquet", "Managed, Snappy Parquet"),
            ("Partitions", "28", "year=2006..2008 / month"),
            ("Analytical Queries", "9 CSVs (A–F)", "0 count diff vs MR"),
        ])
        if not d_df.empty:
            d_df["label"] = d_df["iata"] + " (" + d_df["city"] + ")"
            st.plotly_chart(bar_horizontal(d_df.sort_values("avg_dep_delay_min", ascending=True), x="avg_dep_delay_min", y="label", title="Hive Query D: Top 10 Airports (>= 10,000 Departures)", x_title="Avg Departure Delay (min)", color="#f59e0b", height=400), use_container_width=True)
        with st.expander("Presenter Notes"):
            st.write("Highlight the 28 dynamic partitions, `ROW_NUMBER()` window function in Query A, and the >=10,000-departure threshold in Query D (ORD #1 at 18.72 min).")

    elif idx == 6:
        c1, c2 = st.columns(2)
        if not c2_df.empty:
            c1.plotly_chart(line_multi(c2_df.sort_values("sched_dep_hour"), x="sched_dep_hour", y_cols=["avg_dep_delay_min", "avg_arr_delay_min"], labels={"avg_dep_delay_min": "Dep Delay", "avg_arr_delay_min": "Arr Delay"}, title="Delay Propagation by Scheduled Hour", x_title="Hour (0–23)", y_title="Minutes"), use_container_width=True)
        if not e2_df.empty:
            c2.plotly_chart(line_multi(e2_df.sort_values("year"), x="year", y_cols=["avg_arr_delay_min", "avg_dep_delay_min"], labels={"avg_arr_delay_min": "Arr Delay", "avg_dep_delay_min": "Dep Delay"}, title="Fair Jan–Apr Comparison (2006–2008)", x_title="Year", y_title="Minutes"), use_container_width=True)
        with st.expander("Presenter Notes"):
            st.write("Show two key operational insights: delays compound through the day (peaking 19:00–22:00), and Jan–Apr arrival delays worsened from 6.83m (2006) to 10.27m (2008).")

    elif idx == 7:
        if not bench.empty:
            bench["label"] = bench["job"] + " (" + bench["dataset"] + ")"
            st.plotly_chart(bar_vertical(bench, x="label", y="elapsed_seconds", title="Sample (1%) vs. Full (16.98M Rows) Execution Time", x_title="Run", y_title="Seconds", color="#2dd4bf"), use_container_width=True)
        info_card("Scaling Takeaway", "<p style='margin:0'>100x more rows increased runtime only ~2.7x–2.8x (21s->56s, 22s->62s) because fixed YARN AM/JVM startup (~15–20s) dominates small jobs.</p>")
        with st.expander("Presenter Notes"):
            st.write("Explain why small-sample runtime is dominated by YARN container allocation and JVM startup, not data volume.")

    else:
        kpi_row([
            ("Cross-Engine Audit", "0 Diff", "MR vs Hive (21 carriers)"),
            ("GitHub Repo", "Published", "130 files, team-ready"),
            ("PDF Report", "Complete", "Embedded charts & UIs"),
            ("Blockers", "None", "Ready for submission"),
        ])
        info_card("Thank You — Ready for Faculty Questions", "<p style='margin:0'>Switch off Presentation Mode in the sidebar anytime to inspect raw SQL/Java/Pig code, HDFS fsck logs, or download CSVs.</p>")
        with st.expander("Presenter Notes"):
            st.write("Summarize project completeness, point to `report/BDA_Airline_Delay_Analysis_Report.pdf` and `FINAL_PROJECT_AUDIT.md`, and invite questions.")
