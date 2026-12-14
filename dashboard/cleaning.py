"""Type-safe data cleaning pipeline with accurate audit counters."""

from __future__ import annotations

import pandas as pd

from dashboard.models import CleaningConfig, CleaningResult


def _resolve_numeric_fill(series: pd.Series, strategy: str) -> float | int:
    """Compute a safe numeric imputation value for the requested strategy."""
    if strategy == "zero":
        return 0
    if strategy == "mean":
        val = series.mean()
    else:
        val = series.median()
    if pd.isna(val):
        return 0
    return float(val)


def _resolve_categorical_fill(series: pd.Series, strategy: str) -> str:
    """Compute a safe categorical imputation label for the requested strategy."""
    if strategy == "mode":
        modes = series.dropna().mode()
        if not modes.empty:
            return str(modes.iloc[0])
    return "Unknown"


def clean_dataframe(df: pd.DataFrame, config: CleaningConfig) -> CleaningResult:
    """Clean a DataFrame according to config without mutating the original DataFrame."""
    original_shape = (int(df.shape[0]), int(df.shape[1]))
    cleaned_df = df.copy()
    duplicates_removed = 0
    columns_dropped: list[str] = []
    values_filled = 0

    if cleaned_df.empty:
        return CleaningResult(
            cleaned_df=cleaned_df,
            original_shape=original_shape,
            cleaned_shape=(int(cleaned_df.shape[0]), int(cleaned_df.shape[1])),
            duplicates_removed=0,
            columns_dropped=[],
            values_filled=0,
            config=config,
        )

    # 1. Deduplication
    if config.remove_duplicates:
        before_rows = len(cleaned_df)
        cleaned_df = cleaned_df.drop_duplicates().reset_index(drop=True)
        duplicates_removed = before_rows - len(cleaned_df)

    # 2. Drop columns exceeding the missing-value threshold
    threshold_ratio = config.missing_col_threshold_pct / 100.0
    row_count = len(cleaned_df)
    if row_count > 0:
        for col in list(cleaned_df.columns):
            missing_ratio = float(cleaned_df[col].isna().sum()) / row_count
            if missing_ratio > threshold_ratio:
                columns_dropped.append(str(col))

        if columns_dropped:
            cleaned_df = cleaned_df.drop(columns=columns_dropped)

    # 3. Type-safe missing-value imputation
    for col in cleaned_df.columns:
        series = cleaned_df[col]
        missing_before = int(series.isna().sum())
        if missing_before == 0:
            continue

        if pd.api.types.is_bool_dtype(series):
            modes = series.dropna().mode()
            fill_bool = bool(modes.iloc[0]) if not modes.empty else False
            cleaned_df[col] = series.fillna(fill_bool)
        elif pd.api.types.is_datetime64_any_dtype(series):
            # Preserve missing timestamps rather than corrupting datetime dtypes with 0 or text
            continue
        elif pd.api.types.is_numeric_dtype(series):
            fill_val = _resolve_numeric_fill(series, config.numeric_strategy)
            if pd.api.types.is_integer_dtype(series) and isinstance(fill_val, float) and not fill_val.is_integer():
                cleaned_df[col] = series.astype("float64").fillna(fill_val)
            else:
                cleaned_df[col] = series.fillna(fill_val)
        elif isinstance(series.dtype, pd.CategoricalDtype):
            fill_label = _resolve_categorical_fill(series, config.categorical_strategy)
            if fill_label not in series.cat.categories:
                series = series.cat.add_categories([fill_label])
            cleaned_df[col] = series.fillna(fill_label)
        else:
            fill_label = _resolve_categorical_fill(series, config.categorical_strategy)
            cleaned_df[col] = series.fillna(fill_label)

        missing_after = int(cleaned_df[col].isna().sum())
        values_filled += max(0, missing_before - missing_after)

    return CleaningResult(
        cleaned_df=cleaned_df,
        original_shape=original_shape,
        cleaned_shape=(int(cleaned_df.shape[0]), int(cleaned_df.shape[1])),
        duplicates_removed=duplicates_removed,
        columns_dropped=columns_dropped,
        values_filled=values_filled,
        config=config,
    )
