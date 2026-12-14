"""Centralized Streamlit session-state controller with dataset fingerprinting."""

from __future__ import annotations

from typing import Optional

import pandas as pd
import streamlit as st

from dashboard.models import ActiveView, CleaningResult

STATE_DEFAULTS: dict[str, object] = {
    "dataset_id": None,
    "source_label": "",
    "is_sample": False,
    "original_df": None,
    "cleaned_df": None,
    "cleaning_report": None,
    "active_view": "original",
    "uploader_nonce": 0,
}


def init_session_state() -> None:
    """Initialize all expected dashboard keys in Streamlit session state."""
    for key, default in STATE_DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = default


def activate_dataset(
    dataset_id: str,
    source_label: str,
    df: pd.DataFrame,
    is_sample: bool,
) -> bool:
    """Activate a dataset if its fingerprint differs from the current one.

    Returns True when a new dataset replaced the previous one and cleared cleaning state.
    """
    if st.session_state.get("dataset_id") == dataset_id:
        return False

    st.session_state["dataset_id"] = dataset_id
    st.session_state["source_label"] = source_label
    st.session_state["is_sample"] = is_sample
    st.session_state["original_df"] = df
    st.session_state["cleaned_df"] = None
    st.session_state["cleaning_report"] = None
    st.session_state["active_view"] = "original"
    return True


def store_cleaning_result(result: CleaningResult) -> None:
    """Persist the latest cleaning result without mutating original_df."""
    st.session_state["cleaned_df"] = result.cleaned_df
    st.session_state["cleaning_report"] = result


def set_active_view(view: ActiveView) -> None:
    """Switch between original and cleaned dataset views safely."""
    if view == "cleaned" and st.session_state.get("cleaned_df") is None:
        st.session_state["active_view"] = "original"
        return
    st.session_state["active_view"] = view


def clear_dataset(reset_uploader: bool = False) -> None:
    """Clear the active dataset and all derived cleaning artifacts."""
    st.session_state["dataset_id"] = None
    st.session_state["source_label"] = ""
    st.session_state["is_sample"] = False
    st.session_state["original_df"] = None
    st.session_state["cleaned_df"] = None
    st.session_state["cleaning_report"] = None
    st.session_state["active_view"] = "original"
    if reset_uploader:
        st.session_state["uploader_nonce"] = int(st.session_state.get("uploader_nonce", 0)) + 1


def reset_uploader_widget() -> None:
    """Bump the uploader nonce so a previously uploaded file widget resets cleanly."""
    st.session_state["uploader_nonce"] = int(st.session_state.get("uploader_nonce", 0)) + 1


def get_original_dataframe() -> Optional[pd.DataFrame]:
    """Return the immutable original DataFrame if a dataset is loaded."""
    df = st.session_state.get("original_df")
    return df if isinstance(df, pd.DataFrame) else None


def get_cleaned_dataframe() -> Optional[pd.DataFrame]:
    """Return the cleaned DataFrame if cleaning has been executed for the active dataset."""
    df = st.session_state.get("cleaned_df")
    return df if isinstance(df, pd.DataFrame) else None


def get_cleaning_report() -> Optional[CleaningResult]:
    """Return the persisted CleaningResult for the active dataset, if any."""
    report = st.session_state.get("cleaning_report")
    return report if isinstance(report, CleaningResult) else None


def get_active_view() -> ActiveView:
    """Return the currently active dataset view ('original' or 'cleaned')."""
    view = st.session_state.get("active_view", "original")
    if view == "cleaned" and get_cleaned_dataframe() is not None:
        return "cleaned"
    return "original"


def get_active_dataframe() -> Optional[pd.DataFrame]:
    """Return whichever DataFrame (original or cleaned) is currently selected."""
    if get_active_view() == "cleaned":
        cleaned = get_cleaned_dataframe()
        if cleaned is not None:
            return cleaned
    return get_original_dataframe()
