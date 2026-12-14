"""Data loading and filtering."""
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd
import streamlit as st

import config as C


@st.cache_data(show_spinner="Loading data ...")
def load_data() -> pd.DataFrame:
    """Load the prepared parquet file (cached)."""
    if not C.PARQUET_PATH.exists():
        st.error(
            "The prepared data file is missing. Run `python prepare_data.py` "
            "once to create it, then restart the dashboard."
        )
        st.stop()
    df = pd.read_parquet(C.PARQUET_PATH)
    df[C.COL_DATE] = pd.to_datetime(df[C.COL_DATE])
    df["Date"] = pd.to_datetime(df["Date"])
    if "Year" not in df.columns:
        df["Year"] = df[C.COL_DATE].dt.year.astype("int16")
    return df


@dataclass
class Filters:
    """Global filter selection."""

    year: str = "All (2025 - 2026)"              # All (2025 - 2026) / 2026 / 2025
    language: str = "All"                       # All / Urdu / English
    month_range: tuple[int, int] = (1, 12)      # inclusive month numbers
    districts: list[str] = field(default_factory=list)    # empty = all
    categories: list[str] = field(default_factory=list)   # empty = all
    sources: list[str] = field(default_factory=list)      # empty = all


def apply_filters(df: pd.DataFrame, f: Filters) -> pd.DataFrame:
    """Return the rows that match the selected filters."""
    mask = df["Month"].between(f.month_range[0], f.month_range[1])
    if str(f.year).strip() in ("2025", "2026") or str(f.year).strip().isdigit():
        mask &= df["Year"] == int(f.year)
    if f.language in C.LANGUAGES:
        mask &= df[C.COL_LANGUAGE] == f.language
    if f.districts and C.COL_DISTRICT in df.columns:
        mask &= df[C.COL_DISTRICT].isin(f.districts)
    if f.categories:
        mask &= df[C.COL_CATEGORY].isin(f.categories)
    if f.sources:
        mask &= df[C.COL_SOURCE].isin(f.sources)
    return df[mask]
