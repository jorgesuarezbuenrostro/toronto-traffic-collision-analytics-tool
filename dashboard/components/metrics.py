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
        'label': "Total Collisions",
        'value': format_number(summary.get('total_collisions', 0)),
        'help': "Total number of collision records",
        'color': METRIC_CONFIG["card_colors"]["total_collisions"]
    })

    # Injury collisions
    metrics.append({
        'label': "Injury Collisions",
        'value': format_number(summary.get('injury_collisions', 0)),
        'help': "Collisions resulting in injuries",
        'color': METRIC_CONFIG["card_colors"]["injury_collisions"]
    })

    # Fatal collisions
    metrics.append({
        'label': "Fatal Collisions",
        'value': format_number(summary.get('fatal_collisions', 0)),
        'help': "Collisions resulting in fatalities",
        'color': METRIC_CONFIG["card_colors"]["fatal_collisions"]
    })

    # Unique neighbourhoods
    metrics.append({
        'label': "Unique Neighbourhoods",
        'value': format_number(summary.get('unique_neighbourhoods', 0)),
        'help': "Number of different neighbourhoods with collision data",
        'color': METRIC_CONFIG["card_colors"]["total_collisions"]
    })

    # Peak hour
    peak_hour = summary.get('most_common_hour')
    metrics.append({
        'label': "Peak Hour",
        'value': f"{peak_hour}:00" if peak_hour is not None else "N/A",
        'help': "Hour with most collisions",
        'color': METRIC_CONFIG["card_colors"]["peak_hour"]
    })

    # Daily average
    daily_avg = summary.get('daily_average', 0)
    metrics.append({
        'label': "Daily Average",
        'value': format_number(daily_avg, 1),
        'help': "Average collisions per day",
        'color': METRIC_CONFIG["card_colors"]["daily_average"]
    })

    # Injury rate
    injury_rate = summary.get('injury_rate', 0)
    metrics.append({
        'label': "Injury Rate",
        'value': format_percentage(injury_rate),
        'help': "Percentage of collisions involving injuries",
        'color': METRIC_CONFIG["card_colors"]["injury_rate"]
    })

    # Fatality rate
    fatality_rate = summary.get('fatality_rate', 0)
    metrics.append({
        'label': "Fatality Rate",
        'value': format_percentage(fatality_rate, 2),
        'help': "Percentage of collisions involving fatalities",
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

    st.subheader("Data Quality Overview")

    # Quality metrics grid
    quality_metrics = [
        {
            'label': "Total Records",
            'value': format_number(quality.get('total_rows', 0)),
            'help': "Number of collision records"
        },
        {
            'label': "Missing Values",
            'value': format_number(quality.get('missing_cells', 0)),
            'help': "Total missing data points"
        },
        {
            'label': "Data Completeness",
            'value': format_percentage(quality.get('completeness_score', 0)),
            'help': "Percentage of complete data"
        },
        {
            'label': "Duplicate Records",
            'value': format_number(quality.get('duplicate_rows', 0)),
            'help': "Number of duplicate records"
        }
    ]

    render_metric_grid(quality_metrics, columns=4)

    # Show missing data by column if any
    if quality.get('missing_cells', 0) > 0:
        st.subheader("Missing Data by Column")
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

    st.subheader("Severity Analysis")

    # Calculate severity counts
    non_injury = len(data) - data[DataColumn.INJURY_COLLISIONS.value].sum() - data[DataColumn.FATAL_COLLISIONS.value].sum()
    injury = data[DataColumn.INJURY_COLLISIONS.value].sum()
    fatal = data[DataColumn.FATAL_COLLISIONS.value].sum()

    severity_metrics = [
        {
            'label': SeverityLevel.NON_INJURY.value,
            'value': format_number(non_injury),
            'help': "Collisions with no injuries or fatalities"
        },
        {
            'label': SeverityLevel.INJURY.value,
            'value': format_number(injury),
            'help': "Collisions resulting in injuries"
        },
        {
            'label': SeverityLevel.FATAL.value,
            'value': format_number(fatal),
            'help': "Collisions resulting in fatalities"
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

    st.subheader("Time-Based Metrics")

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
                'label': "Peak Hour Collisions",
                'value': format_number(peak_hour_count),
                'help': "Number of collisions at peak hour"
            }
        ]

        # Time period analysis
        from ..utils import get_time_period
        if peak_hour is not None:
            time_period = get_time_period(peak_hour)
            time_metrics.append({
                'label': "Peak Time Period",
                'value': time_period,
                'help': "Time period with most collisions"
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
                'label': "Unique Neighbourhoods",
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
                'label': "Unique Districts",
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


def display_key_metrics(data: pd.DataFrame):
    """
    Display key metrics in a grid layout.

    Args:
        data: Collision data DataFrame
    """
    if data is None or data.empty:
        st.warning("No data available to display metrics")
        return

    summary = get_data_summary(data)

    # Create metric cards in columns
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric(
            label="Total Collisions",
            value=f"{summary.get('total_collisions', 0):,}",
            help="Total number of collision records"
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric(
            label="Injury Collisions",
            value=f"{summary.get('injury_collisions', 0):,}",
            help="Collisions resulting in injuries"
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with col3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric(
            label="Fatal Collisions",
            value=f"{summary.get('fatal_collisions', 0):,}",
            help="Collisions resulting in fatalities"
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with col4:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric(
            label="Unique Neighbourhoods",
            value=f"{summary.get('unique_neighbourhoods', 0):,}",
            help="Number of different neighbourhoods with collision data"
        )
        st.markdown('</div>', unsafe_allow_html=True)

    # Additional metrics row
    col5, col6, col7, col8 = st.columns(4)

    with col5:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        most_common_hour = summary.get('most_common_hour')
        st.metric(
            label="Peak Hour",
            value=f"{most_common_hour}:00" if most_common_hour is not None else "N/A",
            help="Hour with most collisions"
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with col6:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        collision_rate = summary.get('total_collisions', 0) / max(1, data['DATE'].nunique())
        st.metric(
            label="Daily Average",
            value=f"{collision_rate:.1f}",
            help="Average collisions per day"
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with col7:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        injury_rate = (summary.get('injury_collisions', 0) / max(1, summary.get('total_collisions', 1))) * 100
        st.metric(
            label="Injury Rate",
            value=f"{injury_rate:.1f}%",
            help="Percentage of collisions involving injuries"
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with col8:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        fatality_rate = (summary.get('fatal_collisions', 0) / max(1, summary.get('total_collisions', 1))) * 100
        st.metric(
            label="Fatality Rate",
            value=f"{fatality_rate:.2f}%",
            help="Percentage of collisions involving fatalities"
        )
        st.markdown('</div>', unsafe_allow_html=True)


def display_data_quality_metrics(data: pd.DataFrame):
    """
    Display data quality metrics.

    Args:
        data: Collision data DataFrame
    """
    if data is None or data.empty:
        return

    st.subheader("Data Quality Overview")

    # Calculate quality metrics
    total_rows = len(data)
    missing_data = data.isnull().sum().sum()
    missing_percentage = (missing_data / (total_rows * len(data.columns))) * 100

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Records", f"{total_rows:,}")

    with col2:
        st.metric("Missing Values", f"{missing_data:,}")

    with col3:
        st.metric("Data Completeness", f"{100 - missing_percentage:.1f}%")

    # Show missing data by column
    if missing_data > 0:
        st.subheader("Missing Data by Column")
        missing_by_column = data.isnull().sum()
        missing_by_column = missing_by_column[missing_by_column > 0]

        if not missing_by_column.empty:
            missing_df = pd.DataFrame({
                'Column': missing_by_column.index,
                'Missing Count': missing_by_column.values,
                'Missing %': (missing_by_column.values / total_rows * 100).round(2)
            })
            st.dataframe(missing_df, use_container_width=True)