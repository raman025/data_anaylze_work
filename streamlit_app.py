"""Entry point for the Streamlit Data Analysis Dashboard."""

from __future__ import annotations

import streamlit as st

from dashboard.state import get_active_dataframe, init_session_state
from dashboard.theme import inject_dark_theme
from dashboard.views import (
    render_cleaning_tab,
    render_context_bar,
    render_header,
    render_preview_tab,
    render_sidebar,
    render_summary_tab,
    render_visualizations_tab,
    render_welcome_screen,
)


def main() -> None:
    """Configure page settings, theme, session state, and render dashboard views."""
    st.set_page_config(
        page_title="Data Analysis Dashboard",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    inject_dark_theme()
    init_session_state()

    render_sidebar()
    render_header()

    active_df = get_active_dataframe()
    if active_df is None:
        render_welcome_screen()
        return

    render_context_bar()

    tab_preview, tab_summary, tab_cleaning, tab_viz = st.tabs(
        ["Data Preview", "Summary Analysis", "Data Cleaning", "Visualizations"]
    )

    with tab_preview:
        render_preview_tab(active_df)

    with tab_summary:
        render_summary_tab(active_df)

    with tab_cleaning:
        render_cleaning_tab()

    with tab_viz:
        render_visualizations_tab(active_df)


if __name__ == "__main__":
    main()
