"""Streamlit UI view renderers for sidebar, context bar, and analysis tabs."""

from __future__ import annotations

import html
from typing import Optional

import pandas as pd
import streamlit as st

from dashboard.analysis import (
    build_category_counts,
    build_missing_summary,
    build_numeric_summary,
    build_schema_summary,
    classify_columns,
)
from dashboard.charts import (
    build_category_bar_chart,
    build_correlation_heatmap,
    build_histogram,
    build_missing_values_chart,
    build_scatter_plot,
)
from dashboard.cleaning import clean_dataframe
from dashboard.data_loader import (
    build_dataset_id,
    create_sample_data,
    get_excel_sheet_names,
    is_excel_file,
    load_uploaded_dataframe,
)
from dashboard.models import (
    SUPPORTED_FILE_EXTENSIONS,
    CategoricalImputationStrategy,
    CleaningConfig,
    NumericImputationStrategy,
)
from dashboard.state import (
    activate_dataset,
    clear_dataset,
    get_active_dataframe,
    get_active_view,
    get_cleaned_dataframe,
    get_cleaning_report,
    get_original_dataframe,
    reset_uploader_widget,
    set_active_view,
    store_cleaning_result,
)


@st.cache_data(show_spinner=False)
def _cached_excel_sheets(file_name: str, file_bytes: bytes) -> list[str]:
    return get_excel_sheet_names(file_name=file_name, file_bytes=file_bytes)


@st.cache_data(show_spinner=False)
def _cached_load_dataframe(
    file_name: str,
    file_bytes: bytes,
    sheet_name: Optional[str] = None,
) -> pd.DataFrame:
    return load_uploaded_dataframe(
        file_name=file_name,
        file_bytes=file_bytes,
        sheet_name=sheet_name,
    )


@st.cache_data(show_spinner=False)
def _cached_sample_dataframe() -> pd.DataFrame:
    return create_sample_data()


def _dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


def render_sidebar() -> None:
    """Render sidebar data upload, Excel sheet selection, and sample dataset actions."""
    with st.sidebar:
        st.markdown("### Data Source")
        st.caption("Upload a CSV or Excel workbook, or load the built-in sample dataset.")

        uploader_key = f"dataset_uploader_{st.session_state.get('uploader_nonce', 0)}"
        uploaded_file = st.file_uploader(
            "Upload dataset",
            type=list(SUPPORTED_FILE_EXTENSIONS),
            help="Supported formats: CSV (.csv) and Excel (.xlsx).",
            key=uploader_key,
        )

        if uploaded_file is not None:
            file_name = uploaded_file.name
            file_bytes = uploaded_file.getvalue()
            selected_sheet: Optional[str] = None

            try:
                if is_excel_file(file_name):
                    sheet_names = _cached_excel_sheets(file_name, file_bytes)
                    if not sheet_names:
                        st.error("This Excel workbook contains no readable worksheets.")
                        return
                    if len(sheet_names) > 1:
                        selected_sheet = st.selectbox(
                            "Worksheet",
                            options=sheet_names,
                            key=f"sheet_select_{file_name}_{len(file_bytes)}",
                        )
                    else:
                        selected_sheet = sheet_names[0]

                dataset_id = build_dataset_id(
                    source_kind="upload",
                    file_name=file_name,
                    file_bytes=file_bytes,
                    sheet_name=selected_sheet,
                )
                if st.session_state.get("dataset_id") != dataset_id:
                    with st.spinner("Loading dataset..."):
                        df = _cached_load_dataframe(
                            file_name=file_name,
                            file_bytes=file_bytes,
                            sheet_name=selected_sheet,
                        )
                    source_label = (
                        f"{file_name} · {selected_sheet}" if selected_sheet else file_name
                    )
                    activate_dataset(
                        dataset_id=dataset_id,
                        source_label=source_label,
                        df=df,
                        is_sample=False,
                    )
            except ValueError as exc:
                st.error(str(exc))
            except Exception as exc:
                st.error(f"Unexpected error reading '{file_name}': {exc}")
        elif not st.session_state.get("is_sample") and st.session_state.get("dataset_id") is not None:
            # User cleared the file uploader widget
            clear_dataset(reset_uploader=False)

        st.divider()

        if st.button("Load Sample Data", type="primary", use_container_width=True):
            sample_df = _cached_sample_dataframe().copy()
            reset_uploader_widget()
            activate_dataset(
                dataset_id=build_dataset_id(source_kind="sample"),
                source_label="Sample Customer Dataset",
                df=sample_df,
                is_sample=True,
            )
            st.rerun()

        if get_original_dataframe() is not None:
            if st.button("Clear Active Dataset", type="secondary", use_container_width=True):
                clear_dataset(reset_uploader=True)
                st.rerun()


