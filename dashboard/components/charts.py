"""
Charts component for the dashboard.

Generates interactive charts and visualizations for collision data analysis.
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from pathlib import Path
import sys

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent))

try:
    from src.collision_analysis import count_collisions_by_hour
except ImportError:
    st.warning("Could not import collision_analysis module. Some charts may not be available.")
    count_collisions_by_hour = None


def display_collision_charts(data: pd.DataFrame, analysis_type: str):
    """
    Display charts based on the selected analysis type.

    Args:
        data: Collision data DataFrame
        analysis_type: Type of analysis to display
    """
    if data is None or data.empty:
        st.warning("No data available to display charts")
        return

    st.markdown('<div class="chart-container">', unsafe_allow_html=True)

    if analysis_type == "Overview":
        display_overview_charts(data)
    elif analysis_type == "Time Patterns":
        display_time_pattern_charts(data)
    elif analysis_type == "Location Analysis":
        display_location_charts(data)
    elif analysis_type == "Severity Analysis":
        display_severity_charts(data)

    st.markdown('</div>', unsafe_allow_html=True)


def display_overview_charts(data: pd.DataFrame):
    """Display overview charts showing general collision patterns."""
    st.subheader("Collision Overview")

    col1, col2 = st.columns(2)

    with col1:
        # Collision type distribution
        collision_types = data['COLLISION_TYPE'].value_counts().head(10)
        fig = px.bar(
            x=collision_types.values,
            y=collision_types.index,
            orientation='h',
            title="Top 10 Collision Types",
            labels={'x': 'Count', 'y': 'Collision Type'}
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Vehicle type distribution
        vehicle_types = data['VEHICLE_1_TYPE'].value_counts().head(8)
        fig = px.pie(
            values=vehicle_types.values,
            names=vehicle_types.index,
            title="Primary Vehicle Types Involved"
        )
        st.plotly_chart(fig, use_container_width=True)


def display_time_pattern_charts(data: pd.DataFrame):
    """Display charts showing temporal patterns in collisions."""
    st.subheader("Time Pattern Analysis")

    # Hourly collision pattern
    if count_collisions_by_hour and 'HOUR' in data.columns:
        try:
            hourly_counts = count_collisions_by_hour(data, 'HOUR')

            fig = px.bar(
                x=hourly_counts.index,
                y=hourly_counts.values,
                title="Collisions by Hour of Day",
                labels={'x': 'Hour', 'y': 'Number of Collisions'}
            )
            fig.update_layout(xaxis=dict(tickmode='linear', tick0=0, dtick=1))
            st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.error(f"Error generating hourly chart: {str(e)}")
    else:
        st.info("Hourly collision analysis not available")

    # Monthly trend (if we have enough data)
    if 'DATE' in data.columns:
        data['MONTH'] = pd.to_datetime(data['DATE']).dt.month
        monthly_counts = data.groupby('MONTH').size()

        fig = px.line(
            x=monthly_counts.index,
            y=monthly_counts.values,
            title="Monthly Collision Trend",
            labels={'x': 'Month', 'y': 'Number of Collisions'}
        )
        st.plotly_chart(fig, use_container_width=True)


def display_location_charts(data: pd.DataFrame):
    """Display charts showing location-based collision patterns."""
    st.subheader("Location Analysis")

    col1, col2 = st.columns(2)

    with col1:
        # Top neighbourhoods by collision count
        if 'NEIGHBOURHOOD' in data.columns:
            neighbourhood_counts = data['NEIGHBOURHOOD'].value_counts().head(10)
            fig = px.bar(
                x=neighbourhood_counts.values,
                y=neighbourhood_counts.index,
                orientation='h',
                title="Top 10 Neighbourhoods by Collision Count",
                labels={'x': 'Collision Count', 'y': 'Neighbourhood'}
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        # District distribution
        if 'DISTRICT' in data.columns:
            district_counts = data['DISTRICT'].value_counts()
            fig = px.pie(
                values=district_counts.values,
                names=district_counts.index,
                title="Collisions by District"
            )
            st.plotly_chart(fig, use_container_width=True)


def display_severity_charts(data: pd.DataFrame):
    """Display charts showing collision severity patterns."""
    st.subheader("Severity Analysis")

    # Create severity metrics
    severity_data = pd.DataFrame({
        'Severity': ['Non-Injury', 'Injury', 'Fatal'],
        'Count': [
            len(data) - data['INJURY_COLLISIONS'].sum() - data['FATAL_COLLISIONS'].sum(),
            data['INJURY_COLLISIONS'].sum(),
            data['FATAL_COLLISIONS'].sum()
        ]
    })

    col1, col2 = st.columns(2)

    with col1:
        # Severity distribution
        fig = px.bar(
            severity_data,
            x='Severity',
            y='Count',
            title="Collision Severity Distribution",
            color='Severity',
            color_discrete_map={
                'Non-Injury': 'lightblue',
                'Injury': 'orange',
                'Fatal': 'red'
            }
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Severity by collision type
        if 'COLLISION_TYPE' in data.columns:
            severity_by_type = data.groupby('COLLISION_TYPE')[['INJURY_COLLISIONS', 'FATAL_COLLISIONS']].sum()
            severity_by_type['Total'] = severity_by_type.sum(axis=1)
            severity_by_type = severity_by_type.nlargest(10, 'Total')

            fig = go.Figure()
            fig.add_trace(go.Bar(
                name='Injury Collisions',
                x=severity_by_type.index,
                y=severity_by_type['INJURY_COLLISIONS'],
                marker_color='orange'
            ))
            fig.add_trace(go.Bar(
                name='Fatal Collisions',
                x=severity_by_type.index,
                y=severity_by_type['FATAL_COLLISIONS'],
                marker_color='red'
            ))

            fig.update_layout(
                title="Severity by Collision Type (Top 10)",
                barmode='stack',
                xaxis_tickangle=-45
            )
            st.plotly_chart(fig, use_container_width=True)


def create_collision_heatmap(data: pd.DataFrame):
    """Create a heatmap showing collision density by location."""
    if 'LATITUDE' in data.columns and 'LONGITUDE' in data.columns:
        # Filter out invalid coordinates
        valid_data = data.dropna(subset=['LATITUDE', 'LONGITUDE'])
        valid_data = valid_data[
            (valid_data['LATITUDE'].between(43.5, 44.0)) &
            (valid_data['LONGITUDE'].between(-79.6, -79.2))
        ]

        if not valid_data.empty:
            fig = px.density_mapbox(
                valid_data,
                lat='LATITUDE',
                lon='LONGITUDE',
                radius=10,
                center=dict(lat=43.7, lon=-79.4),
                zoom=10,
                mapbox_style="open-street-map",
                title="Collision Density Heatmap"
            )
            return fig

    return None