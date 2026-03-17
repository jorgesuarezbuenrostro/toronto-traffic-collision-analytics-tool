"""
Test suite for severity_analysis.py module.

This module contains unit tests for severity analysis functions.
Add your severity analysis tests here.
"""

import pytest
import pandas as pd
from data_pipeline.analytics_core import add_severity_category


def test_basic_severity_classification():
    df = pd.DataFrame({
        "FATALITIES": [1, 0, 0, 0],
        "FTR_COLLISIONS": [False, False, False, False],
        "INJURY_COLLISIONS": [False, True, False, False],
        "PD_COLLISIONS": [False, False, True, False],
    })

    result = add_severity_category(df)

    expected = ["FATAL", "INJURY", "PROPERTY", "OTHER"]

    assert result["SEVERITY"].tolist() == expected

def test_severity_priority():
    df = pd.DataFrame({
        "FATALITIES": [1],
        "FTR_COLLISIONS": [True],
        "INJURY_COLLISIONS": [True],
        "PD_COLLISIONS": [True],
    })

    result = add_severity_category(df)

    assert result["SEVERITY"].iloc[0] == "FATAL"


def test_injury_over_property():
    df = pd.DataFrame({
        "FATALITIES": [0],
        "FTR_COLLISIONS": [False],
        "INJURY_COLLISIONS": [True],
        "PD_COLLISIONS": [True],
    })

    result = add_severity_category(df)

    assert result["SEVERITY"].iloc[0] == "INJURY"


def test_missing_values_handled():
    df = pd.DataFrame({
        "FATALITIES": [0],
        "FTR_COLLISIONS": [None],
        "INJURY_COLLISIONS": [None],
        "PD_COLLISIONS": [None],
    })

    result = add_severity_category(df)

    assert result["SEVERITY"].iloc[0] == "OTHER"


def test_empty_dataframe():
    df = pd.DataFrame(columns=[
        "FATALITIES",
        "FTR_COLLISIONS",
        "INJURY_COLLISIONS",
        "PD_COLLISIONS"
    ])

    result = add_severity_category(df)

    assert "SEVERITY" in result.columns
    assert len(result) == 0