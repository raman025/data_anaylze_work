"""High-contrast dark analytics theme styling and Plotly layout tokens."""

from __future__ import annotations

from typing import Any

import plotly.graph_objects as go
import streamlit as st

PALETTE: dict[str, str] = {
    "bg_canvas": "#0F172A",
    "bg_surface": "#1E293B",
    "bg_elevated": "#243247",
    "border_subtle": "#334155",
    "border_strong": "#475569",
    "text_primary": "#F8FAFC",
    "text_secondary": "#CBD5E1",
    "text_muted": "#94A3B8",
    "accent": "#38BDF8",
    "accent_hover": "#0EA5E9",
    "success": "#22C55E",
    "warning": "#F59E0B",
    "error": "#EF4444",
}

CHART_SERIES_COLORS: list[str] = [
    "#38BDF8",
    "#22C55E",
    "#F59E0B",
    "#A78BFA",
    "#FB7185",
    "#2DD4BF",
    "#60A5FA",
    "#FBBF24",
]

DARK_ANALYTICS_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@600;700&display=swap');

    :root {
        --bg-canvas: #0F172A;
        --bg-surface: #1E293B;
        --bg-elevated: #243247;
        --border-subtle: #334155;
        --border-strong: #475569;
        --text-primary: #F8FAFC;
        --text-secondary: #CBD5E1;
        --text-muted: #94A3B8;
        --accent-primary: #38BDF8;
        --accent-hover: #0EA5E9;
        --status-success: #22C55E;
        --status-warning: #F59E0B;
        --status-error: #EF4444;
    }

    html, body, [data-testid="stAppViewContainer"] {
        background-color: var(--bg-canvas);
        color: var(--text-primary);
        font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    [data-testid="stHeader"] {
        background-color: rgba(15, 23, 42, 0.92);
        border-bottom: 1px solid var(--border-subtle);
    }

    [data-testid="stSidebar"] {
        background-color: var(--bg-surface);
        border-right: 1px solid var(--border-subtle);
    }

    [data-testid="stSidebar"] .block-container {
        padding-top: 1.5rem;
    }

    .main .block-container {
        max-width: 1360px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3, h4 {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        color: var(--text-primary);
        letter-spacing: -0.015em;
        text-wrap: balance;
    }

    .dashboard-title {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        font-size: clamp(1.75rem, 2.5vw, 2.25rem);
        font-weight: 700;
        color: var(--text-primary);
        margin: 0 0 0.25rem 0;
        line-height: 1.2;
    }

    .dashboard-subtitle {
        font-size: 0.95rem;
        color: var(--text-muted);
        margin: 0 0 1.5rem 0;
        line-height: 1.5;
    }

    .context-strip {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 0.75rem;
        padding: 0.875rem 1.25rem;
        margin-bottom: 1.25rem;
        background-color: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-radius: 10px;
    }

    .context-meta {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.5rem;
        font-size: 0.875rem;
        color: var(--text-secondary);
    }

    .context-meta strong {
        color: var(--text-primary);
        font-weight: 600;
    }

    .context-sep {
        color: var(--border-strong);
    }

    .mono-num {
        font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
        font-variant-numeric: tabular-nums;
    }

    .surface-panel {
        background-color: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-radius: 10px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1rem;
    }

    .surface-panel h3, .surface-panel h4 {
        margin: 0 0 0.4rem 0;
        font-size: 1rem;
        font-weight: 600;
        color: var(--text-primary);
    }

    .surface-panel p {
        margin: 0;
        font-size: 0.9rem;
        color: var(--text-secondary);
        line-height: 1.55;
    }

    .empty-state {
        background-color: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-radius: 10px;
        padding: 1.5rem;
        color: var(--text-secondary);
        font-size: 0.925rem;
        line-height: 1.55;
    }

    /* Metric cards with tabular numerals */
    [data-testid="stMetric"] {
        background-color: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-radius: 10px;
        padding: 1rem 1.15rem;
    }

    [data-testid="stMetricLabel"] {
        color: var(--text-muted);
        font-size: 0.82rem;
        font-weight: 500;
    }

    [data-testid="stMetricValue"] {
        font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
        font-variant-numeric: tabular-nums;
        color: var(--text-primary);
        font-size: 1.55rem;
        font-weight: 600;
    }

    [data-testid="stMetricDelta"] {
        font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
        font-variant-numeric: tabular-nums;
    }

    /* Tabs */
    [data-testid="stTabs"] [role="tablist"] {
        gap: 0.25rem;
        border-bottom: 1px solid var(--border-subtle);
        padding-bottom: 0.25rem;
    }

    [data-testid="stTabs"] button[role="tab"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 0.9rem;
        font-weight: 600;
        color: var(--text-muted);
        border-radius: 6px;
        padding: 0.5rem 0.9rem;
        transition: color 150ms ease, background-color 150ms ease;
    }

    [data-testid="stTabs"] button[role="tab"]:hover {
        color: var(--text-primary);
        background-color: rgba(56, 189, 248, 0.08);
    }

    [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
        color: var(--accent-primary);
        background-color: rgba(56, 189, 248, 0.12);
    }

    /* Buttons */
    .stButton > button, .stDownloadButton > button {
        border-radius: 8px;
        font-family: 'DM Sans', sans-serif;
        font-weight: 600;
        font-size: 0.875rem;
        padding: 0.5rem 1.1rem;
        transition: background-color 150ms ease, border-color 150ms ease, transform 150ms ease;
    }

    .stButton > button[kind="primary"] {
        background-color: var(--accent-primary);
        color: #0F172A;
        border: 1px solid var(--accent-primary);
    }

    .stButton > button[kind="primary"]:hover {
        background-color: var(--accent-hover);
        border-color: var(--accent-hover);
        color: #0F172A;
    }

    .stButton > button[kind="secondary"], .stDownloadButton > button {
        background-color: var(--bg-surface);
        color: var(--text-primary);
        border: 1px solid var(--border-subtle);
    }

    .stButton > button[kind="secondary"]:hover, .stDownloadButton > button:hover {
        background-color: var(--bg-elevated);
        border-color: var(--border-strong);
        color: var(--text-primary);
    }

    /* File uploader */
    [data-testid="stFileUploaderDropzone"] {
        background-color: var(--bg-canvas);
        border: 1px dashed var(--border-strong);
        border-radius: 10px;
    }

    [data-testid="stFileUploaderDropzone"]:hover {
        border-color: var(--accent-primary);
    }

    /* DataFrames & charts */
    [data-testid="stDataFrame"] {
        border: 1px solid var(--border-subtle);
        border-radius: 10px;
        overflow: hidden;
    }

    .js-plotly-plot {
        border: 1px solid var(--border-subtle);
        border-radius: 10px;
        overflow: hidden;
        background-color: var(--bg-surface);
    }

    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
            transition: none !important;
            animation: none !important;
        }
    }
