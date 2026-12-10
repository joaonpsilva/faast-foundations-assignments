"""Tests for the cleaning module"""

from unittest.mock import patch

import pandas as pd

import pytest

from life_expectancy.cleaning import clean_data, main, parse_args
from life_expectancy.region import Region
from . import FIXTURES_DIR


def test_clean_data(eu_life_expectancy_raw, pt_life_expectancy_expected):
    """Cleaning the raw sample gives the expected PT output"""
    actual = clean_data(eu_life_expectancy_raw).reset_index(drop=True)
    pd.testing.assert_frame_equal(actual, pt_life_expectancy_expected)


def test_clean_data_other_country(eu_life_expectancy_raw, eu_life_expectancy_expected):
    """Only rows of the requested country are kept, flags are stripped"""
    actual = clean_data(eu_life_expectancy_raw, Region.FR).reset_index(drop=True)
    expected = eu_life_expectancy_expected[
        eu_life_expectancy_expected["region"] == "FR"
    ].reset_index(drop=True)
    pd.testing.assert_frame_equal(actual, expected)


def test_clean_data_json(eu_life_expectancy_json_raw):
    """JSON records are normalized and missing values are removed"""
    actual = clean_data(eu_life_expectancy_json_raw).reset_index(drop=True)
    expected = pd.DataFrame(
        [["YR", "F", "Y1", "PT", 2020, 83.3]],
        columns=["unit", "sex", "age", "region", "year", "value"],
    )
    pd.testing.assert_frame_equal(actual, expected)


def test_main(pt_life_expectancy_expected):
    """`main` returns the cleaned data and saves it without touching real files"""
    with patch("pandas.DataFrame.to_csv") as to_csv_mock:
        actual = main(
            input_path=FIXTURES_DIR / "eu_life_expectancy_raw.tsv",
            output_dir=FIXTURES_DIR,
        )
    to_csv_mock.assert_called_once()
    pd.testing.assert_frame_equal(
        actual.reset_index(drop=True), pt_life_expectancy_expected
    )


def test_main_zipped_json(tmp_path):
    """The full JSON pipeline reads zipped data, filters it, and saves output"""
    actual = main(output_dir=tmp_path)

    output_path = tmp_path / "pt_life_expectancy.csv"
    assert output_path.exists()
    assert list(actual.columns) == ["unit", "sex", "age", "region", "year", "value"]
    assert set(actual["region"]) == {Region.PT.value}
    assert (
        actual[(actual["age"] == "Y65") & (actual["year"] == 2021)]["value"].iloc[0]
        == 21.7
    )
    pd.testing.assert_frame_equal(
        pd.read_csv(output_path), actual.reset_index(drop=True)
    )


def test_parse_args_default():
    """The country defaults to PT"""
    assert parse_args([]).country == Region.PT


def test_parse_args_country():
    """The country can be set from the command line"""
    assert parse_args(["--country", "ES"]).country == Region.ES


def test_parse_args_invalid_country():
    """An unknown region code is rejected"""
    with pytest.raises(SystemExit):
        parse_args(["--country", "XX"])
