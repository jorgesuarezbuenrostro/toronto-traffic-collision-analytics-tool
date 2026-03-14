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