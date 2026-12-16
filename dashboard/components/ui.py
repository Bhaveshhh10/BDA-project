"""Reusable UI building blocks for Airline Intelligence."""

from pathlib import Path
from typing import Dict, List, Optional, Tuple
import pandas as pd
import streamlit as st


def section_header(kicker: str, title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="ai-kicker">{kicker}</div>'
        f'<h1 style="margin-top:0;">{title}</h1>'
        f'<p class="ai-subtitle">{subtitle}</p>',
        unsafe_allow_html=True,
    )


def kpi_row(items: List[Tuple[str, str, Optional[str]]]) -> None:
    cols = st.columns(len(items))
    for col, (label, value, delta) in zip(cols, items):
        col.metric(label=label, value=value, delta=delta)


def info_card(title: str, body_html: str) -> None:
    st.markdown(
        f'<div class="ai-card"><div class="ai-card-title">{title}</div><div>{body_html}</div></div>',
        unsafe_allow_html=True,
    )


def concept_guide(
    topic: str,
    what: str,
    why: str,
    how: str,
    project_use: str,
    output: str,
    takeaway: str,
    expanded: bool = False,
) -> None:
    """Render the 6-part contextual learning guide for a Big Data topic."""
    with st.expander(f"Concept Guide: {topic} (What / Why / How / Our Project)", expanded=expanded):
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"**1. What is it?**\n{what}")
            st.markdown(f"**2. Why do we need it?**\n{why}")
            st.markdown(f"**3. How does it work?**\n{how}")
        with c2:
            st.markdown(f"**4. How did we use it in this project?**\n{project_use}")
            st.markdown(f"**5. What did it produce?**\n{output}")
            st.info(f"**6. Key Takeaway:** {takeaway}")


def interpret_panel(what_shows: str, represents: str, why_matters: str, technical_note: str) -> None:
    with st.expander("How to interpret this result", expanded=False):
        st.markdown(f"- **What this result shows:** {what_shows}")
        st.markdown(f"- **What it represents:** {represents}")
        st.markdown(f"- **Why this matters:** {why_matters}")
        st.markdown(f"- **Technical interpretation:** {technical_note}")


def faculty_qa(qa_items: List[Tuple[str, str]], title: str = "Faculty Q&A") -> None:
    with st.expander(title, expanded=False):
        for idx, (q, a) in enumerate(qa_items, 1):
            st.markdown(f"**Q{idx}. {q}**")
            st.markdown(a)
            if idx < len(qa_items):
                st.divider()


def interactive_table(
    df: pd.DataFrame,
    key_prefix: str,
    download_name: str,
    search_cols: Optional[List[str]] = None,
    height: int = 360,
) -> pd.DataFrame:
    """Searchable, sortable table with CSV download."""
    if df.empty:
        st.warning("No data available for this table.")
        return df

    c1, c2, c3 = st.columns([2, 1.3, 0.9])
    search_term = c1.text_input("Search table", key=f"{key_prefix}_search", placeholder="Filter rows...")
    sort_col = c2.selectbox("Sort by", options=list(df.columns), key=f"{key_prefix}_sort")
    ascending = c3.checkbox("Ascending", value=False, key=f"{key_prefix}_asc")

    filtered = df.copy()
    if search_term.strip():
        cols_to_search = search_cols or list(filtered.columns)
        mask = pd.Series(False, index=filtered.index)
        for col in cols_to_search:
            if col in filtered.columns:
                mask = mask | filtered[col].astype(str).str.contains(search_term.strip(), case=False, na=False)
        filtered = filtered[mask]

    filtered = filtered.sort_values(by=sort_col, ascending=ascending, kind="mergesort")
    st.dataframe(filtered, use_container_width=True, hide_index=True, height=height)

    dl_col, count_col = st.columns([1.2, 3])
    dl_col.download_button(
        label="Download CSV",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name=download_name,
        mime="text/csv",
        key=f"{key_prefix}_dl",
    )
    count_col.caption(f"Showing {len(filtered):,} of {len(df):,} rows · {len(df.columns)} columns")
    return filtered


def code_viewer(title: str, file_path: Path, language: str = "sql", expanded: bool = False) -> None:
    with st.expander(title, expanded=expanded):
        if file_path.exists():
            st.code(file_path.read_text(encoding="utf-8", errors="replace"), language=language)
        else:
            st.warning(f"Source file not found: {file_path}")
