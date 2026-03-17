import pandas as pd
import matplotlib.pyplot as plt
from data_pipeline.analytics_core import aggregate_metrics


# --------------------------------------------------
# Helper — validate severity column
# --------------------------------------------------
def _validate_severity(df: pd.DataFrame):
    if "SEVERITY" not in df.columns:
        raise ValueError("SEVERITY column not found. Run clean_data() first.")


# --------------------------------------------------
# 1. Severity Distribution (Bar Chart - %)
# --------------------------------------------------
def severity_distribution(df: pd.DataFrame, plot: bool = True) -> pd.DataFrame:
    """
    Compute overall severity distribution.

    Returns:
        DataFrame with counts and percentages per severity level.
    """

    _validate_severity(df)

    result = (
        df["SEVERITY"]
        .value_counts()
        .reset_index()
    )

    result.columns = ["severity", "count"]

    # Percentage
    result["percentage"] = result["count"] / result["count"].sum()

    # Sort for consistency
    severity_order = ["PROPERTY", "INJURY", "FATAL"]
    result["severity"] = pd.Categorical(result["severity"], categories=severity_order, ordered=True)
    result = result.sort_values("severity")

    if plot:
        plt.figure()
        plt.bar(result["severity"], result["percentage"])
        plt.title("Severity Distribution (%)")
        plt.xlabel("Severity")
        plt.ylabel("Percentage of Collisions")
        plt.show()

    return result


# --------------------------------------------------
# 2. Severity by Hour (Stacked Bar - normalized)
# --------------------------------------------------
def severity_by_hour(df: pd.DataFrame, plot: bool = True) -> pd.DataFrame:
    """
    Compute severity distribution by hour of day.

    Returns:
        DataFrame with counts per hour and severity.
    """

    _validate_severity(df)

    result = aggregate_metrics(
        df,
        group_cols=["OCC_HOUR", "SEVERITY"],
        aggregations={"count": ("OBJECTID", "count")}
    )

    if plot:
        pivot_df = result.pivot(
            index="OCC_HOUR",
            columns="SEVERITY",
            values="count"
        ).fillna(0)

        # Normalize per hour
        pivot_df = pivot_df.div(pivot_df.sum(axis=1), axis=0)

        # Ensure consistent column order
        severity_order = ["PROPERTY", "INJURY", "FATAL"]
        pivot_df = pivot_df.reindex(columns=severity_order)

        pivot_df.plot(kind="bar", stacked=True)
        plt.title("Severity Distribution by Hour (%)")
        plt.xlabel("Hour of Day")
        plt.ylabel("Proportion of Collisions")
        plt.show()

    return result


# --------------------------------------------------
# 3. Severity × Pedestrian (Grouped Bar - normalized)
# --------------------------------------------------
def severity_by_pedestrian(df: pd.DataFrame, plot: bool = True) -> pd.DataFrame:
    """
    Compare severity distribution for pedestrian vs non-pedestrian collisions.

    Returns:
        DataFrame with counts by pedestrian involvement and severity.
    """

    _validate_severity(df)

    result = aggregate_metrics(
        df,
        group_cols=["PEDESTRIAN", "SEVERITY"],
        aggregations={"count": ("OBJECTID", "count")}
    )

    if plot:
        pivot_df = result.pivot(
            index="SEVERITY",
            columns="PEDESTRIAN",
            values="count"
        ).fillna(0)

        # Normalize per pedestrian group
        pivot_df = pivot_df.div(pivot_df.sum(axis=0), axis=1)

        # Ensure consistent severity order
        severity_order = ["PROPERTY", "INJURY", "FATAL"]
        pivot_df = pivot_df.reindex(severity_order)

        pivot_df.plot(kind="bar")
        plt.title("Severity vs Pedestrian Involvement (%)")
        plt.xlabel("Severity")
        plt.ylabel("Proportion of Collisions")
        plt.show()

    return result


# --------------------------------------------------
# 4. Fatal Hotspots (Neighbourhood)
# --------------------------------------------------
def fatal_hotspots_by_neighbourhood(
    df: pd.DataFrame,
    plot: bool = True,
    use_rate: bool = True
) -> pd.DataFrame:
    """
    Identify neighbourhoods with highest fatal collisions.

    Parameters:
        use_rate: if True, ranks by fatal rate instead of raw count

    Returns:
        DataFrame with fatal counts (and optionally rates).
    """

    _validate_severity(df)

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

        result = fatal_counts.merge(total_counts, on="NEIGHBOURHOOD_158")
        result["fatal_rate"] = result["fatal_count"] / result["total_count"]

        result = result.sort_values("fatal_rate", ascending=False)

        metric = "fatal_rate"
        label = "Fatal Collision Rate"

    else:
        result = fatal_counts.sort_values("fatal_count", ascending=False)

        metric = "fatal_count"
        label = "Fatal Collisions"

    if plot:
        top_n = result.head(10)

        plt.figure()
        plt.barh(top_n["NEIGHBOURHOOD_158"], top_n[metric])
        plt.title(f"Top 10 Neighbourhoods by {label}")
        plt.xlabel(label)
        plt.ylabel("Neighbourhood")
        plt.gca().invert_yaxis()
        plt.show()

    return result