"""
Test suite for severity feature engineering in analytics_core.py.

This module contains unit tests for the add_severity_category() function,
which derives a mutually exclusive SEVERITY column based on collision
severity indicators.
"""

import pandas as pd
from src.analytics_core import add_severity_category


def test_add_severity_category_classifies_fatal_injury_and_property():
    df = pd.DataFrame({
        "FATALITIES": [1, 0, 0, 0],
        "FTR_COLLISIONS": [False, False, False, False],
        "INJURY_COLLISIONS": [False, True, False, False],
    })

    result = add_severity_category(df)

    assert result["SEVERITY"].tolist() == [
        "FATAL",
        "INJURY",
        "PROPERTY",
        "PROPERTY",
    ]


def test_add_severity_category_prioritizes_fatal_over_injury():
    df = pd.DataFrame({
        "FATALITIES": [1],
        "FTR_COLLISIONS": [True],
        "INJURY_COLLISIONS": [True],
    })

    result = add_severity_category(df)

    assert result["SEVERITY"].iloc[0] == "FATAL"


def test_add_severity_category_defaults_to_property():
    df = pd.DataFrame({
        "FATALITIES": [0],
        "FTR_COLLISIONS": [False],
        "INJURY_COLLISIONS": [False],
    })

    result = add_severity_category(df)

    assert result["SEVERITY"].iloc[0] == "PROPERTY"


def test_add_severity_category_handles_empty_dataframe():
    df = pd.DataFrame(columns=[
        "FATALITIES",
        "FTR_COLLISIONS",
        "INJURY_COLLISIONS",
    ])

    result = add_severity_category(df)

    assert "SEVERITY" in result.columns
    assert len(result) == 0


def test_fail_to_remain_does_not_determine_severity():
    # An FTR report can occur with any outcome, including zero fatalities.
    df = pd.DataFrame({
        "FATALITIES": [0, 0, 2, None],
        "FTR_COLLISIONS": [True, True, False, True],
        "INJURY_COLLISIONS": [False, True, True, False],
    })
    expected = ["PROPERTY", "INJURY", "FATAL", "PROPERTY"]
    original = df.copy()
    assert add_severity_category(df)["SEVERITY"].tolist() == expected
    pd.testing.assert_frame_equal(df, original)

    flipped = df.assign(FTR_COLLISIONS=~df["FTR_COLLISIONS"])
    assert add_severity_category(flipped)["SEVERITY"].tolist() == expected


def test_severity_uses_recorded_fatalities_even_without_ftr_field():
    df = pd.DataFrame({
        "FATALITIES": ["0", "1", "2"],
        "INJURY_COLLISIONS": [True, True, False],
    })
    result = add_severity_category(df)
    assert result["SEVERITY"].tolist() == ["INJURY", "FATAL", "FATAL"]
