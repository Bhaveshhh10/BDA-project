"""Page 7: Performance & Benchmarking — Sample vs. Full MapReduce Execution."""

import pandas as pd
import streamlit as st
from components.charts import bar_vertical
from components.ui import concept_guide, faculty_qa, info_card, kpi_row, section_header
from config.settings import EVIDENCE_MR
from data.loader import get_benchmarks, get_preprocessing_summary
from utils.parsers import parse_mapreduce_log


def render() -> None:
    section_header(
        "SCALE TESTING",
        "Performance & Benchmarking",
        "Sample (1% — 169,843 rows) vs. Full Dataset (16,984,354 rows) MapReduce execution measurements.",
    )

    concept_guide(
        topic="Scale Testing & Non-Linear Hadoop Overhead",
        what="Scale testing runs identical MapReduce jobs on a small representative sample and the full dataset to measure runtime behavior.",
        why="Verifies code correctness quickly on a 1% sample (~20s) before committing full cluster resources (~1 min), and reveals fixed vs. variable costs.",
        how="Both `CarrierDelayAvg` and `RouteFlightCount` were executed on `/airline/sample/flights_sample.csv` (~11 MB) and `/airline/processed/csv` (~1.5 GB) with 2 reducers.",
        project_use="Recorded wall-clock seconds in `results/benchmarks/mapreduce_benchmarks.csv` and task counters in `evidence/mapreduce/*.log`.",
        output="Job 1: 21s (sample) vs. 56s (full). Job 2: 22s (sample) vs. 62s (full).",
        takeaway="100x more input rows produced only ~2.7x–2.8x runtime because fixed YARN/JVM startup overhead (~15–20s) dominates small jobs.",
    )

    bench = get_benchmarks()
    prep = get_preprocessing_summary()
    sample_rows = prep.get("total_sample_rows", 169843)
    full_rows = prep.get("total_valid_rows", 16984354)

    kpi_row([
        ("Sample Dataset", f"{sample_rows:,} rows", "~11 MB CSV (1%)"),
        ("Full Dataset", f"{full_rows:,} rows", "~1.5 GB CSV (100x)"),
        ("Job 1 Runtime", "21s -> 56s", "Derived ratio: 2.67x"),
        ("Job 2 Runtime", "22s -> 62s", "Derived ratio: 2.82x"),
    ])

    if not bench.empty:
        bench_view = bench.copy()
        bench_view["label"] = bench_view["job"] + " (" + bench_view["dataset"] + ")"
        st.plotly_chart(
            bar_vertical(
                bench_view,
                x="label",
                y="elapsed_seconds",
                title="Measured Wall-Clock Execution Time (Seconds)",
                x_title="Job & Dataset Scope",
                y_title="Elapsed Seconds",
                color="#2dd4bf",
                hover_data=["status", "input_path"],
            ),
            use_container_width=True,
        )

        st.markdown("#### Saved Benchmark Table (`results/benchmarks/mapreduce_benchmarks.csv`)")
        st.dataframe(bench, use_container_width=True, hide_index=True)

        # Derived metrics clearly labeled
        st.markdown("#### Derived Scaling Comparison (Calculated from Measured Runtimes)")
        j1_s = float(bench[(bench["job"] == "Job1_CarrierDelayAvg") & (bench["dataset"] == "sample")]["elapsed_seconds"].iloc[0])
        j1_f = float(bench[(bench["job"] == "Job1_CarrierDelayAvg") & (bench["dataset"] == "full")]["elapsed_seconds"].iloc[0])
        j2_s = float(bench[(bench["job"] == "Job2_RouteFlightCount") & (bench["dataset"] == "sample")]["elapsed_seconds"].iloc[0])
        j2_f = float(bench[(bench["job"] == "Job2_RouteFlightCount") & (bench["dataset"] == "full")]["elapsed_seconds"].iloc[0])

        derived = pd.DataFrame([
            {
                "Job": "Job1_CarrierDelayAvg",
                "Sample_s": j1_s,
                "Full_s": j1_f,
                "Derived_Runtime_Ratio": f"{j1_f / j1_s:.2f}x (Full / Sample)",
                "Input_Row_Ratio": f"{full_rows / sample_rows:.1f}x",
                "Log_Maps_Sample_vs_Full": f"{parse_mapreduce_log(EVIDENCE_MR / 'job1_sample.log').get('launched_maps', '?')} vs {parse_mapreduce_log(EVIDENCE_MR / 'job1_full.log').get('launched_maps', '?')}",
            },
            {
                "Job": "Job2_RouteFlightCount",
                "Sample_s": j2_s,
                "Full_s": j2_f,
                "Derived_Runtime_Ratio": f"{j2_f / j2_s:.2f}x (Full / Sample)",
                "Input_Row_Ratio": f"{full_rows / sample_rows:.1f}x",
                "Log_Maps_Sample_vs_Full": f"{parse_mapreduce_log(EVIDENCE_MR / 'job2_sample.log').get('launched_maps', '?')} vs {parse_mapreduce_log(EVIDENCE_MR / 'job2_full.log').get('launched_maps', '?')}",
            },
        ])
        st.dataframe(derived, use_container_width=True, hide_index=True)
        st.caption("Note: `Derived_Runtime_Ratio` is computed directly as `Full_s / Sample_s` from the measured wall-clock seconds above.")

    info_card(
        "Why Scaling Is Non-Linear (2.7x Runtime for 100x Data)",
        "<p style='margin:0'>Every YARN MapReduce job incurs ~15–20 seconds of fixed overhead: client submission, HDFS staging, ApplicationMaster container allocation, and JVM startup. "
        "On the 11 MB sample, ~90% of the 21s runtime is fixed overhead; on the 1.5 GB full dataset, parallel map tasks (13 maps across 4 vCores) amortize that overhead efficiently.</p>",
    )

    faculty_qa([
        ("Why not claim a 37x speedup?", "Because sample vs. full measures fixed overhead amortization on a single Docker host—not horizontal node scaling. We report only measured wall-clock ratios."),
    ])
