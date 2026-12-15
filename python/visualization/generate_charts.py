#!/usr/bin/env python3
"""
Generate 5 publication-quality Matplotlib/Seaborn charts from actual Hive & Pig outputs.
All values are read directly from results/hive/*.csv and results/pig/*.tsv (zero hardcoded numbers).
"""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

BASE_DIR = Path(__file__).resolve().parents[2]
HIVE_DIR = BASE_DIR / "results" / "hive"
PIG_DIR = BASE_DIR / "results" / "pig"
CHARTS_DIR = BASE_DIR / "results" / "charts"

sns.set_theme(style="whitegrid", font_scale=1.05)


def short_carrier(name: str, code: str) -> str:
    clean = str(name).split("(")[0].strip()
    if len(clean) > 26:
        clean = clean[:24].rstrip() + ".."
    return f"{clean} ({code})"


def chart_1_carrier_delay():
    df = pd.read_csv(HIVE_DIR / "B_carrier_punctuality.csv")
    df = df.sort_values("avg_arr_delay_min", ascending=True)
    labels = [short_carrier(r["carrier_name"], r["carrier_code"]) for _, r in df.iterrows()]

    fig, ax = plt.subplots(figsize=(11, 7.5))
    colors = ["#2ca02c" if v <= 0 else ("#1f77b4" if v < 10 else "#d62728") for v in df["avg_arr_delay_min"]]
    bars = ax.barh(labels, df["avg_arr_delay_min"], color=colors, edgecolor="black", linewidth=0.5)
    ax.axvline(0, color="black", linewidth=0.8)

    for bar, (_, row) in zip(bars, df.iterrows()):
        w = bar.get_width()
        offset = 0.25 if w >= 0 else -0.25
        ha = "left" if w >= 0 else "right"
        ax.text(w + offset, bar.get_y() + bar.get_height() / 2,
                f"{w:.2f}m  (OTP: {row['on_time_arr_pct']:.1f}%)",
                va="center", ha=ha, fontsize=8.5)

    ax.set_title("Average Arrival Delay & On-Time Performance by Carrier (2006–Apr 2008)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Average Arrival Delay (minutes)")
    ax.set_xlim(df["avg_arr_delay_min"].min() - 4.5, df["avg_arr_delay_min"].max() + 5.5)
    plt.tight_layout()
    out = CHARTS_DIR / "01_avg_arrival_delay_by_carrier.png"
    fig.savefig(out, dpi=200)
    plt.close(fig)
    print(f"Saved {out}")


def chart_2_monthly_cancellation():
    df = pd.read_csv(PIG_DIR / "monthly_cancellation_rate.tsv", sep="\t",
                     names=["month", "total_flights", "cancelled_flights", "cancellation_pct"])
    df = df.sort_values("month")
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    df["month_name"] = [month_names[m - 1] for m in df["month"]]

    fig, ax1 = plt.subplots(figsize=(10.5, 5.5))
    bars = ax1.bar(df["month_name"], df["cancellation_pct"], color="#e74c3c", alpha=0.85, edgecolor="black", linewidth=0.5)
    for bar, val in zip(bars, df["cancellation_pct"]):
        ax1.text(bar.get_x() + bar.get_width() / 2, val + 0.07, f"{val:.2f}%", ha="center", va="bottom", fontsize=9)

    ax1.set_title("Monthly Flight Cancellation Rate (2006–Apr 2008; Jan–Apr include 2008)", fontsize=13, fontweight="bold", pad=12)
    ax1.set_xlabel("Calendar Month")
    ax1.set_ylabel("Cancellation Rate (%)")
    ax1.set_ylim(0, df["cancellation_pct"].max() * 1.18)
    plt.tight_layout()
    out = CHARTS_DIR / "02_monthly_cancellation_rate.png"
    fig.savefig(out, dpi=200)
    plt.close(fig)
    print(f"Saved {out}")


def chart_3_top10_airports():
    df = pd.read_csv(HIVE_DIR / "D_top10_airports.csv")
    df = df.sort_values("avg_dep_delay_min", ascending=True)
    labels = [f"{r['iata']} — {r['city']}, {r['state']}" for _, r in df.iterrows()]

    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    bars = ax.barh(labels, df["avg_dep_delay_min"], color="#ff7f0e", edgecolor="black", linewidth=0.5)
    for bar, (_, row) in zip(bars, df.iterrows()):
        w = bar.get_width()
        ax.text(w + 0.2, bar.get_y() + bar.get_height() / 2,
                f"{w:.2f}m  ({int(row['total_departures']):,} flights)",
                va="center", ha="left", fontsize=9)

    ax.set_title("Top 10 US Airports by Average Departure Delay (>= 10,000 Departures)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Average Departure Delay (minutes)")
    ax.set_xlim(0, df["avg_dep_delay_min"].max() + 6.5)
    plt.tight_layout()
    out = CHARTS_DIR / "03_top10_airports_dep_delay.png"
    fig.savefig(out, dpi=200)
    plt.close(fig)
    print(f"Saved {out}")


