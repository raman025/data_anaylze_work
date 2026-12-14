"""Data ingestion, validation, fingerprinting, and sample dataset generation."""

from __future__ import annotations

import hashlib
import io
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

from dashboard.models import SUPPORTED_FILE_EXTENSIONS

CSV_ENCODINGS: tuple[str, ...] = ("utf-8", "utf-8-sig", "latin-1")


def get_file_extension(file_name: str) -> str:
    """Return lowercase file extension without leading dot."""
    return Path(file_name).suffix.lower().lstrip(".")


def is_supported_file(file_name: str) -> bool:
    """Check whether the uploaded file extension is supported."""
    return get_file_extension(file_name) in SUPPORTED_FILE_EXTENSIONS


def is_excel_file(file_name: str) -> bool:
    """Return True if the file name points to an Excel (.xlsx) workbook."""
    return get_file_extension(file_name) == "xlsx"


def build_dataset_id(
    source_kind: str,
    file_name: str = "",
    file_bytes: bytes = b"",
    sheet_name: Optional[str] = None,
) -> str:
    """Build a deterministic fingerprint so dataset switches always reset stale state."""
    if source_kind == "sample":
        return "sample:v1"
    digest = hashlib.sha256(file_bytes).hexdigest()[:16]
    sheet_part = sheet_name if sheet_name is not None else ""
    return f"upload:{file_name}:{len(file_bytes)}:{digest}:{sheet_part}"


def get_excel_sheet_names(file_name: str, file_bytes: bytes) -> list[str]:
    """Inspect an Excel workbook and return its sheet names."""
    ext = get_file_extension(file_name)
    engine = "openpyxl" if ext == "xlsx" else None
    try:
        with pd.ExcelFile(io.BytesIO(file_bytes), engine=engine) as workbook:
            return [str(name) for name in workbook.sheet_names]
    except Exception as exc:
        raise ValueError(
            f"Could not read sheets from '{file_name}'. Ensure it is a valid Excel workbook."
        ) from exc


def load_csv_bytes(file_bytes: bytes) -> pd.DataFrame:
    """Read CSV bytes into a DataFrame with encoding fallback and clear errors."""
    if not file_bytes or not file_bytes.strip():
        raise ValueError("The uploaded CSV file is empty.")

    last_decode_error: Optional[Exception] = None
    for encoding in CSV_ENCODINGS:
        try:
            df = pd.read_csv(io.BytesIO(file_bytes), encoding=encoding)
            if df.columns.empty:
                raise ValueError("The uploaded CSV file contains no columns.")
            return df
        except UnicodeDecodeError as exc:
            last_decode_error = exc
            continue
        except pd.errors.EmptyDataError as exc:
            raise ValueError("The uploaded CSV file contains no parseable data.") from exc
        except pd.errors.ParserError as exc:
            raise ValueError(
                f"Failed to parse CSV structure: {exc}. Verify delimiters and quoting."
            ) from exc

    raise ValueError(
        "Unable to decode the CSV file using UTF-8 or Latin-1 encoding."
    ) from last_decode_error


def load_excel_bytes(
    file_name: str,
    file_bytes: bytes,
    sheet_name: Optional[str] = None,
) -> pd.DataFrame:
    """Read a sheet from an Excel workbook into a DataFrame."""
    if not file_bytes:
        raise ValueError("The uploaded Excel file is empty.")

    ext = get_file_extension(file_name)
    engine = "openpyxl" if ext == "xlsx" else None
    target_sheet: str | int = sheet_name if sheet_name is not None else 0

    try:
        df = pd.read_excel(io.BytesIO(file_bytes), sheet_name=target_sheet, engine=engine)
    except Exception as exc:
        raise ValueError(
            f"Could not read Excel file '{file_name}': {exc}"
        ) from exc

    if df.columns.empty:
        raise ValueError("The selected Excel sheet contains no columns.")
    return df


def load_uploaded_dataframe(
    file_name: str,
    file_bytes: bytes,
    sheet_name: Optional[str] = None,
) -> pd.DataFrame:
    """Route uploaded file bytes to the appropriate CSV or Excel reader."""
    if not is_supported_file(file_name):
        supported_str = ", ".join(f".{ext}" for ext in SUPPORTED_FILE_EXTENSIONS)
        raise ValueError(
            f"Unsupported file format for '{file_name}'. Supported formats: {supported_str}."
        )

    if is_excel_file(file_name):
        return load_excel_bytes(file_name=file_name, file_bytes=file_bytes, sheet_name=sheet_name)
    return load_csv_bytes(file_bytes=file_bytes)


def create_sample_data() -> pd.DataFrame:
    """Create a deterministic sample customer dataset with real missing values and duplicates."""
    rng = np.random.default_rng(42)
    n_samples = 100

    ages = np.clip(np.round(rng.normal(36, 11, n_samples)), 18, 78).astype(int)
    incomes = np.round(rng.lognormal(10.6, 0.4, n_samples), 2).astype(float)
    purchases = np.round(rng.exponential(480, n_samples), 2).astype(float)
    regions = rng.choice(["North", "South", "East", "West"], n_samples).astype(object)
    categories = rng.choice(["Electronics", "Clothing", "Books", "Home"], n_samples).astype(object)
    customer_types = rng.choice(["New", "Returning", "VIP"], n_samples).astype(object)
    satisfaction = np.round(rng.uniform(1.5, 5.0, n_samples), 2).astype(float)
    is_premium = rng.choice([True, False], n_samples)

    # Inject true missing values (np.nan / None on object dtype, never literal "None" strings)
    incomes[rng.choice(n_samples, 10, replace=False)] = np.nan
    regions[rng.choice(n_samples, 6, replace=False)] = None
    satisfaction[rng.choice(n_samples, 4, replace=False)] = np.nan

    df = pd.DataFrame(
        {
            "customer_id": np.arange(1, n_samples + 1),
            "age": ages,
            "income": incomes,
            "purchase_amount": purchases,
            "region": regions,
            "product_category": categories,
            "customer_type": customer_types,
            "satisfaction_score": satisfaction,
            "is_premium": is_premium,
        }
    )

    # Append 2 exact duplicate rows so cleaning metrics demonstrate deduplication
    duplicates = df.iloc[[3, 17]].copy()
    return pd.concat([df, duplicates], ignore_index=True)
