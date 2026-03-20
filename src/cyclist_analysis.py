import pandas as pd

from src.utils.analysis_helpers import summarize_binary_involvement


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
        Whether missing or unrecognized values should be grouped as "Unknown".

    Returns
    -------
    pd.DataFrame
        Summary DataFrame with:
        - Cyclist_Involvement
        - Collision_Count

        The output is sorted in descending order by collision count.
    """
    return summarize_binary_involvement(
        df=df,
        indicator_col=bicycle_col,
        output_col="Cyclist_Involvement",
        positive_label="Cyclist Involved",
        negative_label="No Cyclist Involved",
        include_unknown=include_unknown
    )