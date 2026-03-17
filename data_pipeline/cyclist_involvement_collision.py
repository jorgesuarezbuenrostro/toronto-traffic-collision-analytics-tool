import pandas as pd
from data_pipeline.analytics_core import aggregate_metrics


def analyze_cyclist_involvement(
    df: pd.DataFrame,
    bicycle_col: str = "BICYCLE",
    include_unknown: bool = False
) -> pd.DataFrame:
    """
    Analyze cyclist involvement in traffic collisions.

    This function summarizes traffic collisions based on whether
    a cyclist was involved, using the BICYCLE indicator column.

    Parameters
    ----------
    df : pd.DataFrame
        Cleaned collision dataset ready for analysis.

    bicycle_col : str, default="BICYCLE"
        Column containing cyclist involvement values.

    include_unknown : bool, default=False
        Whether missing or blank values should be grouped as "Unknown".

    Returns
    -------
    pd.DataFrame
        Summary DataFrame with:
        - Cyclist_Involvement
        - Collision_Count

        The output is sorted in descending order by collision count.
    """
    if bicycle_col not in df.columns:
        raise KeyError(f"Required column '{bicycle_col}' not found in dataframe.")

    working_df = df.copy()

    working_df[bicycle_col] = (
        working_df[bicycle_col]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    if include_unknown:
        working_df[bicycle_col] = working_df[bicycle_col].fillna("UNKNOWN")
        working_df.loc[
            working_df[bicycle_col] == "",
            bicycle_col
        ] = "UNKNOWN"
    else:
        working_df = working_df[
            working_df[bicycle_col].notna()
            & (working_df[bicycle_col] != "")
        ].copy()

    mapping = {
        "YES": "Cyclist Involved",
        "NO": "No Cyclist Involved",
        "UNKNOWN": "Unknown"
    }

    working_df["Cyclist_Involvement"] = (
        working_df[bicycle_col]
        .replace(mapping)
        .astype("string")
    )

    result = aggregate_metrics(
        working_df,
        group_cols=["Cyclist_Involvement"],
        aggregations={
            "Collision_Count": ("Cyclist_Involvement", "count")
        },
        sort_by="Collision_Count",
        ascending=False
    )

    result["Cyclist_Involvement"] = result["Cyclist_Involvement"].astype("string")

    return result.reset_index(drop=True)