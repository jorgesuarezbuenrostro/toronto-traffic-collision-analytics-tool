import pandas as pd
import matplotlib.pyplot as plt
from data_pipeline.analytics_core import aggregate_metrics


# --------------------------------------------------
# 1. Severity Distribution (Bar Chart)
# --------------------------------------------------
def severity_distribution(df: pd.DataFrame, plot: bool = True) -> pd.DataFrame:
    """
    Compute overall severity distribution.
    """

    result = (
        df["SEVERITY"]
        .value_counts()
        .reset_index()
    )

    result.columns = ["severity", "count"]

    # Add percentage
    result["percentage"] = result["count"] / result["count"].sum()

    if plot:
        plt.figure()
        plt.bar(result["severity"], result["count"])
        plt.title("Severity Distribution")
        plt.xlabel("Severity")
        plt.ylabel("Number of Collisions")
        plt.show()

    return result


# --------------------------------------------------
# 2. Severity by Hour (Stacked Bar)
# --------------------------------------------------
def severity_by_hour(df: pd.DataFrame, plot: bool = True) -> pd.DataFrame:
    """
    Compute severity distribution by hour of day.
    """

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

        pivot_df.plot(kind="bar", stacked=True)
        plt.title("Severity by Hour")
        plt.xlabel("Hour of Day")
        plt.ylabel("Number of Collisions")
        plt.show()

    return result


# --------------------------------------------------
# 3. Severity × Pedestrian (Grouped Bar)
# --------------------------------------------------
def severity_by_pedestrian(df: pd.DataFrame, plot: bool = True) -> pd.DataFrame:
    """
    Compare severity distribution for pedestrian vs non-pedestrian collisions.
    """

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

        pivot_df.plot(kind="bar")
        plt.title("Severity vs Pedestrian Involvement")
        plt.xlabel("Severity")
        plt.ylabel("Number of Collisions")
        plt.show()

    return result


# --------------------------------------------------
# 4. Fatal Hotspots Map (Neighbourhood-based)
# --------------------------------------------------
def fatal_hotspots_by_neighbourhood(df: pd.DataFrame, plot: bool = True) -> pd.DataFrame:
    """
    Identify neighbourhoods with highest fatal collisions.
    """

    df_fatal = df[df["SEVERITY"] == "FATAL"]

    result = aggregate_metrics(
        df_fatal,
        group_cols=["NEIGHBOURHOOD_158"],
        aggregations={"fatal_count": ("OBJECTID", "count")},
        sort_by="fatal_count"
    )

    if plot:
        top_n = result.head(10)

        plt.figure()
        plt.barh(top_n["NEIGHBOURHOOD_158"], top_n["fatal_count"])
        plt.title("Top 10 Neighbourhoods by Fatal Collisions")
        plt.xlabel("Fatal Collisions")
        plt.ylabel("Neighbourhood")
        plt.gca().invert_yaxis()
        plt.show()

    return result