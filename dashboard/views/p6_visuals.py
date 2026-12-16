"""Page 6: Visual Analytics — Interactive Plotly charts + original generated PNGs."""

import streamlit as st
from components.charts import bar_horizontal, bar_vertical, line_multi
from components.ui import info_card, section_header
from config.settings import RESULTS_CHARTS
from data.loader import get_hive_table, load_pig_tsv


def render() -> None:
    section_header(
        "VISUAL ANALYTICS",
        "Interactive & Publication Charts",
        "Explore all five project visualizations interactively with filters alongside the original Matplotlib PNG exports.",
    )

    view_mode = st.radio("Display Mode", ["Interactive Plotly + Original PNG", "Original Generated PNGs Only"], horizontal=True)

    # 1. Carrier Arrival Delay
    st.markdown("### 1. Average Arrival Delay & On-Time Performance by Carrier")
    df_b = get_hive_table("B_carrier_punctuality.csv")
    if not df_b.empty:
        carriers = sorted(df_b["carrier_code"].unique())
        sel_car = st.multiselect("Filter Carriers (Chart 1)", carriers, default=carriers, key="vis_car")
        df_b_f = df_b[df_b["carrier_code"].isin(sel_car)].sort_values("avg_arr_delay_min", ascending=True)
        if view_mode == "Interactive Plotly + Original PNG":
            c1, c2 = st.columns([1.15, 1])
            c1.plotly_chart(bar_horizontal(df_b_f, x="avg_arr_delay_min", y="carrier_name", title="Interactive: Avg Arrival Delay by Carrier", x_title="Minutes", color="#38bdf8", hover_data=["carrier_code", "on_time_arr_pct", "valid_flights"], height=480), use_container_width=True)
            c2.image((RESULTS_CHARTS / "01_avg_arrival_delay_by_carrier.png").read_bytes(), caption="Original Matplotlib Export", use_container_width=True)
        else:
            st.image((RESULTS_CHARTS / "01_avg_arrival_delay_by_carrier.png").read_bytes(), use_container_width=True)
        info_card("Chart 1 Interpretation", "<p style='margin:0'><b>Measured:</b> Mean arrival delay (min) &amp; OTP (&lt;=15m). <b>X:</b> Minutes | <b>Y:</b> Airline. <b>Takeaway:</b> Hawaiian/Aloha achieve negative mean arrival delays (&gt;93% OTP), whereas ATA (TZ) and Atlantic Southeast (EV) average &gt;15 min delay.</p>")

    # 2. Monthly Cancellation Rate
    st.markdown("### 2. Monthly Flight Cancellation Rate")
    df_m = load_pig_tsv("monthly_cancellation_rate.tsv", ["month", "total_flights", "cancelled_flights", "cancellation_pct"])
    if not df_m.empty:
        months = sorted(df_m["month"].unique())
        sel_m = st.multiselect("Filter Months (Chart 2)", months, default=months, key="vis_mon")
        df_m_f = df_m[df_m["month"].isin(sel_m)].sort_values("month")
        if view_mode == "Interactive Plotly + Original PNG":
            c1, c2 = st.columns([1.15, 1])
            c1.plotly_chart(bar_vertical(df_m_f, x="month", y="cancellation_pct", title="Interactive: Monthly Cancellation Rate (%)", x_title="Calendar Month (1–12)", y_title="Cancellation Rate (%)", color="#f87171", hover_data=["total_flights", "cancelled_flights"]), use_container_width=True)
            c2.image((RESULTS_CHARTS / "02_monthly_cancellation_rate.png").read_bytes(), caption="Original Matplotlib Export", use_container_width=True)
        else:
            st.image((RESULTS_CHARTS / "02_monthly_cancellation_rate.png").read_bytes(), use_container_width=True)
        info_card("Chart 2 Interpretation", "<p style='margin:0'><b>Measured:</b> Cancelled / Total flights (%). <b>X:</b> Calendar month | <b>Y:</b> Percentage. <b>Takeaway:</b> Winter months February (3.44%) and December (3.25%) show peak cancellations; May (1.13%) is lowest. Note: Months 1–4 include 2008.</p>")

    # 3. Top 10 Airports
    st.markdown("### 3. Top 10 US Airports by Average Departure Delay (>= 10,000 Departures)")
    df_d = get_hive_table("D_top10_airports.csv")
    if not df_d.empty:
        df_d["label"] = df_d["iata"] + " — " + df_d["city"] + ", " + df_d["state"]
        if view_mode == "Interactive Plotly + Original PNG":
            c1, c2 = st.columns([1.15, 1])
            c1.plotly_chart(bar_horizontal(df_d.sort_values("avg_dep_delay_min", ascending=True), x="avg_dep_delay_min", y="label", title="Interactive: Top 10 Delayed Airports", x_title="Avg Departure Delay (min)", color="#f59e0b", hover_data=["total_departures", "avg_arr_delay_min"]), use_container_width=True)
            c2.image((RESULTS_CHARTS / "03_top10_airports_dep_delay.png").read_bytes(), caption="Original Matplotlib Export", use_container_width=True)
        else:
            st.image((RESULTS_CHARTS / "03_top10_airports_dep_delay.png").read_bytes(), use_container_width=True)
        info_card("Chart 3 Interpretation", "<p style='margin:0'><b>Measured:</b> Mean departure delay (min) for airports with &gt;=10,000 departures. <b>Takeaway:</b> Major hubs ORD (18.72m), EWR (17.52m), and PHL (15.81m) experience the worst departure congestion.</p>")

    # 4. Hourly Delays
    st.markdown("### 4. Average Delay by Scheduled Departure Hour (`CRSDepTime`)")
    df_h = get_hive_table("C2_worst_hours.csv")
    if not df_h.empty:
        hr_range = st.slider("Hour Range (Chart 4)", 0, 23, (0, 23), key="vis_hr")
        df_h_f = df_h[(df_h["sched_dep_hour"] >= hr_range[0]) & (df_h["sched_dep_hour"] <= hr_range[1])].sort_values("sched_dep_hour")
        if view_mode == "Interactive Plotly + Original PNG":
            c1, c2 = st.columns([1.15, 1])
            c1.plotly_chart(line_multi(df_h_f, x="sched_dep_hour", y_cols=["avg_dep_delay_min", "avg_arr_delay_min"], labels={"avg_dep_delay_min": "Avg Dep Delay", "avg_arr_delay_min": "Avg Arr Delay"}, title="Interactive: Delay by Scheduled Hour", x_title="Hour (0–23)", y_title="Minutes"), use_container_width=True)
            c2.image((RESULTS_CHARTS / "04_avg_delay_by_dep_hour.png").read_bytes(), caption="Original Matplotlib Export", use_container_width=True)
        else:
            st.image((RESULTS_CHARTS / "04_avg_delay_by_dep_hour.png").read_bytes(), use_container_width=True)
        info_card("Chart 4 Interpretation", "<p style='margin:0'><b>Measured:</b> Mean departure &amp; arrival delay by scheduled departure hour. <b>Takeaway:</b> Delays compound throughout the day, peaking in the late evening (19:00–22:00) due to cascading aircraft turnaround delays.</p>")

    # 5. Yearly Comparison
    st.markdown("### 5. Year-wise Delay Comparison (Jan–Apr Fair Window vs. Full Period)")
    df_e2 = get_hive_table("E2_yearly_jan_apr.csv")
    if not df_e2.empty:
        if view_mode == "Interactive Plotly + Original PNG":
            c1, c2 = st.columns([1.15, 1])
            c1.plotly_chart(line_multi(df_e2.sort_values("year"), x="year", y_cols=["avg_arr_delay_min", "avg_dep_delay_min"], labels={"avg_arr_delay_min": "Jan–Apr Avg Arr Delay", "avg_dep_delay_min": "Jan–Apr Avg Dep Delay"}, title="Interactive: Fair Jan–Apr Trend (2006–2008)", x_title="Year", y_title="Minutes"), use_container_width=True)
            c2.image((RESULTS_CHARTS / "05_yearly_delay_comparison.png").read_bytes(), caption="Original Matplotlib Export", use_container_width=True)
        else:
            st.image((RESULTS_CHARTS / "05_yearly_delay_comparison.png").read_bytes(), use_container_width=True)
        info_card("Chart 5 Interpretation", "<p style='margin:0'><b>Measured:</b> Avg arrival/departure delay &amp; OTP% across 2006, 2007, and 2008 (Jan–Apr). <b>Takeaway:</b> Controlling for seasonality (Jan–Apr only), average arrival delay jumped from 6.83m (2006) to 10.23m (2007) and 10.27m (2008).</p>")
