import pandas as pd

from src.analytics_core import aggregate_metrics


def summarize_binary_involvement(
    df: pd.DataFrame,
    indicator_col: str,
    output_col: str,
    positive_label: str,
    negative_label: str,
    include_unknown: bool = False
) -> pd.DataFrame:
    """
    Summarize binary involvement indicators such as PEDESTRIAN or BICYCLE.

    This helper standardizes indicator values, optionally groups unknown values,
    and returns a consistent summary table with collision counts.

    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe.

    indicator_col : str
        Name of the source indicator column (for example, PEDESTRIAN or BICYCLE).

    output_col : str
        Name of the output categorical label column
        (for example, Pedestrian_Involvement).

    positive_label : str
        Label used for positive involvement values.

    negative_label : str
        Label used for negative involvement values.

    include_unknown : bool, default=False
        Whether missing or unrecognized values should be grouped as "Unknown".

    Returns
    -------
    pd.DataFrame
        Summary dataframe with:
        - output_col
        - Collision_Count

        Sorted in descending order by Collision_Count.
    """
    if indicator_col not in df.columns:
        raise KeyError(f"Required column '{indicator_col}' not found in dataframe.")

    working_df = df.copy()

    normalized = (
        working_df[indicator_col]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    value_mapping = {
        "YES": positive_label,
        "TRUE": positive_label,
        "NO": negative_label,
        "FALSE": negative_label,
        "UNKNOWN": "Unknown"
    }

    standardized = normalized.map(value_mapping)

    if include_unknown:
        standardized = standardized.fillna("Unknown")
    else:
        valid_labels = {positive_label, negative_label}
        working_df = working_df[standardized.isin(valid_labels)].copy()
        standardized = standardized.loc[working_df.index]

    working_df[output_col] = standardized.astype("string")

    result = aggregate_metrics(
        working_df,
        group_cols=[output_col],
        aggregations={"Collision_Count": (output_col, "count")},
        sort_by="Collision_Count",
        ascending=False
    )

    result["Collision_Percentage"] = (result["Collision_Count"] / result["Collision_Count"].sum() * 100).round(2)
    result[output_col] = result[output_col].astype("string")

    return result.reset_index(drop=True)