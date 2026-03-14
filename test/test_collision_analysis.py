import pandas as pd
from data_pipeline.collision_analysis import analyze_top_neighbourhoods_by_collision_count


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

import pytest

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