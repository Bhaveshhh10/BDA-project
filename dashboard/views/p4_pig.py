"""Page 4: Apache Pig Analytics — Cancellations, Carrier/Airport Joins, and Route Delays."""

import streamlit as st
from components.charts import bar_horizontal, bar_vertical, line_multi
from components.ui import (
    code_viewer,
    concept_guide,
    faculty_qa,
    interactive_table,
    interpret_panel,
    kpi_row,
    section_header,
)
from config.settings import PIG_DIR
from data.loader import load_pig_tsv


def render() -> None:
    section_header(
        "DATAFLOW ANALYTICS",
        "Apache Pig 0.17.0 Analytics",
        "Relational dataflow scripts executed in MapReduce mode on YARN across 16,984,354 flight records.",
    )

    concept_guide(
        topic="Apache Pig & Pig Latin Dataflows",
        what="Apache Pig is a high-level dataflow platform that compiles Pig Latin scripts into sequences of MapReduce jobs.",
        why="Writing multi-table joins and multi-step aggregations directly in Java MapReduce is verbose; Pig expresses them concisely.",
        how="Pig parses `LOAD -> FILTER -> SPLIT/JOIN/GROUP -> FOREACH -> ORDER -> STORE` into a logical plan, optimizes it, and submits MR jobs to YARN.",
        project_use="We authored 2 Pig scripts using 11 operators (`LOAD`, `FILTER`, `SPLIT`, `FOREACH`, `GROUP`, `JOIN`, `CROSS`, `ORDER`, `LIMIT`, `DISTINCT`, `UNION`) against `/airline/processed/csv` and `/airline/reference/*.tsv`.",
        output="6 exported TSV result files covering cancellation reasons, monthly cancellation trends, named carrier delays, and top 25 delayed routes.",
        takeaway="Using clean tab-separated reference files (`carriers_clean.tsv`, `airports_clean.tsv`) prevented embedded commas in carrier names from breaking `PigStorage`.",
    )

    df_reasons = load_pig_tsv("cancellation_reasons.tsv", ["Code", "Reason", "CancelCount", "PctOfCancelled"])
    df_distinct = load_pig_tsv("distinct_cancel_codes.tsv", ["CancellationCode"])
    df_monthly = load_pig_tsv("monthly_cancellation_rate.tsv", ["Month", "TotalFlights", "CancelledFlights", "CancellationPct"])
    df_ym = load_pig_tsv("monthly_ym_cancellation_rate.tsv", ["Year", "Month", "TotalFlights", "CancelledFlights", "CancellationPct"])
    df_carriers = load_pig_tsv("carrier_delay_named.tsv", ["CarrierCode", "CarrierName", "ValidFlights", "AvgArrDelay", "AvgDepDelay"])
    df_routes = load_pig_tsv(
        "top_delayed_routes_named.tsv",
        ["Origin", "OriginAirport", "OriginCity", "OriginState", "Dest", "DestAirport", "DestCity", "DestState", "FlightCount", "AvgArrDelay", "AvgDepDelay"],
    )

    total_cancelled = int(df_reasons["CancelCount"].sum()) if not df_reasons.empty else 0
    kpi_row([
        ("Total Cancellations", f"{total_cancelled:,}", "Codes A–D verified"),
        ("Operators Used", "11", "LOAD to UNION/SPLIT"),
        ("Named Carriers", f"{len(df_carriers)}", "Joined carriers_clean.tsv"),
        ("Top Delayed Routes", f"{len(df_routes)}", "Min >= 1,000 flights"),
    ])

    tabs = st.tabs([
        "1. Cancellation Reasons",
        "2. Distinct Codes",
        "3. Monthly Trends",
        "4. Carrier Delays",
        "5. Airport & Top Routes",
        "6. Pig Scripts",
    ])

    with tabs[0]:
        st.markdown("#### Cancellation Reasons (`SPLIT` + `UNION` + `CROSS`)")
        st.caption("Flow: `LOAD flights -> FILTER Cancelled == 1 -> SPLIT (A/B/C/D/Other) -> UNION -> GROUP -> CROSS total -> ORDER DESC`")
        if not df_reasons.empty:
            c1, c2 = st.columns([1.2, 1])
            with c1:
                st.plotly_chart(
                    bar_vertical(df_reasons, x="Reason", y="PctOfCancelled", title="Share of Cancellations by Reason (%)", x_title="Reason", y_title="% of Cancelled Flights", color="#f87171", hover_data=["Code", "CancelCount"]),
                    use_container_width=True,
                )
            with c2:
                interactive_table(df_reasons, key_prefix="pig_reasons", download_name="pig_cancellation_reasons.csv", height=240)
            interpret_panel(
                what_shows="Breakdown of all 347,124 cancelled flights across the 4 official DOT cancellation codes.",
                represents="A (Carrier: 42.78%), B (Weather: 36.18%), C (NAS/Airspace: 20.98%), D (Security: 0.06%).",
                why_matters="Airline-controllable carrier issues and weather together drive ~79% of all cancellations.",
                technical_note="Pig uses `CROSS` against a 1-tuple `ALL` aggregation to compute exact percentages in a single script.",
            )

    with tabs[1]:
        st.markdown("#### Distinct Cancellation Codes (`DISTINCT`)")
        st.caption("Flow: `FILTER Cancelled == 1 -> FOREACH CancellationCode -> DISTINCT`")
        if not df_distinct.empty:
            st.dataframe(df_distinct, use_container_width=True, hide_index=True)
            st.info("Verified that only codes `A`, `B`, `C`, and `D` appear among cancelled flights (`0` blank/unknown cancellation codes in the 2006–Apr 2008 dataset).")

    with tabs[2]:
        st.markdown("#### Monthly Cancellation Trends (`GROUP BY` + `ORDER`)")
        st.caption("Flow: `LOAD -> FILTER valid -> GROUP BY Month (and Year, Month) -> COUNT_STAR & SUM(Cancelled) -> ORDER`")
        if not df_monthly.empty:
            st.plotly_chart(
                bar_vertical(df_monthly.sort_values("Month"), x="Month", y="CancellationPct", title="Calendar Month Cancellation Rate (%) — 2006–Apr 2008", x_title="Month (1–12; Months 1–4 include 2008)", y_title="Cancellation Rate (%)", color="#f59e0b", hover_data=["TotalFlights", "CancelledFlights"]),
                use_container_width=True,
            )
            interactive_table(df_monthly, key_prefix="pig_m", download_name="pig_monthly_cancellation.csv", height=260)
        if not df_ym.empty:
            with st.expander("View Year-Month Breakdown (28 rows: 2006/1–12, 2007/1–12, 2008/1–4)"):
                df_ym["YearMonth"] = df_ym["Year"].astype(str) + "-" + df_ym["Month"].astype(str).str.zfill(2)
                st.plotly_chart(
                    line_multi(df_ym.sort_values(["Year", "Month"]), x="YearMonth", y_cols=["CancellationPct"], labels={"CancellationPct": "Cancellation %"}, title="Year-Month Cancellation Rate Trajectory", x_title="Year-Month", y_title="Cancellation %"),
                    use_container_width=True,
                )
                interactive_table(df_ym, key_prefix="pig_ym", download_name="pig_ym_cancellation.csv", height=260)

    with tabs[3]:
        st.markdown("#### Carrier Delays Joined with Carrier Names (`JOIN`)")
        st.caption("Flow: `GROUP BY UniqueCarrier -> AVG(ArrDelay), AVG(DepDelay) -> LEFT OUTER JOIN carriers_clean.tsv -> ORDER DESC`")
        if not df_carriers.empty:
            st.plotly_chart(
                bar_horizontal(df_carriers.sort_values("AvgArrDelay", ascending=True), x="AvgArrDelay", y="CarrierName", title="Average Arrival Delay by Carrier (Pig Join Output)", x_title="Avg Arrival Delay (min)", color="#38bdf8", hover_data=["CarrierCode", "ValidFlights", "AvgDepDelay"], height=540),
                use_container_width=True,
            )
            interactive_table(df_carriers, key_prefix="pig_car", download_name="pig_carrier_delays.csv", height=300)

    with tabs[4]:
        st.markdown("#### Top 25 Delayed Routes with Origin & Destination Airport Details")
        st.caption("Flow: `GROUP BY (Origin, Dest) -> FILTER FlightCount >= 1000 -> JOIN airports (Origin) -> JOIN airports (Dest) -> ORDER DESC -> LIMIT 25`")
        if not df_routes.empty:
            df_routes["Route"] = df_routes["Origin"] + " -> " + df_routes["Dest"]
            st.plotly_chart(
                bar_horizontal(df_routes.sort_values("AvgArrDelay", ascending=True), x="AvgArrDelay", y="Route", title="Top 25 Most Delayed Routes (>= 1,000 Flights)", x_title="Avg Arrival Delay (min)", color="#f87171", hover_data=["OriginCity", "DestCity", "FlightCount", "AvgDepDelay"], height=560),
                use_container_width=True,
            )
            interactive_table(df_routes, key_prefix="pig_routes", download_name="pig_top_delayed_routes.csv", height=320)

    with tabs[5]:
        code_viewer("01_cancellations_analysis.pig", PIG_DIR / "scripts" / "01_cancellations_analysis.pig", language="sql")
        code_viewer("02_carrier_airport_route_analysis.pig", PIG_DIR / "scripts" / "02_carrier_airport_route_analysis.pig", language="sql")

    faculty_qa([
        ("Why did Pig use `COUNT_STAR` instead of `COUNT`?", "`COUNT(bag)` ignores tuples with leading null fields, whereas `COUNT_STAR(bag)` counts every tuple in the group, ensuring exact total flight denominators."),
        ("Why filter `FlightCount >= 1000` in the route analysis?", "Without a minimum volume threshold, rare charter/diverted routes with 1–5 flights and a single extreme delay would dominate the top 25."),
    ])
