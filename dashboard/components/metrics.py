"""
Metrics component for the dashboard.

Displays key performance indicators and summary statistics.
"""

import streamlit as st
import pandas as pd
from typing import List, Dict, Any, Optional
from ..utils import format_number, format_percentage
from .data_loader import get_data_summary
from ..config import METRIC_CONFIG
from ..constants import DataColumn, SeverityLevel
from ..layouts import render_metric_grid


def display_key_metrics(data: pd.DataFrame) -> None:
    """
    Display key metrics in a grid layout.

    Args:
        data: Collision data DataFrame
    """
    if data is None or data.empty:
        st.warning("No data available to display metrics")
        return

    summary = get_data_summary(data)

    # Create metrics list
    metrics = []

    # Total collisions
    metrics.append({
        'label': "Total Recorded Collisions",
        'value': format_number(summary.get('total_collisions', 0)),
        'help': "Total collision records in the current filtered selection",
        'color': METRIC_CONFIG["card_colors"]["total_collisions"]
    })

    # Injury collisions
    metrics.append({
        'label': "Injury-Related Collisions",
        'value': format_number(summary.get('injury_collisions', 0)),
        'help': "Collision records involving reported injuries",
        'color': METRIC_CONFIG["card_colors"]["injury_collisions"]
    })

    # Fatal collisions
    metrics.append({
        'label': "Fatal Collisions Records",
        'value': format_number(summary.get('fatal_collisions', 0)),
        'help': "Collision records involving at least one fatal outcome",
        'color': METRIC_CONFIG["card_colors"]["fatal_collisions"]
    })

    # Unique neighbourhoods
    metrics.append({
        'label': "Neighbourhoods Affected",
        'value': format_number(summary.get('unique_neighbourhoods', 0)),
        'help': "Neighbourhoods represented in the current filtered dataset",
        'color': METRIC_CONFIG["card_colors"]["total_collisions"]
    })

    # Peak hour
    peak_hour = summary.get('most_common_hour')
    metrics.append({
        'label': "Peak Collision Hour",
        'value': f"{peak_hour}:00" if peak_hour is not None else "N/A",
        'help': "Hour with the highest recorded collision volume",
        'color': METRIC_CONFIG["card_colors"]["peak_hour"]
    })

    # Daily average
    daily_avg = summary.get('daily_average', 0)
    metrics.append({
        'label': "Average Daily Collisions",
        'value': format_number(daily_avg, 1),
        'help': "Average number of collisions per day in the current selection",
        'color': METRIC_CONFIG["card_colors"]["daily_average"]
    })

    # Injury rate
    injury_rate = summary.get('injury_rate', 0)
    metrics.append({
        'label': "Injury Collision Rate",
        'value': format_percentage(injury_rate),
        'help': "Share of collision records involving reported injuries",
        'color': METRIC_CONFIG["card_colors"]["injury_rate"]
    })

    # Fatality rate
    fatality_rate = summary.get('fatality_rate', 0)
    metrics.append({
        'label': "Fatal Collision Rate",
        'value': format_percentage(fatality_rate, 2),
        'help': "Share of collision records involving at least one fatality",
        'color': METRIC_CONFIG["card_colors"]["fatality_rate"]
    })

    # Render metrics grid
    render_metric_grid(metrics, columns=4)


def display_data_quality_metrics(data: pd.DataFrame) -> None:
    """
    Display data quality metrics.

    Args:
        data: Collision data DataFrame
    """
    if data is None or data.empty:
        return

    from ..utils import calculate_data_quality_metrics

    quality = calculate_data_quality_metrics(data)

    st.subheader("Data Quality Checks")

    # Quality metrics grid
    quality_metrics = [
        {
            'label': "Total Records Reviewed",
            'value': format_number(quality.get('total_rows', 0)),
            'help': "Number of collision records included in the current selection"
        },
        {
            'label': "Missing Data Points",
            'value': format_number(quality.get('missing_cells', 0)),
            'help': "Total missing values detected in the current dataset"
        },
        {
            'label': "Completeness Score",
            'value': format_percentage(quality.get('completeness_score', 0)),
            'help': "Estimated share of non-missing values across the dataset"
        },
        {
            'label': "Duplicate Entries",
            'value': format_number(quality.get('duplicate_rows', 0)),
            'help': "Potential duplicate collision records identified in the dataset"
        }
    ]

    render_metric_grid(quality_metrics, columns=4)

    # Show missing data by column if any
    if quality.get('missing_cells', 0) > 0:
        st.subheader("Columns with Missing Data")
        column_completeness = quality.get('column_completeness', {})

        missing_data = []
        for col, completeness in column_completeness.items():
            if completeness < 1.0:
                missing_count = int((1 - completeness) * len(data))
                missing_data.append({
                    'Column': col,
                    'Missing Count': missing_count,
                    'Missing %': format_percentage(1 - completeness)
                })

        if missing_data:
            missing_df = pd.DataFrame(missing_data)
            st.dataframe(missing_df, use_container_width=True)


