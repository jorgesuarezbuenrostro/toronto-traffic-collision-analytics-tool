import pandas as pd
import streamlit as st

from dashboard.components.data_loader import get_data_summary
from dashboard.layouts import render_metric_grid
from dashboard.utils import format_number, format_percentage, calculate_data_quality_metrics

from src.severity_analysis import severity_distribution
from src.collision_analysis import (
    analyze_collisions_by_hour,
    analyze_top_neighbourhoods_by_collision_count,
)


def _safe_divide(numerator: float, denominator: float) -> float:
    """
    Safely divide two values.

    Parameters
    ----------
    numerator : float
        Numerator value.
    denominator : float
        Denominator value.

    Returns
    -------
    float
        Division result, or 0.0 when denominator is zero.
    """
    if denominator == 0:
        return 0.0
    return numerator / denominator


def display_key_metrics(data: pd.DataFrame) -> None:
    """
    Display high-level dashboard metrics.

    Uses lightweight dataset summary information together with reusable
    backend analysis functions for peak hour, severity share, and top location.

    Parameters
    ----------
    data : pd.DataFrame
        Prepared dashboard dataframe.
    """
    if data is None or data.empty:
        st.warning("No data available for key metrics.")
        return

    summary = get_data_summary(data)
    total_collisions = summary["total_collisions"]

    # --------------------------------------------------
    # Peak hour from backend analysis
    # --------------------------------------------------
    peak_hour_label = "N/A"
    peak_hour_count = 0

    try:
        hourly_df = analyze_collisions_by_hour(data)

        if not hourly_df.empty:
            top_hour_row = hourly_df.sort_values(
                by=["Collision_Count", "Hour"],
                ascending=[False, True]
            ).iloc[0]

            peak_hour_label = f"{int(top_hour_row['Hour']):02d}:00"
            peak_hour_count = int(top_hour_row["Collision_Count"])
    except Exception:
        pass

    # --------------------------------------------------
    # Severity shares from backend analysis
    # --------------------------------------------------
    injury_share = 0.0
    fatal_share = 0.0

    try:
        severity_df = severity_distribution(data)

        if not severity_df.empty:
            injury_row = severity_df[severity_df["severity"] == "INJURY"]
            fatal_row = severity_df[severity_df["severity"] == "FATAL"]

            if not injury_row.empty:
                injury_share = float(injury_row["percentage"].iloc[0])

            if not fatal_row.empty:
                fatal_share = float(fatal_row["percentage"].iloc[0])
    except Exception:
        pass

    # --------------------------------------------------
    # Top neighbourhood from backend analysis
    # --------------------------------------------------
    top_neighbourhood = "N/A"
    top_neighbourhood_count = 0

    try:
        neighbourhood_df = analyze_top_neighbourhoods_by_collision_count(
            data,
            top_n=1
        )

        if not neighbourhood_df.empty:
            top_row = neighbourhood_df.iloc[0]
            top_neighbourhood = str(top_row["Neighbourhood"])
            top_neighbourhood_count = int(top_row["Collision_Count"])
    except Exception:
        pass

    metrics = [
        {
            "label": "Total Collisions",
            "value": format_number(total_collisions),
            "delta": summary["date_range"],
        },
        {
            "label": "Peak Hour",
            "value": peak_hour_label,
            "delta": f"{format_number(peak_hour_count)} collisions",
        },
        {
            "label": "Injury Share",
            "value": format_percentage(injury_share),
            "delta": "Share of all collisions",
        },
        {
            "label": "Fatal Share",
            "value": format_percentage(fatal_share),
            "delta": "Share of all collisions",
        },
        {
            "label": "Top Neighbourhood",
            "value": top_neighbourhood,
            "delta": f"{format_number(top_neighbourhood_count)} collisions",
        },
        {
            "label": "Years Covered",
            "value": format_number(summary["years_covered"]),
            "delta": "Distinct years in filtered data",
        },
    ]

    render_metric_grid(metrics, columns=3)


def display_data_quality_metrics(data: pd.DataFrame) -> None:
    """
    Display dashboard-oriented data quality metrics.

    Parameters
    ----------
    data : pd.DataFrame
        Prepared dashboard dataframe.
    """
    if data is None or data.empty:
        st.warning("No data available for data quality metrics.")
        return

    quality = calculate_data_quality_metrics(data)

    metrics = [
        {
            "label": "Completeness",
            "value": format_percentage(quality.get("completeness_ratio", 0.0)),
            "delta": "Across displayed columns",
        },
        {
            "label": "Valid Coordinates",
            "value": format_number(quality.get("valid_coordinate_count", 0)),
            "delta": format_percentage(quality.get("valid_coordinate_ratio", 0.0)),
        },
        {
            "label": "Missing Values",
            "value": format_percentage(quality.get("missing_percentage", 0)),
            "delta": "Across filtered dataset",
        },
    ]

    render_metric_grid(metrics, columns=3)


