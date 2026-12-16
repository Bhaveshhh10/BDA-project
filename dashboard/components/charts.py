"""Enterprise Plotly chart builders with consistent dark-navy styling."""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


def _apply_layout(fig: go.Figure, title: str, x_title: str = "", y_title: str = "", height: int = 420) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color="#f4f7fb"), x=0.01),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(17,25,44,0.65)",
        font=dict(family="Inter, sans-serif", color="#cbd5e1", size=12),
        height=height,
        margin=dict(l=20, r=20, t=48, b=36),
        xaxis=dict(title=x_title, gridcolor="#1e2c48", zerolinecolor="#334155"),
        yaxis=dict(title=y_title, gridcolor="#1e2c48", zerolinecolor="#334155"),
        legend=dict(bgcolor="rgba(15,23,41,0.7)", bordercolor="#22304d", borderwidth=1),
    )
    return fig


def bar_horizontal(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    x_title: str,
    y_title: str = "",
    color: str = "#38bdf8",
    hover_data=None,
    height: int = 460,
) -> go.Figure:
    fig = px.bar(
        df,
        x=x,
        y=y,
        orientation="h",
        hover_data=hover_data,
        color_discrete_sequence=[color],
    )
    fig.update_traces(marker_line_color="#0b111e", marker_line_width=0.6)
    return _apply_layout(fig, title, x_title, y_title, height=height)


def bar_vertical(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    x_title: str,
    y_title: str,
    color: str = "#2dd4bf",
    hover_data=None,
    height: int = 400,
) -> go.Figure:
    fig = px.bar(df, x=x, y=y, hover_data=hover_data, color_discrete_sequence=[color])
    fig.update_traces(marker_line_color="#0b111e", marker_line_width=0.6)
    return _apply_layout(fig, title, x_title, y_title, height=height)


def line_multi(
    df: pd.DataFrame,
    x: str,
    y_cols: list,
    labels: dict,
    title: str,
    x_title: str,
    y_title: str,
    height: int = 400,
) -> go.Figure:
    colors = ["#38bdf8", "#f59e0b", "#2dd4bf", "#f87171"]
    fig = go.Figure()
    for idx, col in enumerate(y_cols):
        fig.add_trace(
            go.Scatter(
                x=df[x],
                y=df[col],
                mode="lines+markers",
                name=labels.get(col, col),
                line=dict(width=2.4, color=colors[idx % len(colors)]),
                marker=dict(size=6),
            )
        )
    return _apply_layout(fig, title, x_title, y_title, height=height)
