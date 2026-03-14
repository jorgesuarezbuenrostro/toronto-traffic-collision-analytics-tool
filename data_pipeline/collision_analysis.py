import pandas as pd
from data_pipeline.analytics_core import aggregate_metrics, get_top_n

def analyze_top_neighbourhoods_by_collision_count(
    df: pd.DataFrame,
    neighbourhood_col: str = "NEIGHBOURHOOD_158",
    collision_id_col: str = "OBJECTID",
    top_n: int = 10,
    exclude_placeholders: bool = True
) -> pd.DataFrame:
    """
    Identify the top neighbourhoods by collision count.

    This function groups traffic collision records by neighbourhood,
    counts the number of collisions in each neighbourhood, sorts the
    results in descending order, and returns the top N neighbourhoods.

    By default, placeholder or missing neighbourhood values such as
    empty strings, null values, or "NSA" are excluded from the ranking.
    If placeholder exclusion is disabled, these values can be labeled
    consistently as "Unknown".

    Parameters
    ----------
    df : pd.DataFrame
        Cleaned collision dataset ready for analysis.

    neighbourhood_col : str, default="NEIGHBOURHOOD_158"
        Column containing neighbourhood labels.

    collision_id_col : str, default="OBJECTID"
        Column used to count collisions. If the column is not available,
        row counts are used instead.

    top_n : int, default=10
        Number of top neighbourhoods to return.

    exclude_placeholders : bool, default=True
        Whether placeholder neighbourhood values should be excluded
        from the results.

    Returns
    -------
    pd.DataFrame
        DataFrame containing:
        - Neighbourhood
        - Collision_Count

        The output is sorted from highest to lowest collision count and
        is ready for reporting, tables, or visualization.
    """
    if neighbourhood_col not in df.columns:
        raise KeyError(
            f"Required column '{neighbourhood_col}' not found in dataframe."
        )

    if top_n <= 0:
        raise ValueError("top_n must be greater than 0.")

    working_df = df.copy()

    working_df[neighbourhood_col] = (
        working_df[neighbourhood_col]
        .astype("string")
        .str.strip()
    )

    if exclude_placeholders:
        working_df = working_df[
            working_df[neighbourhood_col].notna()
            & (working_df[neighbourhood_col] != "")
            & (working_df[neighbourhood_col].str.upper() != "NSA")
        ].copy()
    else:
        working_df[neighbourhood_col] = working_df[neighbourhood_col].fillna("Unknown")
        working_df.loc[
            (working_df[neighbourhood_col] == "")
            | (working_df[neighbourhood_col].str.upper() == "NSA"),
            neighbourhood_col
        ] = "Unknown"

    if collision_id_col in working_df.columns:
        result = aggregate_metrics(
            working_df,
            group_cols=[neighbourhood_col],
            aggregations={
                "Collision_Count": (collision_id_col, "count")
            },
            sort_by="Collision_Count",
            ascending=False
        )
    else:
        result = (
            working_df.groupby(neighbourhood_col)
            .size()
            .reset_index(name="Collision_Count")
            .sort_values("Collision_Count", ascending=False)
        )

    result = result.rename(columns={neighbourhood_col: "Neighbourhood"})
    result = get_top_n(result, column="Collision_Count", n=top_n)
    result = result.reset_index(drop=True)

    return result


def analyze_collisions_by_hour(
    df: pd.DataFrame,
    hour_col: str = "OCC_HOUR_STD",
    collision_id_col: str = "OBJECTID"
) -> pd.DataFrame:
    """
    Analyze traffic collisions aggregated by hour of day.

    Expected Output Structure
    -------------------------
    DataFrame with the following schema:

        Hour                int
        Collision_Count     int

    Example Output
    --------------
    Hour  Collision_Count
    0     120
    1      95
    2      80
    ...
    17    340

    The output is sorted by Collision_Count in descending order and is
    ready for visualization (bar charts, dashboards, etc.).

    Parameters
    ----------
    df : pd.DataFrame
        Cleaned collision dataset.

    hour_col : str
        Column containing standardized hour values.

    collision_id_col : str
        Column used to count collisions.

    Returns
    -------
    pd.DataFrame
        Aggregated hourly collision counts.
    """

    if hour_col not in df.columns:
        raise KeyError(f"Required column '{hour_col}' not found.")

    working_df = df.copy()
    working_df = working_df[working_df[hour_col].notna()]

    result = aggregate_metrics(
        working_df,
        group_cols=[hour_col],
        aggregations={
            "Collision_Count": (collision_id_col, "count")
        }
    )

    result = result.rename(columns={hour_col: "Hour"})

    # Ensure integer hour
    result["Hour"] = result["Hour"].astype(int)

    # Ensure all hours exist (0–23)
    full_hours = pd.DataFrame({"Hour": list(range(24))})

    result = (
        full_hours
        .merge(result, on="Hour", how="left")
        .fillna({"Collision_Count": 0})
    )

    result["Collision_Count"] = result["Collision_Count"].astype(int)

    # Sort for visualization
    result = result.sort_values("Hour").reset_index(drop=True)

    return result