"""Typed data models and configuration objects for the analytics dashboard."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal, Tuple

import pandas as pd

ActiveView = Literal["original", "cleaned"]
NumericImputationStrategy = Literal["median", "mean", "zero"]
CategoricalImputationStrategy = Literal["unknown", "mode"]

SUPPORTED_FILE_EXTENSIONS: Tuple[str, ...] = ("csv", "xlsx")


@dataclass(frozen=True)
class ColumnGroups:
    """Categorized column lists detected from a DataFrame schema."""

    numeric: list[str] = field(default_factory=list)
    categorical: list[str] = field(default_factory=list)
    boolean: list[str] = field(default_factory=list)
    datetime: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class CleaningConfig:
    """User-configurable parameters for the data cleaning pipeline."""

    missing_col_threshold_pct: int = 50
    remove_duplicates: bool = True
    numeric_strategy: NumericImputationStrategy = "median"
    categorical_strategy: CategoricalImputationStrategy = "unknown"


@dataclass
class CleaningResult:
    """Output artifact and audit counters from a data cleaning run."""

    cleaned_df: pd.DataFrame
    original_shape: Tuple[int, int]
    cleaned_shape: Tuple[int, int]
    duplicates_removed: int
    columns_dropped: list[str]
    values_filled: int
    config: CleaningConfig

    @property
    def rows_removed(self) -> int:
        return self.original_shape[0] - self.cleaned_shape[0]
