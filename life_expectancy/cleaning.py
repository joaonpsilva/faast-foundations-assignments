"""Cleaning script for the EU life expectancy data"""

import argparse
from pathlib import Path

import pandas as pd

from life_expectancy.data_io import DATA_DIR, RAW_DATA_FILE, load_data, save_data
from life_expectancy.region import Region

DEFAULT_COUNTRY = Region.PT
ID_COLUMNS = ["unit", "sex", "age", "region"]
COMBINED_COLUMNS_SEPARATOR = ","
# A number optionally followed by flags (e.g. "79.4 p")
NUMERIC_PATTERN = r"(\d+\.?\d*)"
OUTPUT_COLUMNS = ["unit", "sex", "age", "region", "year", "value"]
JSON_COLUMNS = {"unit", "sex", "age", "country", "year", "life_expectancy"}


def _split_combined_column(raw: pd.DataFrame) -> pd.DataFrame:
    """Split the first column, which holds comma-separated ids, into `ID_COLUMNS`"""
    combined_column = raw.columns[0]
    split = raw.copy()
    split[ID_COLUMNS] = split[combined_column].str.split(
        COMBINED_COLUMNS_SEPARATOR, expand=True
    )
    return split.drop(columns=combined_column)


def _to_long_format(wide: pd.DataFrame) -> pd.DataFrame:
    """Turn the year columns into `year` and `value` rows"""
    return wide.melt(id_vars=ID_COLUMNS, var_name="year", value_name="value")


def _clean_types_and_values(long: pd.DataFrame) -> pd.DataFrame:
    """Convert years and values to numbers and drop rows without a value"""
    cleaned = long.copy()
    cleaned["year"] = cleaned["year"].str.strip().astype(int)
    # Values may carry flags (e.g. "79.4 p"); keep only the numeric part
    cleaned["value"] = (
        cleaned["value"]
        .astype(str)
        .str.extract(NUMERIC_PATTERN, expand=False)
        .astype(float)
    )
    return cleaned.dropna(subset=["value"])


def _clean_json_data(raw: pd.DataFrame) -> pd.DataFrame:
    """Normalize the JSON records to the common output columns"""
    cleaned = raw.rename(columns={"country": "region", "life_expectancy": "value"})[
        OUTPUT_COLUMNS
    ].copy()
    cleaned["year"] = cleaned["year"].astype(int)
    cleaned["value"] = pd.to_numeric(cleaned["value"], errors="coerce")
    return cleaned.dropna(subset=["value"])


def clean_data(raw: pd.DataFrame, country: Region = DEFAULT_COUNTRY) -> pd.DataFrame:
    """Normalize supported EU data formats and keep rows of `country`"""
    if JSON_COLUMNS.issubset(raw.columns):
        cleaned = _clean_json_data(raw)
    else:
        long = _to_long_format(_split_combined_column(raw))
        cleaned = _clean_types_and_values(long)
    return cleaned[cleaned["region"] == country.value]


def parse_args(argv: list | None = None) -> argparse.Namespace:
    """Parse the command-line options"""
    parser = argparse.ArgumentParser(description="Clean the EU life expectancy data")
    parser.add_argument(
        "-c",
        "--country",
        type=Region,
        default=DEFAULT_COUNTRY,
        help=f"region code to keep (default: {DEFAULT_COUNTRY.value})",
    )
    return parser.parse_args(argv)


def main(
    country: Region = DEFAULT_COUNTRY,
    input_path: Path = RAW_DATA_FILE,
    output_dir: Path = DATA_DIR,
) -> pd.DataFrame:
    """Load the raw data, clean it for `country`, save it as CSV and return it"""
    cleaned = clean_data(load_data(input_path), country)
    save_data(cleaned, output_dir / f"{country.value.lower()}_life_expectancy.csv")
    return cleaned


if __name__ == "__main__":  # pragma: no cover
    main(parse_args().country)