def display_severity_metrics(data: pd.DataFrame) -> None:
    """
    Display severity-specific metrics.

    Args:
        data: Collision data DataFrame
    """
    if data is None or data.empty:
        return

    st.subheader("Severity Impact Metrics")

    # Calculate severity counts
    non_injury = len(data) - data[DataColumn.INJURY_COLLISIONS.value].sum() - data[DataColumn.FATAL_COLLISIONS.value].sum()
    injury = data[DataColumn.INJURY_COLLISIONS.value].sum()
    fatal = data[DataColumn.FATAL_COLLISIONS.value].sum()

    severity_metrics = [
        {
            'label': SeverityLevel.NON_INJURY.value,
            'value': format_number(non_injury),
            'help': "Collision records with no reported injuries or fatalities"
        },
        {
            'label': SeverityLevel.INJURY.value,
            'value': format_number(injury),
            'help': "Collision records involving reported injuries"
        },
        {
            'label': SeverityLevel.FATAL.value,
            'value': format_number(fatal),
            'help': "Collision records involving at least one fatal outcome"
        }
    ]

    render_metric_grid(severity_metrics, columns=3)


def display_time_metrics(data: pd.DataFrame) -> None:
    """
    Display time-based metrics.

    Args:
        data: Collision data DataFrame
    """
    if data is None or data.empty:
        return

    st.subheader("Time-Based Risk Indicators")

    # Peak hour analysis
    if DataColumn.HOUR.value in data.columns:
        peak_hour = data[DataColumn.HOUR.value].mode().iloc[0] if not data[DataColumn.HOUR.value].empty else None
        peak_hour_count = data[DataColumn.HOUR.value].value_counts().max() if not data[DataColumn.HOUR.value].empty else 0

        time_metrics = [
            {
                'label': "Peak Hour",
                'value': f"{peak_hour}:00" if peak_hour is not None else "N/A",
                'help': "Hour with most collisions"
            },
            {
                'label': "Collisions at Peak Hour",
                'value': format_number(peak_hour_count),
                'help': "Number of collision records occurring during the peak hour"
            }
        ]

        # Time period analysis
        from ..utils import get_time_period
        if peak_hour is not None:
            time_period = get_time_period(peak_hour)
            time_metrics.append({
                'label': "Peak Time Window",
                'value': time_period,
                'help': "Broader time period associated with the highest collision activity"
            })

        render_metric_grid(time_metrics, columns=3)


def display_location_metrics(data: pd.DataFrame) -> None:
    """
    Display location-based metrics.

    Args:
        data: Collision data DataFrame
    """
    if data is None or data.empty:
        return

    st.subheader("Location-Based Metrics")

    location_metrics = []

    # Neighbourhood metrics
    if DataColumn.NEIGHBOURHOOD.value in data.columns:
        unique_neighbourhoods = data[DataColumn.NEIGHBOURHOOD.value].nunique()
        top_neighbourhood = data[DataColumn.NEIGHBOURHOOD.value].mode().iloc[0] if not data[DataColumn.NEIGHBOURHOOD.value].empty else "N/A"

        location_metrics.extend([
            {
                'label': "Neighbourhoods Affected",
                'value': format_number(unique_neighbourhoods),
                'help': "Number of neighbourhoods with collisions"
            },
            {
                'label': "Top Neighbourhood",
                'value': str(top_neighbourhood)[:20] + "..." if len(str(top_neighbourhood)) > 20 else str(top_neighbourhood),
                'help': "Neighbourhood with most collisions"
            }
        ])

    # District metrics
    if DataColumn.DISTRICT.value in data.columns:
        unique_districts = data[DataColumn.DISTRICT.value].nunique()
        top_district = data[DataColumn.DISTRICT.value].mode().iloc[0] if not data[DataColumn.DISTRICT.value].empty else "N/A"

        location_metrics.extend([
            {
                'label': "Districts Affected",
                'value': format_number(unique_districts),
                'help': "Number of districts with collisions"
            },
            {
                'label': "Top District",
                'value': str(top_district)[:20] + "..." if len(str(top_district)) > 20 else str(top_district),
                'help': "District with most collisions"
            }
        ])

    if location_metrics:
        render_metric_grid(location_metrics, columns=4)