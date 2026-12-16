"""Page 5: Apache Hive Analytics — Warehouse schema, 28 partitions, and Queries A–F."""

import pandas as pd
import streamlit as st
from components.charts import bar_horizontal, bar_vertical, line_multi
from components.ui import (
    code_viewer,
    concept_guide,
    faculty_qa,
    info_card,
    interactive_table,
    kpi_row,
    section_header,
)
from config.settings import EVIDENCE_HIVE, HIVE_DIR
from data.loader import get_hive_table
from utils.parsers import parse_hive_partitions


def render() -> None:
    section_header(
        "SQL DATA WAREHOUSE",
        "Apache Hive 4.0.0 Analytics",
        "PostgreSQL-backed Hive Metastore, HiveServer2, dynamic-partitioned Snappy Parquet warehouse, and analytical queries A–F.",
    )

    concept_guide(
        topic="Apache Hive, External vs. Managed Tables, Partitioning & Parquet",
        what="Apache Hive provides an SQL interface (HiveQL via Beeline/HiveServer2) over HDFS files, storing table schemas and partition metadata in a relational Metastore (PostgreSQL).",
        why="Analysts can write standard SQL window functions, joins, and aggregations without writing Java MapReduce code, while Parquet columnar storage accelerates queries.",
        how="External tables point to existing HDFS directories without owning the data; Managed tables store data inside `/user/hive/warehouse` (Parquet + Snappy) partitioned by `(year, month)`.",
        project_use="We created 3 external tables (`carriers_ref`, `airports_ref`, `flights_staging_ext`) and 2 managed Parquet tables (`flights_parquet` across 28 partitions, `agg_top5_routes_per_carrier`).",
        output="Verified 16,984,354 total rows across 28 partitions (`2006/1–12`, `2007/1–12`, `2008/1–4`) and 9 analytical CSV outputs.",
        takeaway="Setting `hive.auto.convert.join=false` forces reliable reduce-side joins on YARN, avoiding local MapJoin memory failures.",
    )

    partitions = parse_hive_partitions(EVIDENCE_HIVE / "01_create_tables_and_load.log")
    total_part_rows = sum(p["flight_count"] for p in partitions) if partitions else 16984354

    kpi_row([
        ("Database", "airline_analytics", "PostgreSQL Metastore"),
        ("Verified Total Rows", f"{total_part_rows:,}", "Sum of 28 partitions"),
        ("Table Types", "3 Ext / 2 Managed", "Verified via DDL"),
        ("Storage Format", "Parquet + Snappy", "Partitioned (year, month)"),
    ])

    tab_wh, tab_a, tab_b, tab_c, tab_d, tab_e, tab_f = st.tabs([
        "Warehouse & Partitions",
        "A: Top 5 Routes",
        "B: Carrier Punctuality",
        "C: Worst Months/Hours",
        "D: Top 10 Airports",
        "E: Yearly Trends",
        "F: Cancellations",
    ])

    with tab_wh:
        st.markdown("### Verified Hive Warehouse Tables (`airline_analytics`)")
        tbl_meta = pd.DataFrame([
            {"Table": "carriers_ref", "Type": "EXTERNAL", "Format": "TEXTFILE (TSV)", "Location": "/airline/reference_tsv/carriers", "Purpose": "Carrier code -> full airline name lookup"},
            {"Table": "airports_ref", "Type": "EXTERNAL", "Format": "TEXTFILE (TSV)", "Location": "/airline/reference_tsv/airports", "Purpose": "IATA code -> airport, city, state, lat/lon"},
            {"Table": "flights_staging_ext", "Type": "EXTERNAL", "Format": "TEXTFILE (CSV)", "Location": "/airline/processed/csv", "Purpose": "Staging table over cleaned 29-column CSVs"},
            {"Table": "flights_parquet", "Type": "MANAGED (Partitioned)", "Format": "PARQUET (SNAPPY)", "Location": "Hive Warehouse (year, month)", "Purpose": "Main 28-partition analytical fact table"},
            {"Table": "agg_top5_routes_per_carrier", "Type": "MANAGED", "Format": "PARQUET", "Location": "Hive Warehouse", "Purpose": "Materialized top-5 delayed routes per carrier"},
        ])
        st.dataframe(tbl_meta, use_container_width=True, hide_index=True)

        st.markdown("### Interactive 28-Partition Explorer (`flights_parquet`)")
        if partitions:
            p_df = pd.DataFrame(partitions)
            sel_yr = st.multiselect("Filter partitions by Year", sorted(p_df["year"].unique()), default=sorted(p_df["year"].unique()))
            p_filt = p_df[p_df["year"].isin(sel_yr)]
            st.plotly_chart(
                bar_vertical(p_filt, x="partition", y="flight_count", title="Flight Count per Hive Partition (year/month)", x_title="Partition", y_title="Flight Count", color="#38bdf8"),
                use_container_width=True,
            )
            interactive_table(p_filt, key_prefix="hive_parts", download_name="hive_partitions.csv", height=260)
        code_viewer("01_create_tables_and_load.sql", HIVE_DIR / "scripts" / "01_create_tables_and_load.sql", language="sql")

    with tab_a:
        st.markdown("### Query A: Top 5 Most Delayed Routes for Each Carrier")
        info_card("Analytical Question", "<p style='margin:0'>For every airline carrier, which 5 routes (>= 100 non-cancelled flights) have the highest average arrival delay?</p>")
        df_a = get_hive_table("A_top5_routes_per_carrier.csv")
        if not df_a.empty:
            carriers_a = sorted(df_a["uniquecarrier"].unique())
            sel_c = st.selectbox("Select Carrier to Inspect", ["All Carriers"] + carriers_a, key="hive_a_car")
            view_a = df_a if sel_c == "All Carriers" else df_a[df_a["uniquecarrier"] == sel_c]
            if sel_c != "All Carriers":
                view_a = view_a.copy()
                view_a["route"] = view_a["origin"] + " -> " + view_a["dest"]
                st.plotly_chart(
                    bar_horizontal(view_a.sort_values("avg_arr_delay", ascending=True), x="avg_arr_delay", y="route", title=f"Top 5 Delayed Routes for {sel_c}", x_title="Avg Arrival Delay (min)", color="#f87171", hover_data=["flight_count", "rank_in_carrier"]),
                    use_container_width=True,
                )
            interactive_table(view_a, key_prefix="hive_a", download_name="A_top5_routes_per_carrier.csv", height=320)
        code_viewer("SQL: 02_query_A_top5_routes.sql", HIVE_DIR / "scripts" / "02_query_A_top5_routes.sql", language="sql")

    with tab_b:
        st.markdown("### Query B: Carrier Punctuality (Avg Delay vs. On-Time Arrival %)")
        info_card("Analytical Question", "<p style='margin:0'>Which carriers are most and least punctual using both mean arrival delay and On-Time Performance (<code>ArrDelay &lt;= 15</code> min)?</p>")
        df_b = get_hive_table("B_carrier_punctuality.csv")
        if not df_b.empty:
            st.plotly_chart(
                bar_horizontal(df_b.sort_values("avg_arr_delay_min", ascending=True), x="avg_arr_delay_min", y="carrier_name", title="Average Arrival Delay by Carrier (minutes)", x_title="Avg Arrival Delay (min)", color="#38bdf8", hover_data=["carrier_code", "on_time_arr_pct", "valid_flights"], height=540),
                use_container_width=True,
            )
            interactive_table(df_b, key_prefix="hive_b", download_name="B_carrier_punctuality.csv", height=320)
            st.caption("Key Insight: Aloha (`AQ`, -1.22m) and Hawaiian (`HA`, -0.78m, 94.32% OTP) lead; ATA (`TZ`, 15.77m) and Atlantic Southeast (`EV`, 15.37m, 69.34% OTP) rank worst. Mean delay and OTP can diverge due to extreme tail delays.")
        code_viewer("SQL: 03_query_B_carrier_punctuality.sql", HIVE_DIR / "scripts" / "03_query_B_carrier_punctuality.sql", language="sql")

    with tab_c:
        st.markdown("### Query C: Worst Months & Scheduled Departure Hours (`CRSDepTime`)")
        df_c1 = get_hive_table("C1_worst_months.csv")
        df_c2 = get_hive_table("C2_worst_hours.csv")
        c1, c2 = st.columns(2)
        with c1:
            if not df_c1.empty:
                st.plotly_chart(
                    bar_vertical(df_c1.sort_values("month"), x="month", y="avg_arr_delay_min", title="Avg Arrival Delay by Month (1–12)", x_title="Month", y_title="Avg Arrival Delay (min)", color="#f59e0b"),
                    use_container_width=True,
                )
                interactive_table(df_c1, key_prefix="hive_c1", download_name="C1_worst_months.csv", height=260)
        with c2:
            if not df_c2.empty:
                st.plotly_chart(
                    line_multi(df_c2.sort_values("sched_dep_hour"), x="sched_dep_hour", y_cols=["avg_dep_delay_min", "avg_arr_delay_min"], labels={"avg_dep_delay_min": "Avg Dep Delay", "avg_arr_delay_min": "Avg Arr Delay"}, title="Delay Propagation by Scheduled Departure Hour", x_title="Scheduled Hour (0–23)", y_title="Minutes"),
                    use_container_width=True,
                )
                interactive_table(df_c2, key_prefix="hive_c2", download_name="C2_worst_hours.csv", height=260)
        code_viewer("SQL: 04_query_C1_worst_months.sql", HIVE_DIR / "scripts" / "04_query_C1_worst_months.sql", language="sql")
        code_viewer("SQL: 04_query_C2_worst_hours.sql", HIVE_DIR / "scripts" / "04_query_C2_worst_hours.sql", language="sql")

    with tab_d:
        st.markdown("### Query D: Top 10 Airports by Avg Departure Delay (`>= 10,000` Departures)")
        df_d = get_hive_table("D_top10_airports.csv")
        if not df_d.empty:
            df_d["label"] = df_d["iata"] + " (" + df_d["city"] + ", " + df_d["state"] + ")"
            st.plotly_chart(
                bar_horizontal(df_d.sort_values("avg_dep_delay_min", ascending=True), x="avg_dep_delay_min", y="label", title="Top 10 Most Delayed US Airports (>= 10,000 Departures)", x_title="Avg Departure Delay (min)", color="#f59e0b", hover_data=["total_departures", "avg_arr_delay_min"]),
                use_container_width=True,
            )
            interactive_table(df_d, key_prefix="hive_d", download_name="D_top10_airports.csv", height=300)
        code_viewer("SQL: 05_query_D_top10_airports.sql", HIVE_DIR / "scripts" / "05_query_D_top10_airports.sql", language="sql")

    with tab_e:
        st.markdown("### Query E: Year-wise Delay Trends (Full Period vs. Fair Jan–Apr Window)")
        st.warning("2008 contains **January–April only**. Always use Query E2 (`WHERE month BETWEEN 1 AND 4`) for fair year-over-year comparisons.")
        df_e1 = get_hive_table("E1_yearly_full.csv")
        df_e2 = get_hive_table("E2_yearly_jan_apr.csv")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### E1: Full Available Period")
            st.dataframe(df_e1, use_container_width=True, hide_index=True)
        with c2:
            st.markdown("#### E2: Fair Jan–Apr Comparison")
            st.dataframe(df_e2, use_container_width=True, hide_index=True)
        if not df_e2.empty:
            st.plotly_chart(
                line_multi(df_e2.sort_values("year"), x="year", y_cols=["avg_arr_delay_min", "avg_dep_delay_min"], labels={"avg_arr_delay_min": "Avg Arr Delay", "avg_dep_delay_min": "Avg Dep Delay"}, title="Fair Jan–Apr Delay Trend (2006 vs 2007 vs 2008)", x_title="Year", y_title="Average Delay (min)"),
                use_container_width=True,
            )
        code_viewer("SQL: 06_query_E1_yearly_full.sql", HIVE_DIR / "scripts" / "06_query_E1_yearly_full.sql", language="sql")
        code_viewer("SQL: 06_query_E2_yearly_jan_apr.sql", HIVE_DIR / "scripts" / "06_query_E2_yearly_jan_apr.sql", language="sql")

    with tab_f:
        st.markdown("### Query F: Monthly Cancellations & Cancellation Reasons")
        df_f1 = get_hive_table("F1_cancel_monthly.csv")
        df_f2 = get_hive_table("F2_cancel_reasons.csv")
        c1, c2 = st.columns(2)
        with c1:
            if not df_f2.empty:
                st.plotly_chart(bar_vertical(df_f2, x="reason_description", y="cancel_count", title="Cancellation Counts by Reason", x_title="Reason", y_title="Cancelled Flights", color="#f87171"), use_container_width=True)
                interactive_table(df_f2, key_prefix="hive_f2", download_name="F2_cancel_reasons.csv", height=220)
        with c2:
            if not df_f1.empty:
                interactive_table(df_f1, key_prefix="hive_f1", download_name="F1_cancel_monthly.csv", height=360)
        code_viewer("SQL: 07_query_F1_cancel_monthly.sql", HIVE_DIR / "scripts" / "07_query_F1_cancel_monthly.sql", language="sql")
        code_viewer("SQL: 07_query_F2_cancel_reasons.sql", HIVE_DIR / "scripts" / "07_query_F2_cancel_reasons.sql", language="sql")

    faculty_qa([
        ("Why is `flights_staging_ext` EXTERNAL while `flights_parquet` is MANAGED?", "The staging table points to `/airline/processed/csv` so dropping it never deletes our cleaned CSVs. `flights_parquet` is managed by Hive in `/user/hive/warehouse` with Snappy Parquet and 28 `(year, month)` partitions for fast partition pruning."),
        ("Why did Query C2 use `CRSDepTime` instead of `DepTime`?", "`CRSDepTime` is the scheduled departure time, which exists even when actual `DepTime` is delayed or missing, preventing survivorship bias."),
    ])
