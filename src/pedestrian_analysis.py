import pandas as pd

from src.utils.analysis_helpers import summarize_binary_involvement


def analyze_pedestrian_involvement(
    df: pd.DataFrame,
    pedestrian_col: str = "PEDESTRIAN",
    include_unknown: bool = False
) -> pd.DataFrame:
    """
    Analyze pedestrian involvement in traffic collisions.

    This function summarizes traffic collisions based on whether
    a pedestrian was involved, using the PEDESTRIAN indicator column.

    Parameters
    ----------
    df : pd.DataFrame
        Cleaned collision dataset ready for analysis.

    pedestrian_col : str, default="PEDESTRIAN"
        Column containing pedestrian involvement values.

    include_unknown : bool, default=False
        Whether missing or unrecognized values should be grouped as "Unknown".

    Returns
    -------
    pd.DataFrame
        Summary DataFrame with:
        - Pedestrian_Involvement
        - Collision_Count

        The output is sorted in descending order by collision count.
    """
    return summarize_binary_involvement(
        df=df,
        indicator_col=pedestrian_col,
        output_col="Pedestrian_Involvement",
        positive_label="Pedestrian Involved",
        negative_label="No Pedestrian Involved",
        include_unknown=include_unknown
    )