</style>
"""


def inject_dark_theme() -> None:
    """Inject scoped high-contrast dark analytics CSS into the Streamlit page."""
    st.markdown(DARK_ANALYTICS_CSS, unsafe_allow_html=True)


def apply_dark_plotly_theme(
    fig: go.Figure,
    title: str,
    height: int = 440,
    **extra_layout: Any,
) -> go.Figure:
    """Apply consistent dark-slate styling and tabular hover formatting to a Plotly figure."""
    layout_kwargs: dict[str, Any] = {
        "title": {
            "text": title,
            "font": {
                "family": "Plus Jakarta Sans, sans-serif",
                "size": 16,
                "color": PALETTE["text_primary"],
            },
            "x": 0.02,
            "xanchor": "left",
        },
        "height": height,
        "margin": {"l": 48, "r": 24, "t": 56, "b": 48},
        "paper_bgcolor": PALETTE["bg_surface"],
        "plot_bgcolor": PALETTE["bg_surface"],
        "font": {
            "family": "DM Sans, sans-serif",
            "size": 12,
            "color": PALETTE["text_secondary"],
        },
        "hoverlabel": {
            "bgcolor": PALETTE["bg_canvas"],
            "bordercolor": PALETTE["border_strong"],
            "font": {
                "family": "JetBrains Mono, monospace",
                "size": 12,
                "color": PALETTE["text_primary"],
            },
        },
        "xaxis": {
            "gridcolor": PALETTE["border_subtle"],
            "zerolinecolor": PALETTE["border_strong"],
            "linecolor": PALETTE["border_subtle"],
            "tickfont": {"family": "JetBrains Mono, monospace", "color": PALETTE["text_muted"]},
            "title_font": {"color": PALETTE["text_secondary"]},
        },
        "yaxis": {
            "gridcolor": PALETTE["border_subtle"],
            "zerolinecolor": PALETTE["border_strong"],
            "linecolor": PALETTE["border_subtle"],
            "tickfont": {"family": "JetBrains Mono, monospace", "color": PALETTE["text_muted"]},
            "title_font": {"color": PALETTE["text_secondary"]},
        },
        "legend": {
            "bgcolor": "rgba(15, 23, 42, 0.65)",
            "bordercolor": PALETTE["border_subtle"],
            "borderwidth": 1,
            "font": {"color": PALETTE["text_secondary"]},
        },
    }
    layout_kwargs.update(extra_layout)
    fig.update_layout(**layout_kwargs)
    return fig
