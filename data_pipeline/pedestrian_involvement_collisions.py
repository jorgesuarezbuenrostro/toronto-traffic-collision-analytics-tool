import pandas as pd


def analyze_pedestrian_involvement(
    df: pd.DataFrame,
    pedestrian_col: str = "PEDESTRIAN",
    include_unknown: bool = False
) -> pd.DataFrame:

    if pedestrian_col not in df.columns:
        raise KeyError(f"Required column '{pedestrian_col}' not found in dataframe.")

    df = df.copy()

    df[pedestrian_col] = (
        df[pedestrian_col]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    if include_unknown:
        df[pedestrian_col] = df[pedestrian_col].fillna("UNKNOWN")
        df.loc[df[pedestrian_col] == "", pedestrian_col] = "UNKNOWN"
    else:
        df = df[
            df[pedestrian_col].notna() &
            (df[pedestrian_col] != "")
        ].copy()

    df["Pedestrian_Involvement"] = df[pedestrian_col].map({
        "YES": "Pedestrian Involved",
        "NO": "No Pedestrian Involved",
        "UNKNOWN": "Unknown"
    }).astype("string")

    result = (
        df.groupby("Pedestrian_Involvement")
        .size()
        .reset_index(name="Collision_Count")
        .sort_values("Collision_Count", ascending=False)
        .reset_index(drop=True)
    )

    result["Pedestrian_Involvement"] = result["Pedestrian_Involvement"].astype("string")

    return result