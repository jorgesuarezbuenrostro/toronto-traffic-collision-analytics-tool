"""
Test suite for collision_analysis.py module.

This module contains unit tests for collision analysis functions.
Add your collision analysis tests here.
"""

import pytest
import pandas as pd
from data_pipeline.collision_analysis import analyze_top_neighbourhoods_by_collision_count, analyze_collisions_by_hour
from src.collision_analysis import count_collisions_by_hour


class TestCollisionAnalysisFunctions:
    """Test cases for collision analysis functions."""

    @pytest.fixture
    def sample_data(self):
        """Fixture: Sample collision data for testing."""
        return pd.DataFrame(
            {
                "OBJECTID": [1, 2, 3, 4],
                "OCC_HOUR": [8, 9, 8, 10],
                "NEIGHBOURHOOD_NAME": ["Downtown", "Midtown", "Downtown", "Suburbs"],
            }
        )

    def test_count_collisions_by_hour(self, sample_data):
        """count_collisions_by_hour should return correct counts grouped by hour."""
        result = count_collisions_by_hour(sample_data)

        assert result.loc[8] == 2
        assert result.loc[9] == 1
        assert result.loc[10] == 1

    def test_count_collisions_by_hour_missing_column(self, sample_data):
        """count_collisions_by_hour should raise if the hour column is missing."""
        with pytest.raises(ValueError):
            count_collisions_by_hour(sample_data, hour_column="NON_EXISTENT")


def test_returns_top_neighbourhoods_sorted_descending():
    df = pd.DataFrame({
        "OBJECTID": [1, 2, 3, 4, 5, 6],
        "NEIGHBOURHOOD_158": [
            "Dorset Park (126)",
            "Newtonbrook East (50)",
            "Dorset Park (126)",
            "NSA",
            "Dorset Park (126)",
            "Newtonbrook East (50)"
        ]
    })

    result = analyze_top_neighbourhoods_by_collision_count(df=df, top_n=2)

    expected = pd.DataFrame({
    "Neighbourhood": pd.Series(
        ["Dorset Park (126)", "Newtonbrook East (50)"],
        dtype="string"
    ),
    "Collision_Count": [3, 2]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_excludes_nsa_and_missing_values_by_default():
    df = pd.DataFrame({
        "OBJECTID": [1, 2, 3, 4, 5],
        "NEIGHBOURHOOD_158": [
            "Dorset Park (126)",
            None,
            "NSA",
            "",
            "Newtonbrook East (50)"
        ]
    })

    result = analyze_top_neighbourhoods_by_collision_count(df=df, top_n=10)

    expected = pd.DataFrame({
    "Neighbourhood": pd.Series(
        ["Dorset Park (126)", "Newtonbrook East (50)"],
        dtype="string"
    ),
    "Collision_Count": [1, 1]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_can_label_unknown_when_exclusion_disabled():
    df = pd.DataFrame({
        "OBJECTID": [1, 2, 3, 4],
        "NEIGHBOURHOOD_158": [
            "Dorset Park (126)",
            None,
            "NSA",
            "Newtonbrook East (50)"
        ]
    })

    result = analyze_top_neighbourhoods_by_collision_count(
        df=df,
        top_n=10,
        exclude_placeholders=False
    )

    expected = pd.DataFrame({
        "Neighbourhood": pd.Series([
            "Unknown",
            "Dorset Park (126)",
            "Newtonbrook East (50)"
        ], dtype="string"),

        "Collision_Count": [2, 1, 1]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_returns_only_top_n_rows():
    df = pd.DataFrame({
        "OBJECTID": [1, 2, 3, 4, 5, 6, 7],
        "NEIGHBOURHOOD_158": ["A", "A", "A", "B", "B", "C", "D"]
    })

    result = analyze_top_neighbourhoods_by_collision_count(df=df, top_n=2)

    expected = pd.DataFrame({
        "Neighbourhood": pd.Series(["A", "B"], dtype="string"),
        "Collision_Count": [3, 2]
    })

    pd.testing.assert_frame_equal(result, expected)


def test_raises_error_when_neighbourhood_column_missing():
    df = pd.DataFrame({
        "OBJECTID": [1, 2, 3],
        "AREA": ["A", "B", "C"]
    })

    with pytest.raises(KeyError):
        analyze_top_neighbourhoods_by_collision_count(df=df)

def test_raises_error_when_top_n_is_invalid():
    df = pd.DataFrame({
        "OBJECTID": [1, 2],
        "NEIGHBOURHOOD_158": ["A", "B"]
    })

    with pytest.raises(ValueError):
        analyze_top_neighbourhoods_by_collision_count(df=df, top_n=0)

def test_uses_row_count_when_objectid_missing():
    df = pd.DataFrame({
        "NEIGHBOURHOOD_158": ["A", "A", "B", "C", "A"]
    })

    result = analyze_top_neighbourhoods_by_collision_count(df=df, top_n=3)

    expected = pd.DataFrame({
        "Neighbourhood": pd.Series(["A", "B", "C"], dtype="string"),
        "Collision_Count": [3, 1, 1]
    })

    pd.testing.assert_frame_equal(result, expected)


def test_analyze_collisions_by_hour_basic():

    df = pd.DataFrame({
        "OBJECTID": [1,2,3,4,5],
        "OCC_HOUR_STD": [8,8,9,10,10]
    })

    result = analyze_collisions_by_hour(df)

    assert "Hour" in result.columns
    assert "Collision_Count" in result.columns
    assert result["Collision_Count"].sum() == 5


def test_analyze_collisions_by_hour_missing_column():

    df = pd.DataFrame({
        "OBJECTID": [1,2,3]
    })

    with pytest.raises(KeyError):
        analyze_collisions_by_hour(df)