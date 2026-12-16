"""Page 3: MapReduce Analytics — Job 1 (CarrierDelayAvg) & Job 2 (RouteFlightCount)."""

import pandas as pd
import streamlit as st
from components.architecture import render_mr_flow_graphviz
from components.charts import bar_horizontal
from components.ui import (
    code_viewer,
    concept_guide,
    faculty_qa,
    interactive_table,
    interpret_panel,
    kpi_row,
    section_header,
)
from config.settings import EVIDENCE_MR, MAPREDUCE_DIR
from data.loader import load_mr_job1, load_mr_job2, load_text
from utils.parsers import parse_mapreduce_log


def render() -> None:
    section_header(
        "BATCH COMPUTE ENGINE",
        "Java MapReduce Analytics",
        "Custom Java 8 MapReduce jobs compiled with Maven (hadoop-client 3.3.6) and executed on YARN.",
    )

    concept_guide(
        topic="Java MapReduce (Mapper, Combiner, Partitioner, Writable & Counters)",
        what="MapReduce is a batch processing model that splits computation into parallel Map tasks (extract/transform) and Reduce tasks (aggregate by key).",
        why="Computing carrier delay averages and route counts over 16.98M rows in parallel avoids single-node memory bottlenecks and demonstrates distributed shuffle/sort.",
        how="Mappers emit key-value pairs; Combiners pre-aggregate locally per map task; Partitioners assign keys to reducers; Reducers compute final results.",
        project_use="Job 1 (`CarrierDelayAvg`) implements custom `DelaySumCountWritable`, `DelaySumCountCombiner`, alphabetical `CarrierPartitioner`, and `FlightCounters`. Job 2 (`RouteFlightCount`) counts `Origin-Dest` per Year/Month.",
        output="Carrier delay averages split across 2 reducers (`part-r-00000` A–M, `part-r-00001` N–Z) and route-month flight counts.",
        takeaway="A Combiner for an average MUST emit (sum, count) pairs rather than averaging intermediate averages, which would be mathematically wrong.",
    )

    scope = st.radio("Select dataset run to inspect", ["full", "sample"], horizontal=True, format_func=lambda s: "Full Dataset (16.98M rows)" if s == "full" else "1% Sample Dataset (169.8k rows)")

    tab1, tab2, tab3 = st.tabs(["Job 1: CarrierDelayAvg", "Job 2: RouteFlightCount", "Implementation & Source Code"])

    with tab1:
        st.markdown("### Job 1: Average Arrival Delay per Carrier (`CarrierDelayAvg`)")
        render_mr_flow_graphviz(
            "CarrierDelayAvg",
            "Text(Carrier), (ArrDelay, 1)",
            "Sum partial (sum, count)",
            "A–M -> R0 | N–Z -> R1",
            "sum / count = AvgDelay",
        )

        df1 = load_mr_job1(scope)
        log1 = parse_mapreduce_log(EVIDENCE_MR / f"job1_{scope}.log")

        kpi_row([
            ("Job ID", log1.get("job_id", "N/A"), f"Maps: {log1.get('launched_maps', '?')} | Reduces: {log1.get('launched_reduces', '?')}"),
            ("Processed Records", f"{int(log1.get('processed_records', 0)):,}", f"Headers: {log1.get('header_records', '0')}"),
            ("Valid Delay Records", f"{int(log1.get('valid_records', 0)):,}", f"Missing ArrDelay: {int(log1.get('missing_delay', 0)):,}"),
            ("Combiner Reduction", f"{int(log1.get('combine_input_records', 0)):,}", f"-> {log1.get('combine_output_records', '?')} records"),
        ])

        if not df1.empty:
            st.plotly_chart(
                bar_horizontal(
                    df1.sort_values("avg_arr_delay_min", ascending=True),
                    x="avg_arr_delay_min",
                    y="carrier_code",
                    title=f"Average Arrival Delay by Carrier ({scope.upper()} MapReduce Output)",
                    x_title="Average Arrival Delay (minutes)",
                    y_title="UniqueCarrier",
                    hover_data=["valid_flight_count", "total_arr_delay_min", "output_partition"],
                    height=520,
                ),
                use_container_width=True,
            )

            st.markdown("#### CarrierDelayAvg Output Table & Column Dictionary")
            interactive_table(df1, key_prefix=f"mr1_{scope}", download_name=f"mr_job1_{scope}.csv", height=320)

            with st.expander("Column Definitions & Calculation Formulas"):
                st.markdown(
                    "- **`carrier_code`** (`UniqueCarrier`, col 8): IATA carrier code.\n"
                    "- **`total_arr_delay_min`**: Sum of valid `ArrDelay` (col 14) in minutes across all non-missing flights.\n"
                    "- **`valid_flight_count`**: Count of flights with numeric `ArrDelay` (excludes `NA`/empty/cancelled missing values).\n"
                    "- **`avg_arr_delay_min`**: `total_arr_delay_min / valid_flight_count` formatted to 2 decimal places.\n"
                    "- **`output_partition`**: Shows which reducer wrote the row (`part-r-00000` for A–M, `part-r-00001` for N–Z via `CarrierPartitioner`)."
                )

            interpret_panel(
                what_shows="Average arrival delay (minutes) and valid flight volume for all 21 carriers.",
                represents="Exact aggregation matching Hive Query B (`max_count_diff = 0`, `max_avg_diff = 0.0000`).",
                why_matters="Proves that the Java Combiner (`DelaySumCountWritable`) preserves exact arithmetic across distributed mappers.",
                technical_note=f"Combiner compressed {int(log1.get('combine_input_records', 0)):,} map output records into just {log1.get('combine_output_records', '?')} intermediate records before network shuffle.",
            )

    with tab2:
        st.markdown("### Job 2: Flight Count per Route per Month (`RouteFlightCount`)")
        render_mr_flow_graphviz(
            "RouteFlightCount",
            "(Origin-Dest, Year, Month), 1",
            "Sum partial counts",
            "HashPartitioner (2 Reducers)",
            "Total Route-Month Flights",
        )
        df2 = load_mr_job2(scope)
        log2 = parse_mapreduce_log(EVIDENCE_MR / f"job2_{scope}.log")

        kpi_row([
            ("Job ID", log2.get("job_id", "N/A"), f"Maps: {log2.get('launched_maps', '?')} | Reduces: {log2.get('launched_reduces', '?')}"),
            ("Valid Route Records", f"{int(log2.get('valid_records', 0)):,}", f"Invalid: {log2.get('invalid_records', '0')}"),
            ("Unique Route-Months", f"{len(df2):,}", "Output rows"),
            ("Top Route-Month Vol", f"{int(df2['flight_count'].max()):,}" if not df2.empty else "N/A", df2.iloc[0]["route"] if not df2.empty else ""),
        ])

        if not df2.empty:
            f_col1, f_col2 = st.columns(2)
            years_avail = sorted(df2["year"].unique().tolist())
            sel_years = f_col1.multiselect("Filter by Year", years_avail, default=years_avail, key=f"mr2_yr_{scope}")
            top_n = f_col2.slider("Top N routes in chart", 10, 30, 15, key=f"mr2_topn_{scope}")

            df2_f = df2[df2["year"].isin(sel_years)]
            agg_route = df2_f.groupby("route", as_index=False)["flight_count"].sum().sort_values("flight_count", ascending=False).head(top_n)
            st.plotly_chart(
                bar_horizontal(
                    agg_route.sort_values("flight_count", ascending=True),
                    x="flight_count",
                    y="route",
                    title=f"Top {top_n} Busiest Routes by Total Flights ({scope.upper()})",
                    x_title="Total Flights",
                    y_title="Route (Origin-Dest)",
                    color="#2dd4bf",
                ),
                use_container_width=True,
            )
            interactive_table(df2_f, key_prefix=f"mr2_{scope}", download_name=f"mr_job2_{scope}.csv", height=320)

    with tab3:
        st.markdown("### Java MapReduce Implementation Details")
        src_dir = MAPREDUCE_DIR / "src" / "main" / "java" / "com" / "airline" / "delay"
        code_viewer("DelaySumCountWritable.java (Custom Writable)", src_dir / "DelaySumCountWritable.java", language="java")
        code_viewer("CarrierDelayAvg.java (Mapper, Combiner, Partitioner, Reducer, Counters)", src_dir / "CarrierDelayAvg.java", language="java")
        code_viewer("RouteFlightCount.java (Job 2)", src_dir / "RouteFlightCount.java", language="java")
        code_viewer("pom.xml (Maven Build Configuration)", MAPREDUCE_DIR / "pom.xml", language="xml")
        with st.expander(f"Full Execution Log: job1_{scope}.log"):
            st.code(load_text(str(EVIDENCE_MR / f"job1_{scope}.log")), language="text")

    faculty_qa([
        ("Why couldn't we use LongWritable or DoubleWritable directly in Job 1's Combiner?", "Averaging averages across unequal mapper splits is mathematically invalid. `DelaySumCountWritable` stores `(delaySum, flightCount)` so the Combiner and Reducer sum both fields and divide only once at the end."),
        ("How did you verify your custom CarrierPartitioner worked?", "We ran Job 1 with 2 reducers: `part-r-00000` contains only carriers starting with `9E, A–M` (12 carriers) and `part-r-00001` contains only `N–Z` (9 carriers)."),
    ])
