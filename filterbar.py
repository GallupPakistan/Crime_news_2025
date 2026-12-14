"""Global filter bar rendered right beneath the top banner across all pages."""
from __future__ import annotations

import pandas as pd
import streamlit as st

import config as C
from data import Filters
import design as D

if "flt_version" not in st.session_state:
    st.session_state["flt_version"] = 0


def _reset() -> None:
    st.session_state["flt_version"] = st.session_state.get("flt_version", 0) + 1


def render(full: pd.DataFrame) -> Filters:
    """Render a sleek horizontal filter bar right beneath the topbar."""
    month_numbers = sorted(full["Month"].unique().tolist())
    month_names = [C.MONTH_LABELS[m - 1] for m in month_numbers]
    districts = (
        full[C.COL_DISTRICT].value_counts().index.tolist()
        if C.COL_DISTRICT in full.columns
        else []
    )
    categories = full[C.COL_CATEGORY].value_counts().index.tolist()
    sources = sorted(full[C.COL_SOURCE].unique().tolist())

    ver = st.session_state.get("flt_version", 0)
    key_year = f"flt_year_{ver}"
    key_lang = f"flt_language_{ver}"
    key_months = f"flt_months_{ver}"
    key_districts = f"flt_districts_{ver}"
    key_cats = f"flt_categories_{ver}"
    key_sources = f"flt_sources_{ver}"

    # Clean up keys from previous version if any
    if ver > 0:
        prev_ver = ver - 1
        for prefix in ("flt_year", "flt_language", "flt_months", "flt_districts", "flt_categories", "flt_sources"):
            st.session_state.pop(f"{prefix}_{prev_ver}", None)

    with st.container(border=True):
        st.markdown(
            f'''
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.4rem;">
                <div style="font-size:0.75rem; font-weight:700; letter-spacing:0.12em; text-transform:uppercase; color:{D.MAROON};">
                    Global Filters &amp; Controls
                </div>
            </div>
            ''',
            unsafe_allow_html=True,
        )

        c1, c2, c3, c4, c5, c6, c7 = st.columns([1.0, 1.0, 1.2, 1.3, 1.3, 1.2, 0.6], gap="small")

        with c1:
            year = st.selectbox(
                "Year",
                ["All (2025 - 2026)", "2026", "2025"],
                index=0,
                key=key_year,
                help="Filter data across the entire dashboard by Year",
            )

        with c2:
            language = st.radio(
                "Language",
                ["All", "Urdu", "English"],
                index=0,
                key=key_lang,
                horizontal=True,
                help="Filter news by publication language",
            )
        with c3:
            month_sel = st.select_slider(
                "Months (Range)",
                options=month_names,
                value=(month_names[0], month_names[-1]),
                key=key_months,
            )
            if isinstance(month_sel, str):
                month_sel = (month_sel, month_sel)

        with c4:
            chosen_districts = st.multiselect(
                "District",
                districts,
                default=[],
                key=key_districts,
                placeholder="All districts",
                help="Filter all charts across the dashboard by District",
            )

        with c5:
            chosen_categories = st.multiselect(
                "Crime Category",
                categories,
                default=[],
                key=key_cats,
                placeholder="All categories",
            )

        with c6:
            chosen_sources = st.multiselect(
                "Source / Channel",
                sources,
                default=[],
                key=key_sources,
                placeholder="All sources",
            )

        with c7:
            st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
            st.button("Reset", on_click=_reset, width="stretch", help="Reset all filters to default")

    first, last = month_sel
    return Filters(
        year=year,
        language=language,
        month_range=(
            C.MONTH_LABELS.index(first) + 1,
            C.MONTH_LABELS.index(last) + 1,
        ),
        districts=list(chosen_districts),
        categories=list(chosen_categories),
        sources=list(chosen_sources),
    )

