"""Schema classification and statistical profiling helpers."""

from __future__ import annotations

import pandas as pd

from dashboard.models import ColumnGroups


def classify_columns(df: pd.DataFrame) -> ColumnGroups:
    """Classify DataFrame columns into boolean, datetime, numeric, and categorical groups."""
    numeric: list[str] = []
    categorical: list[str] = []
    boolean: list[str] = []
    datetime_cols: list[str] = []

    for col in df.columns:
        series = df[col]
        if pd.api.types.is_bool_dtype(series):
            boolean.append(str(col))
        elif pd.api.types.is_datetime64_any_dtype(series):
            datetime_cols.append(str(col))
        elif pd.api.types.is_numeric_dtype(series):
            numeric.append(str(col))
        elif (
            isinstance(series.dtype, pd.CategoricalDtype)
            or pd.api.types.is_object_dtype(series)
            or pd.api.types.is_string_dtype(series)
        ):
            categorical.append(str(col))
        else:
            categorical.append(str(col))

    return ColumnGroups(
        numeric=numeric,
        categorical=categorical,
        boolean=boolean,
        datetime=datetime_cols,
    )


def build_schema_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Build a structured schema overview table for all columns."""
    groups = classify_columns(df)
    role_map: dict[str, str] = {}
    for col in groups.numeric:
        role_map[col] = "Numeric"
    for col in groups.categorical:
        role_map[col] = "Categorical"
    for col in groups.boolean:
        role_map[col] = "Boolean"
    for col in groups.datetime:
        role_map[col] = "Datetime"

    total_rows = len(df)
    rows: list[dict[str, object]] = []
    for col in df.columns:
        col_name = str(col)
        missing_count = int(df[col].isna().sum())
        rows.append(
            {
                "Column": col_name,
                "Role": role_map.get(col_name, "Other"),
                "Data Type": str(df[col].dtype),
                "Non-Null": total_rows - missing_count,
                "Missing": missing_count,
                "Unique": int(df[col].nunique(dropna=True)),
            }
        )

    return pd.DataFrame(rows)


def build_missing_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Return a sorted table of columns that contain missing values, safe for empty DataFrames."""
    total_rows = len(df)
    if total_rows == 0 or df.columns.empty:
        return pd.DataFrame(columns=["Column", "Missing Count", "Missing (%)"])

    missing_counts = df.isna().sum()
    rows = [
        {
            "Column": str(col),
            "Missing Count": int(count),
            "Missing (%)": round((int(count) / total_rows) * 100, 2),
        }
        for col, count in missing_counts.items()
        if int(count) > 0
    ]

    if not rows:
        return pd.DataFrame(columns=["Column", "Missing Count", "Missing (%)"])

    return pd.DataFrame(rows).sort_values(
        by="Missing Count", ascending=False
    ).reset_index(drop=True)


def build_numeric_summary(df: pd.DataFrame, numeric_columns: list[str]) -> pd.DataFrame:
    """Compute descriptive statistics for numeric columns."""
    if df.empty or not numeric_columns:
        return pd.DataFrame()

    stats = df[numeric_columns].describe().T
    return stats.round(3)


def build_category_counts(df: pd.DataFrame, column: str, top_n: int = 10) -> pd.DataFrame:
    """Return top-N category counts and percentage shares for a column."""
    if df.empty or column not in df.columns:
        return pd.DataFrame(columns=["Value", "Count", "Share (%)"])

    non_null = df[column].dropna()
    total_non_null = len(non_null)
    if total_non_null == 0:
        return pd.DataFrame(columns=["Value", "Count", "Share (%)"])

    counts = non_null.astype(str).value_counts().head(top_n)
    return pd.DataFrame(
        {
            "Value": counts.index.tolist(),
            "Count": [int(v) for v in counts.values],
            "Share (%)": [round((int(v) / total_non_null) * 100, 2) for v in counts.values],
        }
    )
