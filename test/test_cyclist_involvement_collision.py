import pandas as pd
import pytest
from data_pipeline.cyclist_involvement_collision import analyze_cyclist_involvement


def test_returns_cyclist_involvement_summary_counts():
    df = pd.DataFrame({
        "BICYCLE": ["YES", "NO", "YES", "NO", "NO"]
    })

    result = analyze_cyclist_involvement(df)

    expected = pd.DataFrame({
        "Cyclist_Involvement": pd.Series(
            ["No Cyclist Involved", "Cyclist Involved"],
            dtype="string"
        ),
        "Collision_Count": [3, 2]
    })

    pd.testing.assert_frame_equal(result, expected)


def test_standardizes_yes_no_values_before_counting():
    df = pd.DataFrame({
        "BICYCLE": [" yes ", "NO", "Yes", " no ", "YES"]
    })

    result = analyze_cyclist_involvement(df)

    expected = pd.DataFrame({
        "Cyclist_Involvement": pd.Series(
            ["Cyclist Involved", "No Cyclist Involved"],
            dtype="string"
        ),
        "Collision_Count": [3, 2]
    }).sort_values("Collision_Count", ascending=False).reset_index(drop=True)

    pd.testing.assert_frame_equal(result, expected)


def test_excludes_missing_values_by_default():
    df = pd.DataFrame({
        "BICYCLE": ["YES", None, "NO", "", "YES"]
    })

    result = analyze_cyclist_involvement(df)

    expected = pd.DataFrame({
        "Cyclist_Involvement": pd.Series(
            ["Cyclist Involved", "No Cyclist Involved"],
            dtype="string"
        ),
        "Collision_Count": [2, 1]
    })

    pd.testing.assert_frame_equal(result, expected)


def test_can_label_unknown_when_missing_inclusion_enabled():
    df = pd.DataFrame({
        "BICYCLE": ["YES", None, "NO", ""]
    })

    result = analyze_cyclist_involvement(df, include_unknown=True)

    expected = pd.DataFrame({
        "Cyclist_Involvement": pd.Series(
            ["Unknown", "Cyclist Involved", "No Cyclist Involved"],
            dtype="string"
        ),
        "Collision_Count": [2, 1, 1]
    })

    pd.testing.assert_frame_equal(result, expected)


def test_raises_error_when_bicycle_column_is_missing():
    df = pd.DataFrame({
        "PEDESTRIAN": ["YES", "NO"]
    })

    with pytest.raises(KeyError):
        analyze_cyclist_involvement(df)


def test_returns_expected_columns():
    df = pd.DataFrame({
        "BICYCLE": ["YES", "NO", "YES"]
    })

    result = analyze_cyclist_involvement(df)

    assert list(result.columns) == ["Cyclist_Involvement", "Collision_Count"]


def test_result_is_sorted_descending_by_collision_count():
    df = pd.DataFrame({
        "BICYCLE": ["YES", "NO", "NO", "NO"]
    })

    result = analyze_cyclist_involvement(df)

    assert result["Collision_Count"].is_monotonic_decreasing