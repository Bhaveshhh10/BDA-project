"""Airline Intelligence — Enterprise Big Data Analytics Platform (Streamlit Entry Point)."""

import sys
from pathlib import Path

DASHBOARD_ROOT = Path(__file__).resolve().parent
if str(DASHBOARD_ROOT) not in sys.path:
    sys.path.insert(0, str(DASHBOARD_ROOT))

import streamlit as st
from components.theme import inject_theme
from config.settings import PAGES
from views import (
    p1_overview,
    p2_data_hdfs,
    p3_mapreduce,
    p4_pig,
    p5_hive,
    p6_visuals,
    p7_performance,
    p8_architecture,
    p9_documentation,
    presentation_mode,
)

st.set_page_config(
    page_title="Airline Intelligence | Distributed Flight Analysis",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

with st.sidebar:
    st.markdown("## AIRLINE INTELLIGENCE")
    st.caption("Big Data Analytics · Distributed Flight Analysis")
    pres_mode = st.toggle("Faculty Presentation Mode", value=False, help="Clean 9-slide guided presentation view for projector demos.")

inject_theme(presentation_mode=pres_mode)

PAGE_ROUTER = {
    "Executive Overview": p1_overview.render,
    "Data & HDFS Explorer": p2_data_hdfs.render,
    "MapReduce Analytics": p3_mapreduce.render,
    "Apache Pig Analytics": p4_pig.render,
    "Apache Hive Analytics": p5_hive.render,
    "Visual Analytics": p6_visuals.render,
    "Performance & Benchmarking": p7_performance.render,
    "System Architecture": p8_architecture.render,
    "Documentation & Report": p9_documentation.render,
}

if pres_mode:
    with st.sidebar:
        st.divider()
        st.markdown("**PRESENTATION SLIDES**")
        slide_choice = st.radio(
            "Jump to slide",
            range(len(presentation_mode.SLIDES)),
            index=st.session_state.get("pres_slide", 0),
            format_func=lambda i: presentation_mode.SLIDES[i][0],
        )
        if slide_choice != st.session_state.get("pres_slide", 0):
            st.session_state.pres_slide = slide_choice
            st.rerun()
        st.divider()
        st.caption("Toggle Presentation Mode off to return to the full analytics platform.")
    presentation_mode.render()
else:
    with st.sidebar:
        st.divider()
        selected_page = st.radio("PLATFORM NAVIGATION", PAGES, label_visibility="visible")
        st.divider()
        st.markdown("**DATA SOURCE POLICY**")
        st.caption("Displays verified outputs from `results/`, `evidence/`, and `data/processed/`. Does not duplicate datasets or rerun Hadoop jobs.")

    PAGE_ROUTER[selected_page]()

st.divider()
st.caption("Airline Intelligence · BDA End-Semester Project (P6) · 2006, 2007 & Jan–Apr 2008 (16,984,354 records)")
