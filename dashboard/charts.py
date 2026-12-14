"""Reusable Plotly figure builders styled for the dark analytics theme."""

from __future__ import annotations

from typing import Optional

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from dashboard.analysis import build_category_counts
from dashboard.theme import CHART_SERIES_COLORS, PALETTE, apply_dark_plotly_theme


def build_missing_values_chart(missing_df: pd.DataFrame) -> go.Figure:
    """Build a bar chart displaying missing-value counts per column."""
    fig = px.bar(
        missing_df,
        x="Column",
        y="Missing Count",
        text="Missing Count",
        color_discrete_sequence=[PALETTE["accent"]],
    )
    fig.update_traces(
        textposition="outside",
        textfont={"family": "JetBrains Mono, monospace", "color": PALETTE["text_primary"]},
        marker_line_color=PALETTE["bg_canvas"],
        marker_line_width=1,
    )
    return apply_dark_plotly_theme(
        fig,
        title="Missing Values by Column",
        height=380,
        xaxis_title="Column",
        yaxis_title="Missing Cells",
    )


def build_histogram(df: pd.DataFrame, column: str, nbins: int = 30) -> go.Figure:
    """Build a distribution histogram for a single numeric column."""
    fig = px.histogram(
        df,
        x=column,
        nbins=nbins,
        color_discrete_sequence=[PALETTE["accent"]],
    )
    fig.update_traces(
        marker_line_color=PALETTE["bg_canvas"],
        marker_line_width=1,
        opacity=0.92,
    )
    return apply_dark_plotly_theme(
        fig,
        title=f"Distribution of {column}",
        height=380,
        xaxis_title=column,
        yaxis_title="Count",
        bargap=0.06,
    )


def build_category_bar_chart(df: pd.DataFrame, column: str, top_n: int = 10) -> go.Figure:
    """Build a horizontal bar chart for the top-N values of a categorical column."""
    counts_df = build_category_counts(df, column=column, top_n=top_n)
    fig = px.bar(
        counts_df,
        x="Count",
        y="Value",
        orientation="h",
        text="Count",
        color_discrete_sequence=[PALETTE["accent"]],
    )
    fig.update_traces(
        textposition="outside",
        textfont={"family": "JetBrains Mono, monospace", "color": PALETTE["text_primary"]},
    )
    return apply_dark_plotly_theme(
        fig,
        title=f"Top {min(top_n, len(counts_df))} Values in {column}",
        height=max(340, 42 * max(len(counts_df), 4) + 100),
        xaxis_title="Count",
        yaxis_title=column,
        yaxis={
            "categoryorder": "total ascending",
            "gridcolor": PALETTE["border_subtle"],
            "tickfont": {"family": "DM Sans, sans-serif", "color": PALETTE["text_secondary"]},
        },
    )


def build_scatter_plot(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    color_col: Optional[str] = None,
) -> go.Figure:
    """Build a scatter plot comparing two numeric columns with optional color grouping."""
    fig = px.scatter(
        df,
        x=x_col,
        y=y_col,
        color=color_col if color_col else None,
        color_discrete_sequence=CHART_SERIES_COLORS,
        opacity=0.85,
    )
    fig.update_traces(marker={"size": 8, "line": {"width": 0.5, "color": PALETTE["bg_canvas"]}})
    title = f"{x_col} vs {y_col}" + (f" (grouped by {color_col})" if color_col else "")
    return apply_dark_plotly_theme(
        fig,
        title=title,
        height=460,
        xaxis_title=x_col,
        yaxis_title=y_col,
    )


def build_correlation_heatmap(df: pd.DataFrame, numeric_columns: list[str]) -> go.Figure:
    """Build an annotated correlation matrix heatmap for numeric columns."""
    corr_matrix = df[numeric_columns].corr(numeric_only=True).round(2)
    fig = go.Figure(
        data=go.Heatmap(
            z=corr_matrix.values,
            x=corr_matrix.columns.tolist(),
            y=corr_matrix.index.tolist(),
            colorscale="RdBu",
            zmin=-1,
            zmax=1,
            zmid=0,
            text=corr_matrix.values,
            texttemplate="%{text:.2f}",
            textfont={"family": "JetBrains Mono, monospace", "size": 11},
            hovertemplate="%{x} × %{y}<br>r = %{z:.3f}<extra></extra>",
            colorbar={
                "title": {"text": "r", "font": {"color": PALETTE["text_secondary"]}},
                "tickfont": {"family": "JetBrains Mono, monospace", "color": PALETTE["text_muted"]},
            },
        )
    )
    return apply_dark_plotly_theme(
        fig,
        title="Correlation Heatmap of Numeric Columns",
        height=max(460, 48 * len(corr_matrix.columns) + 140),
        xaxis={
            "side": "bottom",
            "tickangle": -35,
            "tickfont": {"family": "DM Sans, sans-serif", "color": PALETTE["text_secondary"]},
        },
        yaxis={
            "autorange": "reversed",
            "tickfont": {"family": "DM Sans, sans-serif", "color": PALETTE["text_secondary"]},
        },
    )
