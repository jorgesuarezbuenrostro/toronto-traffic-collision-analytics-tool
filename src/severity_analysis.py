import pandas as pd
import matplotlib.pyplot as plt
from src.analytics_core import aggregate_metrics


# --------------------------------------------------
# Shared constants
# --------------------------------------------------
SEVERITY_ORDER = ["PROPERTY", "INJURY", "FATAL"]


# --------------------------------------------------
# Helper — validate required columns
# --------------------------------------------------
def _validate_severity(df: pd.DataFrame) -> None:
    """
    Validate that the cleaned severity column exists.

    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe.

    Raises
    ------
    ValueError
        If SEVERITY is not present.
    """
    if "SEVERITY" not in df.columns:
        raise ValueError("SEVERITY column not found. Run clean_data() first.")


def _validate_columns(df: pd.DataFrame, required_cols: list[str]) -> None:
    """
    Validate that required columns exist in the dataframe.

    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe.
    required_cols : list[str]
        Required column names.

    Raises
    ------
    ValueError
        If any required column is missing.
    """
    missing = [col for col in required_cols if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")


# --------------------------------------------------
# 1. Severity Distribution
# --------------------------------------------------
def severity_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute overall severity distribution.

    Parameters
    ----------
    df : pd.DataFrame
        Cleaned collision dataframe.

    Returns
    -------
    pd.DataFrame
        DataFrame with counts and percentages per severity level.
        Columns:
        - severity
        - count
        - percentage
    """
    _validate_severity(df)

    result = df["SEVERITY"].value_counts().reset_index()
    result.columns = ["severity", "count"]

    result["percentage"] = result["count"] / result["count"].sum()

    result["severity"] = pd.Categorical(
        result["severity"],
        categories=SEVERITY_ORDER,
        ordered=True
    )
    result = result.sort_values("severity").reset_index(drop=True)

    return result


def plot_severity_distribution(result: pd.DataFrame) -> None:
    """
    Plot overall severity distribution as a percentage bar chart.

    Parameters
    ----------
    result : pd.DataFrame
        Output of severity_distribution().
    """
    plt.figure()
    plt.bar(result["severity"], result["percentage"])
    plt.title("Severity Distribution (%)")
    plt.xlabel("Severity")
    plt.ylabel("Percentage of Collisions")
    plt.show()


# --------------------------------------------------
# 2. Severity by Hour
# --------------------------------------------------
def severity_by_hour(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute severity counts by hour of day.

    Parameters
    ----------
    df : pd.DataFrame
        Cleaned collision dataframe.

    Returns
    -------
    pd.DataFrame
        DataFrame with counts by OCC_HOUR and SEVERITY.
        Columns:
        - OCC_HOUR
        - SEVERITY
        - count
    """
    _validate_severity(df)
    _validate_columns(df, ["OCC_HOUR", "OBJECTID"])

    result = aggregate_metrics(
        df,
        group_cols=["OCC_HOUR", "SEVERITY"],
        aggregations={"count": ("OBJECTID", "count")}
    )

    return result


def plot_severity_by_hour(result: pd.DataFrame) -> None:
    """
    Plot normalized stacked bar chart of severity distribution by hour.

    Parameters
    ----------
    result : pd.DataFrame
        Output of severity_by_hour().
    """
    pivot_df = result.pivot(
        index="OCC_HOUR",
        columns="SEVERITY",
        values="count"
    ).fillna(0)

    pivot_df = pivot_df.div(pivot_df.sum(axis=1), axis=0)
    pivot_df = pivot_df.reindex(columns=SEVERITY_ORDER)

    pivot_df.plot(kind="bar", stacked=True)
    plt.title("Severity Distribution by Hour (%)")
    plt.xlabel("Hour of Day")
    plt.ylabel("Proportion of Collisions")
    plt.show()


# --------------------------------------------------
# 3. Severity by Pedestrian Involvement
# --------------------------------------------------
def severity_by_pedestrian(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compare severity distribution for pedestrian vs non-pedestrian collisions.

    Parameters
    ----------
    df : pd.DataFrame
        Cleaned collision dataframe.

    Returns
    -------
    pd.DataFrame
        DataFrame with counts by pedestrian involvement and severity.
        Columns:
        - PEDESTRIAN
        - SEVERITY
        - count
    """
    _validate_severity(df)
    _validate_columns(df, ["PEDESTRIAN", "OBJECTID"])

    result = aggregate_metrics(
        df,
        group_cols=["PEDESTRIAN", "SEVERITY"],
        aggregations={"count": ("OBJECTID", "count")}
    )

    return result


def plot_severity_by_pedestrian(result: pd.DataFrame) -> None:
    """
    Plot normalized grouped bar chart of severity by pedestrian involvement.

    Parameters
    ----------
    result : pd.DataFrame
        Output of severity_by_pedestrian().
    """
    pivot_df = result.pivot(
        index="SEVERITY",
        columns="PEDESTRIAN",
        values="count"
    ).fillna(0)

    pivot_df = pivot_df.div(pivot_df.sum(axis=0), axis=1)
    pivot_df = pivot_df.reindex(SEVERITY_ORDER)

    pivot_df.plot(kind="bar")
    plt.title("Severity vs Pedestrian Involvement (%)")
    plt.xlabel("Severity")
    plt.ylabel("Proportion of Collisions")
    plt.show()


# --------------------------------------------------
# 4. Fatal Hotspots by Neighbourhood
# --------------------------------------------------
def fatal_hotspots_by_neighbourhood(
    df: pd.DataFrame,
    use_rate: bool = True
) -> pd.DataFrame:
    """
    Identify neighbourhoods with the highest fatal collisions.

    Parameters
    ----------
    df : pd.DataFrame
        Cleaned collision dataframe.
    use_rate : bool, default=True
        If True, rank by fatal rate instead of raw fatal count.

    Returns
    -------
    pd.DataFrame
        If use_rate=True:
            - NEIGHBOURHOOD_158
            - fatal_count
            - total_count
            - fatal_rate
        If use_rate=False:
            - NEIGHBOURHOOD_158
            - fatal_count
    """
    _validate_severity(df)
    _validate_columns(df, ["NEIGHBOURHOOD_158", "OBJECTID"])

    df_fatal = df[df["SEVERITY"] == "FATAL"]

    fatal_counts = aggregate_metrics(
        df_fatal,
        group_cols=["NEIGHBOURHOOD_158"],
        aggregations={"fatal_count": ("OBJECTID", "count")}
    )

    if use_rate:
        total_counts = aggregate_metrics(
            df,
            group_cols=["NEIGHBOURHOOD_158"],
            aggregations={"total_count": ("OBJECTID", "count")}
        )

        result = fatal_counts.merge(
            total_counts,
            on="NEIGHBOURHOOD_158",
            how="inner"
        )
        result["fatal_rate"] = result["fatal_count"] / result["total_count"]
        result = result.sort_values("fatal_rate", ascending=False).reset_index(drop=True)

    else:
        result = fatal_counts.sort_values("fatal_count", ascending=False).reset_index(drop=True)

    return result


def plot_fatal_hotspots_by_neighbourhood(
    result: pd.DataFrame,
    use_rate: bool = True,
    top_n: int = 10
) -> None:
    """
    Plot top neighbourhood fatal hotspots.

    Parameters
    ----------
    result : pd.DataFrame
        Output of fatal_hotspots_by_neighbourhood().
    use_rate : bool, default=True
        Whether to plot fatal_rate or fatal_count.
    top_n : int, default=10
        Number of top neighbourhoods to display.
    """
    metric = "fatal_rate" if use_rate else "fatal_count"
    label = "Fatal Collision Rate" if use_rate else "Fatal Collisions"

    top_df = result.head(top_n)

    plt.figure()
    plt.barh(top_df["NEIGHBOURHOOD_158"], top_df[metric])
    plt.title(f"Top {top_n} Neighbourhoods by {label}")
    plt.xlabel(label)
    plt.ylabel("Neighbourhood")
    plt.gca().invert_yaxis()
    plt.show()