def chart_4_hourly_delays():
    df = pd.read_csv(HIVE_DIR / "C2_worst_hours.csv")
    df = df.sort_values("sched_dep_hour")

    fig, ax = plt.subplots(figsize=(10.5, 5.5))
    ax.plot(df["sched_dep_hour"], df["avg_dep_delay_min"], marker="o", linewidth=2.2, label="Avg Departure Delay (min)", color="#1f77b4")
    ax.plot(df["sched_dep_hour"], df["avg_arr_delay_min"], marker="s", linewidth=2.2, label="Avg Arrival Delay (min)", color="#d62728")
    ax.axhline(0, color="gray", linestyle="--", linewidth=0.8)

    ax.set_title("Average Delay by Scheduled Departure Hour (CRSDepTime)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Scheduled Departure Hour (0–23)")
    ax.set_ylabel("Average Delay (minutes)")
    ax.set_xticks(range(0, 24))
    ax.legend()
    plt.tight_layout()
    out = CHARTS_DIR / "04_avg_delay_by_dep_hour.png"
    fig.savefig(out, dpi=200)
    plt.close(fig)
    print(f"Saved {out}")


def chart_5_yearly_comparison():
    df_ja = pd.read_csv(HIVE_DIR / "E2_yearly_jan_apr.csv").sort_values("year")
    df_full = pd.read_csv(HIVE_DIR / "E1_yearly_full.csv").sort_values("year")

    fig, axes = plt.subplots(1, 2, figsize=(12, 5.2))

    # Left: Fair Jan-Apr Delay Comparison
    x = range(len(df_ja))
    width = 0.35
    b1 = axes[0].bar([i - width / 2 for i in x], df_ja["avg_arr_delay_min"], width, label="Avg Arrival Delay", color="#1f77b4", edgecolor="black", linewidth=0.5)
    b2 = axes[0].bar([i + width / 2 for i in x], df_ja["avg_dep_delay_min"], width, label="Avg Departure Delay", color="#ff7f0e", edgecolor="black", linewidth=0.5)
    for bar in list(b1) + list(b2):
        h = bar.get_height()
        axes[0].text(bar.get_x() + bar.get_width() / 2, h + 0.2, f"{h:.2f}", ha="center", va="bottom", fontsize=9)
    axes[0].set_xticks(list(x))
    axes[0].set_xticklabels([str(y) for y in df_ja["year"]])
    axes[0].set_title("Fair Comparison: Jan–Apr Delays (2006 vs 2007 vs 2008)", fontsize=11.5, fontweight="bold")
    axes[0].set_ylabel("Average Delay (minutes)")
    axes[0].set_ylim(0, max(df_ja["avg_arr_delay_min"].max(), df_ja["avg_dep_delay_min"].max()) * 1.2)
    axes[0].legend()

    # Right: On-Time Arrival % (Jan-Apr vs Full Available)
    b3 = axes[1].bar([i - width / 2 for i in x], df_ja["on_time_arr_pct"], width, label="Jan–Apr On-Time %", color="#2ca02c", edgecolor="black", linewidth=0.5)
    b4 = axes[1].bar([i + width / 2 for i in x], df_full["on_time_arr_pct"], width, label="Full Available Period On-Time %", color="#9467bd", edgecolor="black", linewidth=0.5)
    for bar in list(b3) + list(b4):
        h = bar.get_height()
        axes[1].text(bar.get_x() + bar.get_width() / 2, h + 0.5, f"{h:.1f}%", ha="center", va="bottom", fontsize=9)
    axes[1].set_xticks(list(x))
    axes[1].set_xticklabels(["2006", "2007", "2008\n(Jan–Apr only)"])
    axes[1].set_title("On-Time Arrival % (<= 15 min) by Year", fontsize=11.5, fontweight="bold")
    axes[1].set_ylabel("On-Time Arrival (%)")
    axes[1].set_ylim(0, 100)
    axes[1].legend()

    plt.tight_layout()
    out = CHARTS_DIR / "05_yearly_delay_comparison.png"
    fig.savefig(out, dpi=200)
    plt.close(fig)
    print(f"Saved {out}")


def main():
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    chart_1_carrier_delay()
    chart_2_monthly_cancellation()
    chart_3_top10_airports()
    chart_4_hourly_delays()
    chart_5_yearly_comparison()
    print("All 5 charts generated successfully.")


if __name__ == "__main__":
    main()