def display_severity_metrics(data: pd.DataFrame) -> None:
    """
    Display severity-related metrics using the backend severity analysis.

    Parameters
    ----------
    data : pd.DataFrame
        Prepared dashboard dataframe.
    """
    if data is None or data.empty:
        st.warning("No data available for severity metrics.")
        return

    try:
        severity_df = severity_distribution(data)
    except Exception as exc:
        st.error(f"Unable to compute severity metrics: {exc}")
        return

    total_count = int(severity_df["count"].sum()) if not severity_df.empty else 0

    def _extract_metric(severity_name: str) -> dict:
        row = severity_df[severity_df["severity"] == severity_name]
        if row.empty:
            return {"count": 0, "percentage": 0.0}
        return {
            "count": int(row["count"].iloc[0]),
            "percentage": float(row["percentage"].iloc[0]),
        }

    property_metric = _extract_metric("PROPERTY")
    injury_metric = _extract_metric("INJURY")
    fatal_metric = _extract_metric("FATAL")

    metrics = [
        {
            "label": "Property Damage",
            "value": format_number(property_metric["count"]),
            "delta": format_percentage(property_metric["percentage"]),
        },
        {
            "label": "Injury Collisions",
            "value": format_number(injury_metric["count"]),
            "delta": format_percentage(injury_metric["percentage"]),
        },
        {
            "label": "Fatal Collisions",
            "value": format_number(fatal_metric["count"]),
            "delta": format_percentage(fatal_metric["percentage"]),
        },
        {
            "label": "Severity Records",
            "value": format_number(total_count),
            "delta": "Rows classified by severity",
        },
    ]

    render_metric_grid(metrics, columns=4)


def display_time_metrics(data: pd.DataFrame) -> None:
    """
    Display time-pattern metrics using backend hourly analysis.

    Parameters
    ----------
    data : pd.DataFrame
        Prepared dashboard dataframe.
    """
    if data is None or data.empty:
        st.warning("No data available for time metrics.")
        return

    try:
        hourly_df = analyze_collisions_by_hour(data)
    except Exception as exc:
        st.error(f"Unable to compute time metrics: {exc}")
        return

    if hourly_df.empty:
        st.info("No hourly collision data available.")
        return

    top_hour_row = hourly_df.sort_values(
        by=["Collision_Count", "Hour"],
        ascending=[False, True]
    ).iloc[0]

    peak_hour = int(top_hour_row["Hour"])
    peak_count = int(top_hour_row["Collision_Count"])

    average_per_hour = float(hourly_df["Collision_Count"].mean())
    active_hours = int((hourly_df["Collision_Count"] > 0).sum())

    metrics = [
        {
            "label": "Peak Hour",
            "value": f"{peak_hour:02d}:00",
            "delta": f"{format_number(peak_count)} collisions",
        },
        {
            "label": "Average per Hour",
            "value": f"{average_per_hour:.1f}",
            "delta": "Across 24 hours",
        },
        {
            "label": "Active Hours",
            "value": format_number(active_hours),
            "delta": "Hours with at least 1 collision",
        },
    ]

    render_metric_grid(metrics, columns=3)


def display_location_metrics(data: pd.DataFrame) -> None:
    """
    Display location-related metrics using backend neighbourhood analysis.

    Parameters
    ----------
    data : pd.DataFrame
        Prepared dashboard dataframe.
    """
    if data is None or data.empty:
        st.warning("No data available for location metrics.")
        return

    summary = get_data_summary(data)

    try:
        neighbourhood_df = analyze_top_neighbourhoods_by_collision_count(
            data,
            top_n=5
        )
    except Exception as exc:
        st.error(f"Unable to compute location metrics: {exc}")
        return

    top_neighbourhood = "N/A"
    top_neighbourhood_count = 0

    if not neighbourhood_df.empty:
        top_row = neighbourhood_df.iloc[0]
        top_neighbourhood = str(top_row["Neighbourhood"])
        top_neighbourhood_count = int(top_row["Collision_Count"])

    valid_coordinate_count = int(summary.get("valid_coordinate_count", 0))
    total_collisions = int(summary.get("total_collisions", 0))
    mapped_ratio = _safe_divide(valid_coordinate_count, total_collisions)

    metrics = [
        {
            "label": "Top Neighbourhood",
            "value": top_neighbourhood,
            "delta": f"{format_number(top_neighbourhood_count)} collisions",
        },
        {
            "label": "Neighbourhood Coverage",
            "value": format_number(summary.get("neighbourhood_count", 0)),
            "delta": "Distinct neighbourhoods",
        },
        {
            "label": "Mappable Records",
            "value": format_number(valid_coordinate_count),
            "delta": format_percentage(mapped_ratio),
        },
    ]

    render_metric_grid(metrics, columns=3)