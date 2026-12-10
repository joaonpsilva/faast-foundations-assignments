"""Functions to read and write the EU life expectancy data"""

from pathlib import Path
from typing import Callable

import pandas as pd

DATA_DIR = Path(__file__).parent / "data"
RAW_DATA_FILE = DATA_DIR / "eurostat_life_expect.zip"
RAW_DATA_SEPARATOR = "\t"


def _read_tsv(file_path: Path) -> pd.DataFrame:
    """Load data from a TSV file"""
    return pd.read_csv(file_path, sep=RAW_DATA_SEPARATOR)


def _read_json(file_path: Path) -> pd.DataFrame:
    """Load data from a JSON file"""
    return pd.read_json(file_path)


def _read_zipped_json(file_path: Path) -> pd.DataFrame:
    """Load JSON data from a zip archive"""
    return pd.read_json(file_path, compression="zip")


_DATA_READERS: dict[str, Callable[[Path], pd.DataFrame]] = {
    ".tsv": _read_tsv,
    ".json": _read_json,
    ".zip": _read_zipped_json,
}


def load_data(file_path: Path = RAW_DATA_FILE) -> pd.DataFrame:
    """Load raw EU data using the reader for its file format"""
    reader = _DATA_READERS.get(file_path.suffix.lower())
    if reader is None:
        raise ValueError(f"Unsupported data format: {file_path.suffix}")
    return reader(file_path)


def save_data(data: pd.DataFrame, file_path: Path) -> None:
    """Save the data as CSV, without the index"""
    data.to_csv(file_path, index=False)
