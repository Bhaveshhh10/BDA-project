"""Enterprise dark-navy / charcoal CSS design system for Airline Intelligence."""

import streamlit as st


def inject_theme(presentation_mode: bool = False) -> None:
    font_scale = "1.08" if presentation_mode else "1.0"
    h1_size = "2.2rem" if presentation_mode else "1.85rem"
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            font-size: calc(15px * {font_scale});
        }}

        .stApp {{
            background-color: #0b111e;
            color: #eef2f8;
        }}

        [data-testid="stSidebar"] {{
            background-color: #0f1729;
            border-right: 1px solid #22304d;
        }}

        h1, h2, h3, h4 {{
            color: #f4f7fb !important;
            font-weight: 600 !important;
            letter-spacing: -0.015em;
        }}

        h1 {{ font-size: {h1_size} !important; }}

        .ai-kicker {{
            color: #2dd4bf;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            margin-bottom: 0.25rem;
        }}

        .ai-subtitle {{
            color: #93a4bf;
            font-size: 0.98rem;
            margin-top: -0.35rem;
            margin-bottom: 1.1rem;
        }}

        .ai-hero {{
            background: linear-gradient(135deg, #131e35 0%, #0f1729 100%);
            border: 1px solid #243452;
            border-left: 3px solid #2dd4bf;
            border-radius: 8px;
            padding: 1.4rem 1.6rem;
            margin-bottom: 1.25rem;
        }}

        .ai-card {{
            background-color: #131d33;
            border: 1px solid #22304d;
            border-radius: 8px;
            padding: 1rem 1.15rem;
            margin-bottom: 0.75rem;
        }}

        .ai-card-title {{
            color: #38bdf8;
            font-size: 0.8rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-bottom: 0.35rem;
        }}

        .ai-badge {{
            display: inline-block;
            padding: 0.18rem 0.55rem;
            font-size: 0.75rem;
            font-weight: 600;
            border-radius: 4px;
            background-color: #182946;
            border: 1px solid #2a4066;
            color: #2dd4bf;
            margin-right: 0.4rem;
        }}

        .ai-badge-warn {{
            color: #fbbf24;
            border-color: #5c4618;
            background-color: #261e0c;
        }}

        [data-testid="stMetric"] {{
            background-color: #131d33;
            border: 1px solid #22304d;
            border-radius: 8px;
            padding: 0.9rem 1rem;
        }}

        [data-testid="stMetricLabel"] {{
            color: #93a4bf !important;
            font-size: 0.78rem !important;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}

        [data-testid="stMetricValue"] {{
            color: #f4f7fb !important;
            font-size: 1.55rem !important;
            font-weight: 600 !important;
        }}

        [data-testid="stExpander"] {{
            background-color: #11192c;
            border: 1px solid #22304d;
            border-radius: 8px;
        }}

        code, pre {{
            font-family: 'JetBrains Mono', monospace !important;
        }}

        .stTabs [data-baseweb="tab-list"] {{
            gap: 0.4rem;
            border-bottom: 1px solid #22304d;
        }}

        .stTabs [data-baseweb="tab"] {{
            background-color: #11192c;
            border: 1px solid #22304d;
            border-bottom: none;
            border-radius: 6px 6px 0 0;
            color: #93a4bf;
            padding: 0.45rem 0.95rem;
        }}

        .stTabs [aria-selected="true"] {{
            background-color: #172542 !important;
            color: #2dd4bf !important;
            border-color: #2dd4bf !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
