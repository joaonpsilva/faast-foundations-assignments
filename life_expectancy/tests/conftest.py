"""Pytest configuration file"""

import pandas as pd
import pytest

from . import FIXTURES_DIR


@pytest.fixture(scope="session")
def eu_life_expectancy_raw() -> pd.DataFrame:
    """Fixture to load a sample of the raw EU data"""
    return pd.read_csv(FIXTURES_DIR / "eu_life_expectancy_raw.tsv", sep="\t")


@pytest.fixture(scope="session")
def eu_life_expectancy_json_raw() -> pd.DataFrame:
    """Fixture to load a sample of the raw JSON data"""
    return pd.read_json(FIXTURES_DIR / "eu_life_expectancy_raw.json")


@pytest.fixture(scope="session")
def pt_life_expectancy_expected() -> pd.DataFrame:
    """Fixture to load the expected output of the cleaning script"""
    return pd.read_csv(FIXTURES_DIR / "pt_life_expectancy_expected.csv")


@pytest.fixture(scope="session")
def eu_life_expectancy_expected() -> pd.DataFrame:
    """Fixture to load the expected output for all regions of the sample"""
    return pd.read_csv(FIXTURES_DIR / "eu_life_expectancy_expected.csv")