def render_header() -> None:
    """Render the clean dashboard header."""
    st.markdown('<h1 class="dashboard-title">Data Analysis Dashboard</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="dashboard-subtitle">'
        "Inspect tabular datasets, audit missing values, run type-safe cleaning, and explore interactive charts."
        "</p>",
        unsafe_allow_html=True,
    )


def render_context_bar() -> None:
    """Render the active dataset metadata bar and Original/Cleaned view switcher."""
    active_df = get_active_dataframe()
    if active_df is None:
        return

    source_label = html.escape(str(st.session_state.get("source_label", "Active Dataset")))
    active_view = get_active_view()
    view_label = "Cleaned Data" if active_view == "cleaned" else "Original Data"
    rows, cols = active_df.shape

    st.markdown(
        f"""
        <div class="context-strip">
            <div class="context-meta">
                <strong>{source_label}</strong>
                <span class="context-sep">·</span>
                <span class="mono-num">{rows:,} rows × {cols:,} columns</span>
                <span class="context-sep">·</span>
                <span>Viewing {view_label}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if get_cleaned_dataframe() is not None:
        col_orig, col_clean, _ = st.columns([1.2, 1.2, 4.6])
        with col_orig:
            if st.button(
                "Original Data",
                type="primary" if active_view == "original" else "secondary",
                use_container_width=True,
                key="context_view_original",
            ):
                set_active_view("original")
                st.rerun()
        with col_clean:
            if st.button(
                "Cleaned Data",
                type="primary" if active_view == "cleaned" else "secondary",
                use_container_width=True,
                key="context_view_cleaned",
            ):
                set_active_view("cleaned")
                st.rerun()


def render_welcome_screen() -> None:
    """Render the zero-state onboarding workspace when no dataset is loaded."""
    st.markdown(
        """
        <div class="surface-panel">
            <h3>No dataset loaded</h3>
            <p>
                Upload a CSV or Excel file from the sidebar, or click <strong>Load Sample Data</strong>
                to inspect a 102-row customer dataset with missing values and duplicate records.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(
            """
            <div class="surface-panel">
                <h4>01. Data Preview</h4>
                <p>Inspect sample rows, schema types, unique counts, and export the active dataset as CSV.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            """
            <div class="surface-panel">
                <h4>02. Summary Analysis</h4>
                <p>Audit missing values, review numeric quartiles, and inspect categorical frequency tables.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            """
            <div class="surface-panel">
                <h4>03. Data Cleaning</h4>
                <p>Deduplicate rows, drop sparse columns, impute values safely by dtype, and compare views.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col4:
        st.markdown(
            """
            <div class="surface-panel">
                <h4>04. Visualizations</h4>
                <p>Generate histograms, top-category bars, grouped scatter plots, and annotated correlation heatmaps.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_preview_tab(df: pd.DataFrame) -> None:
    """Render Data Preview tab with KPIs, configurable table, schema summary, and CSV export."""
    st.subheader("Data Preview")

    total_rows, total_cols = df.shape
    missing_total = int(df.isna().sum().sum())
    duplicates_total = int(df.duplicated().sum())

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Rows", f"{total_rows:,}")
    k2.metric("Columns", f"{total_cols:,}")
    k3.metric("Missing Cells", f"{missing_total:,}")
    k4.metric("Duplicate Rows", f"{duplicates_total:,}")

    if df.empty:
        st.markdown(
            '<div class="empty-state">The active dataset contains 0 rows. Upload a populated file or adjust cleaning thresholds.</div>',
            unsafe_allow_html=True,
        )
    else:
        max_preview = min(len(df), 200)
        default_rows = min(len(df), 25)
        preview_rows = st.slider(
            "Rows to preview",
            min_value=1,
            max_value=max(1, max_preview),
            value=max(1, default_rows),
            key=f"preview_rows_{st.session_state.get('dataset_id')}",
        )
        st.dataframe(df.head(preview_rows), use_container_width=True)

    st.subheader("Column Schema")
    schema_df = build_schema_summary(df)
    st.dataframe(schema_df, use_container_width=True, hide_index=True)

    active_view = get_active_view()
    timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")
    st.download_button(
        label=f"Download {active_view.title()} CSV",
        data=_dataframe_to_csv_bytes(df),
        file_name=f"dataset_{active_view}_{timestamp}.csv",
        mime="text/csv",
    )


def render_summary_tab(df: pd.DataFrame) -> None:
    """Render Summary Analysis tab: missingness, numeric summary stats, and categorical breakdown."""
    st.subheader("Missing Values Audit")
    if df.empty:
        st.markdown(
            '<div class="empty-state">Summary analysis requires at least one data row.</div>',
            unsafe_allow_html=True,
        )
        return

    missing_df = build_missing_summary(df)
    if missing_df.empty:
        st.success("No missing values detected in the active dataset.")
    else:
        col_table, col_chart = st.columns([1, 1.35])
        with col_table:
            st.dataframe(missing_df, use_container_width=True, hide_index=True)
        with col_chart:
            fig = build_missing_values_chart(missing_df)
            st.plotly_chart(fig, use_container_width=True)

    groups = classify_columns(df)

    st.subheader("Numeric Summary Statistics")
    if groups.numeric:
        numeric_stats = build_numeric_summary(df, groups.numeric)
        st.dataframe(numeric_stats, use_container_width=True)
    else:
        st.markdown(
            '<div class="empty-state">No numeric columns detected in the active dataset.</div>',
            unsafe_allow_html=True,
        )

    st.subheader("Categorical Breakdown")
    cat_candidates = groups.categorical + groups.boolean
    if cat_candidates:
        col_select, col_top = st.columns([2, 1])
        with col_select:
            selected_cat = st.selectbox(
                "Inspect column",
                options=cat_candidates,
                key=f"summary_cat_{st.session_state.get('dataset_id')}_{get_active_view()}",
            )
        with col_top:
            top_n = st.slider(
                "Top values",
                min_value=5,
                max_value=25,
                value=10,
                key=f"summary_topn_{st.session_state.get('dataset_id')}",
            )
        counts_df = build_category_counts(df, column=selected_cat, top_n=top_n)
        if counts_df.empty:
            st.info(f"Column '{selected_cat}' has only missing values.")
        else:
            st.dataframe(counts_df, use_container_width=True, hide_index=True)
    else:
        st.markdown(
            '<div class="empty-state">No categorical or boolean columns detected in the active dataset.</div>',
            unsafe_allow_html=True,
        )


def render_cleaning_tab() -> None:
    """Render Data Cleaning tab operating cleanly on original_df with persistent results."""
    original_df = get_original_dataframe()
    if original_df is None:
        return

    st.subheader("Data Cleaning Pipeline")
    st.caption(
        "Cleaning always runs non-destructively against the original uploaded dataset so you can "
        "adjust parameters and compare Original vs. Cleaned views at any time."
    )

    dataset_key = str(st.session_state.get("dataset_id", "default"))

    col1, col2 = st.columns(2)
    with col1:
        missing_threshold = st.slider(
            "Drop columns with missing values above (%)",
            min_value=10,
            max_value=90,
            value=50,
            help="Columns whose missing percentage strictly exceeds this threshold are dropped.",
            key=f"clean_threshold_{dataset_key}",
        )
        numeric_strategy_label = st.selectbox(
            "Numeric imputation strategy",
            options=["Median (recommended)", "Mean", "Zero (0)"],
            key=f"clean_num_strategy_{dataset_key}",
        )

    with col2:
        remove_duplicates = st.checkbox(
            "Remove exact duplicate rows",
            value=True,
            key=f"clean_dedupe_{dataset_key}",
        )
        categorical_strategy_label = st.selectbox(
            "Categorical imputation strategy",
            options=["Fill with 'Unknown'", "Most frequent value (mode)"],
            key=f"clean_cat_strategy_{dataset_key}",
        )

    numeric_strategy_map: dict[str, NumericImputationStrategy] = {
        "Median (recommended)": "median",
        "Mean": "mean",
        "Zero (0)": "zero",
    }
    categorical_strategy_map: dict[str, CategoricalImputationStrategy] = {
        "Fill with 'Unknown'": "unknown",
        "Most frequent value (mode)": "mode",
    }

    if st.button("Run Data Cleaning", type="primary", key=f"run_cleaning_{dataset_key}"):
        config = CleaningConfig(
            missing_col_threshold_pct=missing_threshold,
            remove_duplicates=remove_duplicates,
            numeric_strategy=numeric_strategy_map[numeric_strategy_label],
            categorical_strategy=categorical_strategy_map[categorical_strategy_label],
        )
        try:
            with st.spinner("Running cleaning pipeline..."):
                result = clean_dataframe(original_df, config)
            store_cleaning_result(result)
            st.success("Cleaning complete. Review the audit metrics below or switch to Cleaned Data.")
        except Exception as exc:
            st.error(f"Data cleaning failed: {exc}")

    # Render persisted cleaning results outside the button block so controls remain interactive across reruns
    report = get_cleaning_report()
    if report is None:
        return

    st.divider()
    st.subheader("Cleaning Audit Summary")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric(
        "Output Shape",
        f"{report.cleaned_shape[0]:,} × {report.cleaned_shape[1]:,}",
        delta=f"{-report.rows_removed:,} rows" if report.rows_removed else "0 rows",
    )
    m2.metric("Columns Dropped", f"{len(report.columns_dropped):,}")
    m3.metric("Duplicates Removed", f"{report.duplicates_removed:,}")
    m4.metric("Cells Imputed", f"{report.values_filled:,}")

    if report.columns_dropped:
        dropped_list = ", ".join(report.columns_dropped)
        st.caption(f"Dropped columns: {dropped_list}")

    action_col1, action_col2, _ = st.columns([1.4, 1.4, 3.2])
    with action_col1:
        active_view = get_active_view()
        if active_view != "cleaned":
            if st.button("Switch to Cleaned Data View", type="primary", use_container_width=True):
                set_active_view("cleaned")
                st.rerun()
        else:
            if st.button("Switch to Original Data View", type="secondary", use_container_width=True):
                set_active_view("original")
                st.rerun()
    with action_col2:
        timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")
        st.download_button(
            label="Download Cleaned CSV",
            data=_dataframe_to_csv_bytes(report.cleaned_df),
            file_name=f"cleaned_data_{timestamp}.csv",
            mime="text/csv",
            use_container_width=True,
        )

    st.subheader("Cleaned Data Preview")
    st.dataframe(report.cleaned_df.head(15), use_container_width=True)


def render_visualizations_tab(df: pd.DataFrame) -> None:
    """Render Visualizations tab with auto-detected schema inventory and guarded chart builders."""
    st.subheader("Data Visualizations")

    if df.empty:
        st.markdown(
            '<div class="empty-state">Visualizations require at least one row of data.</div>',
            unsafe_allow_html=True,
        )
        return

    groups = classify_columns(df)
    categorical_like = groups.categorical + groups.boolean
    key_scope = f"{st.session_state.get('dataset_id')}_{get_active_view()}"

    inv1, inv2, inv3, inv4 = st.columns(4)
    inv1.metric("Numeric Columns", f"{len(groups.numeric):,}")
    inv2.metric("Categorical Columns", f"{len(groups.categorical):,}")
    inv3.metric("Boolean Columns", f"{len(groups.boolean):,}")
    inv4.metric("Datetime Columns", f"{len(groups.datetime):,}")

    viz_type = st.selectbox(
        "Visualization type",
        options=["Histograms", "Bar Charts", "Scatter Plots", "Correlation Heatmap"],
        key=f"viz_type_{key_scope}",
    )

    if viz_type == "Histograms":
        if not groups.numeric:
            st.markdown(
                '<div class="empty-state">Histograms require at least one numeric column. No numeric columns were detected in this dataset.</div>',
                unsafe_allow_html=True,
            )
            return

        default_cols = groups.numeric[:3]
        selected_cols = st.multiselect(
            "Select numeric columns",
            options=groups.numeric,
            default=default_cols,
            key=f"hist_cols_{key_scope}",
        )
        if not selected_cols:
            st.info("Select one or more numeric columns to render histograms.")
            return

        for col in selected_cols:
            fig = build_histogram(df, column=col)
            st.plotly_chart(fig, use_container_width=True)

    elif viz_type == "Bar Charts":
        if not categorical_like:
            st.markdown(
                '<div class="empty-state">Bar charts require at least one categorical or boolean column.</div>',
                unsafe_allow_html=True,
            )
            return

        c1, c2 = st.columns([2, 1])
        with c1:
            selected_col = st.selectbox(
                "Categorical column",
                options=categorical_like,
                key=f"bar_col_{key_scope}",
            )
        with c2:
            top_n = st.slider(
                "Top categories",
                min_value=3,
                max_value=20,
                value=10,
                key=f"bar_topn_{key_scope}",
            )

        if df[selected_col].dropna().empty:
            st.info(f"Column '{selected_col}' contains only missing values.")
            return

        fig = build_category_bar_chart(df, column=selected_col, top_n=top_n)
        st.plotly_chart(fig, use_container_width=True)

    elif viz_type == "Scatter Plots":
        if len(groups.numeric) < 2:
            st.markdown(
                '<div class="empty-state">Scatter plots require at least two numeric columns.</div>',
                unsafe_allow_html=True,
            )
            return

        c1, c2, c3 = st.columns(3)
        with c1:
            x_col = st.selectbox(
                "X-axis",
                options=groups.numeric,
                key=f"scatter_x_{key_scope}",
            )
        y_options = [col for col in groups.numeric if col != x_col]
        with c2:
            y_col = st.selectbox(
                "Y-axis",
                options=y_options,
                key=f"scatter_y_{key_scope}",
            )
        with c3:
            color_options = ["None"] + categorical_like
            color_choice = st.selectbox(
                "Color grouping (optional)",
                options=color_options,
                key=f"scatter_color_{key_scope}",
            )

        fig = build_scatter_plot(
            df,
            x_col=x_col,
            y_col=y_col,
            color_col=None if color_choice == "None" else color_choice,
        )
        st.plotly_chart(fig, use_container_width=True)

    elif viz_type == "Correlation Heatmap":
        if len(groups.numeric) < 2:
            st.markdown(
                '<div class="empty-state">Correlation heatmaps require at least two numeric columns.</div>',
                unsafe_allow_html=True,
            )
            return

        fig = build_correlation_heatmap(df, numeric_columns=groups.numeric)
        st.plotly_chart(fig, use_container_width=True)
