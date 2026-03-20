import pandas as pd


def analyze_pedestrian_involvement(
    df: pd.DataFrame,
    pedestrian_col: str = "PEDESTRIAN",
    include_unknown: bool = False
) -> pd.DataFrame:
    if pedestrian_col not in df.columns:
        raise KeyError(f"Required column '{pedestrian_col}' not found in dataframe.")

    working_df = df.copy()

    working_df[pedestrian_col] = (
        working_df[pedestrian_col]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    if include_unknown:
        working_df[pedestrian_col] = working_df[pedestrian_col].fillna("UNKNOWN")
        working_df.loc[
            working_df[pedestrian_col] == "",
            pedestrian_col
        ] = "UNKNOWN"
    else:
        working_df = working_df[
            working_df[pedestrian_col].notna() &
            (working_df[pedestrian_col] != "")
        ].copy()

    mapping = {
        "YES": "Pedestrian Involved",
        "TRUE": "Pedestrian Involved",
        "NO": "No Pedestrian Involved",
        "FALSE": "No Pedestrian Involved",
        "UNKNOWN": "Unknown"
    }

    working_df["Pedestrian_Involvement"] = (
        working_df[pedestrian_col]
        .map(mapping)
        .astype("string")
    )

    result = (
        working_df.groupby("Pedestrian_Involvement")
        .size()
        .reset_index(name="Collision_Count")
    )

    tie_priority = {
        "Unknown": 0,
        "Pedestrian Involved": 1,
        "No Pedestrian Involved": 2
    }

    result["Sort_Priority"] = result["Pedestrian_Involvement"].map(tie_priority)

    result = (
        result.sort_values(
            by=["Collision_Count", "Sort_Priority"],
            ascending=[False, True]
        )
        .drop(columns="Sort_Priority")
        .reset_index(drop=True)
    )

    result["Pedestrian_Involvement"] = result["Pedestrian_Involvement"].astype("string")

    return result