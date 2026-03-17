import pandas as pd


def analyze_pedestrian_involvement(df: pd.DataFrame) -> pd.DataFrame:

    if "PEDESTRIAN" not in df.columns:
        raise ValueError("PEDESTRIAN column is missing")

    df = df.copy()

    df["PEDESTRIAN"] = (
        df["PEDESTRIAN"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    df["Pedestrian_Involvement"] = df["PEDESTRIAN"].map({
        "YES": "Pedestrian Involved",
        "NO": "No Pedestrian Involved"
    })

    result = (
        df.groupby("Pedestrian_Involvement")
        .size()
        .reset_index(name="Collision_Count")
    )

    return result