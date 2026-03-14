"""
Metrics component for the dashboard.

Displays key performance indicators and summary statistics.
"""

import streamlit as st
import pandas as pd
from .data_loader import get_data_summary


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