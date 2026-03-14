"""
Charts component for the dashboard.

Generates interactive charts and visualizations for collision data analysis.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Optional, Dict, Any
from pathlib import Path
import sys

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent))

from ..utils import safe_dataframe_operation, setup_logging
from ..config import CHART_CONFIG, ERROR_MESSAGES
from ..constants import (
    DataColumn, SeverityLevel, AnalysisType,
    CHART_COLORS, SEVERITY_COLORS
)
from ..layouts import render_chart_section

logger = setup_logging()

# Try to import analytical functions
try:
    from src.collision_analysis import count_collisions_by_hour
    logger.info("Successfully imported collision_analysis functions")
except ImportError:
    logger.warning("Could not import collision_analysis module. Some charts may not be available.")
    count_collisions_by_hour = None


def display_collision_charts(data: pd.DataFrame, analysis_type: str) -> None:
    """
    Display charts based on the selected analysis type.

    Args:
        data: Collision data DataFrame
        analysis_type: Type of analysis to display
    """
    if data is None or data.empty:
        st.warning("No data available to display charts")
        return

    # Map analysis type names to keys
    analysis_key_map = {
        "Overview": AnalysisType.OVERVIEW.value,
        "Time Patterns": AnalysisType.TIME_PATTERNS.value,
        "Location Analysis": AnalysisType.LOCATION_ANALYSIS.value,
        "Severity Analysis": AnalysisType.SEVERITY_ANALYSIS.value
    }

    analysis_key = analysis_key_map.get(analysis_type, AnalysisType.OVERVIEW.value)

    # Route to appropriate chart function
    chart_functions = {
        AnalysisType.OVERVIEW.value: display_overview_charts,
        AnalysisType.TIME_PATTERNS.value: display_time_pattern_charts,
        AnalysisType.LOCATION_ANALYSIS.value: display_location_charts,
        AnalysisType.SEVERITY_ANALYSIS.value: display_severity_charts
    }

    chart_function = chart_functions.get(analysis_key, display_overview_charts)
    render_chart_section(f"{analysis_type} Charts", chart_function, data)


@safe_dataframe_operation
def display_overview_charts(data: pd.DataFrame) -> None:
    """Display overview charts showing general collision patterns."""
    col1, col2 = st.columns(2)

    with col1:
        # Collision type distribution
        if DataColumn.COLLISION_TYPE.value in data.columns:
            collision_types = data[DataColumn.COLLISION_TYPE.value].value_counts().head(10)
            fig = px.bar(
                x=collision_types.values,
                y=collision_types.index,
                orientation='h',
                title="Top 10 Collision Types",
                labels={'x': 'Count', 'y': 'Collision Type'},
                color_discrete_sequence=[CHART_COLORS[0]]
            )
            fig.update_layout(
                height=CHART_CONFIG["height"],
                font=dict(size=CHART_CONFIG["fonts"]["label_size"])
            )
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Vehicle type distribution
        if DataColumn.VEHICLE_1_TYPE.value in data.columns:
            vehicle_types = data[DataColumn.VEHICLE_1_TYPE.value].value_counts().head(8)
            fig = px.pie(
                values=vehicle_types.values,
                names=vehicle_types.index,
                title="Primary Vehicle Types Involved",
                color_discrete_sequence=CHART_COLORS[:len(vehicle_types)]
            )
            st.plotly_chart(fig, use_container_width=True)


@safe_dataframe_operation
def display_time_pattern_charts(data: pd.DataFrame) -> None:
    """Display charts showing temporal patterns in collisions."""
    # Hourly collision pattern
    if count_collisions_by_hour and DataColumn.HOUR.value in data.columns:
        try:
            hourly_counts = count_collisions_by_hour(data, DataColumn.HOUR.value)

            fig = px.bar(
                x=hourly_counts.index,
                y=hourly_counts.values,
                title="Collisions by Hour of Day",
                labels={'x': 'Hour', 'y': 'Number of Collisions'},
                color_discrete_sequence=[CHART_COLORS[1]]
            )
            fig.update_layout(
                xaxis=dict(tickmode='linear', tick0=0, dtick=1),
                height=CHART_CONFIG["height"]
            )
            st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            logger.error(f"Error generating hourly chart: {str(e)}")
            st.error("Unable to generate hourly collision chart")
    else:
        st.info("Hourly collision analysis not available - missing collision_analysis module")

    # Monthly trend (if we have enough data)
    if DataColumn.DATE.value in data.columns:
        try:
            data_copy = data.copy()
            data_copy['MONTH'] = pd.to_datetime(data_copy[DataColumn.DATE.value]).dt.month
            monthly_counts = data_copy.groupby('MONTH').size()

            fig = px.line(
                x=monthly_counts.index,
                y=monthly_counts.values,
                title="Monthly Collision Trend",
                labels={'x': 'Month', 'y': 'Number of Collisions'},
                color_discrete_sequence=[CHART_COLORS[2]]
            )
            fig.update_layout(height=CHART_CONFIG["height"])
            st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            logger.error(f"Error generating monthly trend chart: {str(e)}")
            st.error("Unable to generate monthly trend chart")


@safe_dataframe_operation
def display_location_charts(data: pd.DataFrame) -> None:
    """Display charts showing location-based collision patterns."""
    col1, col2 = st.columns(2)

    with col1:
        # Top neighbourhoods by collision count
        if DataColumn.NEIGHBOURHOOD.value in data.columns:
            neighbourhood_counts = data[DataColumn.NEIGHBOURHOOD.value].value_counts().head(10)
            fig = px.bar(
                x=neighbourhood_counts.values,
                y=neighbourhood_counts.index,
                orientation='h',
                title="Top 10 Neighbourhoods by Collision Count",
                labels={'x': 'Collision Count', 'y': 'Neighbourhood'},
                color_discrete_sequence=[CHART_COLORS[3]]
            )
            fig.update_layout(height=CHART_CONFIG["height"])
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        # District distribution
        if DataColumn.DISTRICT.value in data.columns:
            district_counts = data[DataColumn.DISTRICT.value].value_counts()
            fig = px.pie(
                values=district_counts.values,
                names=district_counts.index,
                title="Collisions by District",
                color_discrete_sequence=CHART_COLORS[:len(district_counts)]
            )
            st.plotly_chart(fig, use_container_width=True)


@safe_dataframe_operation
def display_severity_charts(data: pd.DataFrame) -> None:
    """Display charts showing collision severity patterns."""
    # Severity distribution
    severity_data = pd.DataFrame({
        'Severity': [SeverityLevel.NON_INJURY.value, SeverityLevel.INJURY.value, SeverityLevel.FATAL.value],
        'Count': [
            len(data) - data[DataColumn.INJURY_COLLISIONS.value].sum() - data[DataColumn.FATAL_COLLISIONS.value].sum(),
            data[DataColumn.INJURY_COLLISIONS.value].sum(),
            data[DataColumn.FATAL_COLLISIONS.value].sum()
        ]
    })

    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            severity_data,
            x='Severity',
            y='Count',
            title="Collision Severity Distribution",
            color='Severity',
            color_discrete_map=SEVERITY_COLORS
        )
        fig.update_layout(height=CHART_CONFIG["height"])
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Severity by collision type
        if DataColumn.COLLISION_TYPE.value in data.columns:
            severity_by_type = data.groupby(DataColumn.COLLISION_TYPE.value)[
                [DataColumn.INJURY_COLLISIONS.value, DataColumn.FATAL_COLLISIONS.value]
            ].sum()
            severity_by_type['Total'] = severity_by_type.sum(axis=1)
            severity_by_type = severity_by_type.nlargest(10, 'Total')

            fig = go.Figure()
            fig.add_trace(go.Bar(
                name='Injury Collisions',
                x=severity_by_type.index,
                y=severity_by_type[DataColumn.INJURY_COLLISIONS.value],
                marker_color=SEVERITY_COLORS[SeverityLevel.INJURY.value]
            ))
            fig.add_trace(go.Bar(
                name='Fatal Collisions',
                x=severity_by_type.index,
                y=severity_by_type[DataColumn.FATAL_COLLISIONS.value],
                marker_color=SEVERITY_COLORS[SeverityLevel.FATAL.value]
            ))

            fig.update_layout(
                title="Severity by Collision Type (Top 10)",
                barmode='stack',
                xaxis_tickangle=-45,
                height=CHART_CONFIG["height"]
            )
            st.plotly_chart(fig, use_container_width=True)


@safe_dataframe_operation
def create_collision_heatmap(data: pd.DataFrame) -> Optional[go.Figure]:
    """
    Create a heatmap showing collision density by location.

    Args:
        data: Collision data DataFrame

    Returns:
        Plotly figure object or None if creation fails
    """
    if (DataColumn.LATITUDE.value not in data.columns or
        DataColumn.LONGITUDE.value not in data.columns):
        return None

    # Filter out invalid coordinates
    valid_data = data.dropna(subset=[DataColumn.LATITUDE.value, DataColumn.LONGITUDE.value])
    valid_data = valid_data[
        (valid_data[DataColumn.LATITUDE.value].between(43.5, 44.0)) &
        (valid_data[DataColumn.LONGITUDE.value].between(-79.6, -79.2))
    ]

    if valid_data.empty:
        return None

    fig = px.density_mapbox(
        valid_data,
        lat=DataColumn.LATITUDE.value,
        lon=DataColumn.LONGITUDE.value,
        radius=10,
        center=dict(lat=43.7, lon=-79.4),
        zoom=10,
        mapbox_style="open-street-map",
        title="Collision Density Heatmap"
    )

    return fig


def display_collision_timeline(data: pd.DataFrame, date_column: str = DataColumn.DATE.value) -> None:
    """
    Display a timeline chart of collisions over time.

    Args:
        data: Collision data DataFrame
        date_column: Name of the date column
    """
    if date_column not in data.columns:
        st.warning(f"Date column '{date_column}' not found in data")
        return

    try:
        # Group by date and count collisions
        daily_counts = data.groupby(data[date_column].dt.date).size().reset_index()
        daily_counts.columns = ['Date', 'Collisions']

        fig = px.line(
            daily_counts,
            x='Date',
            y='Collisions',
            title="Daily Collision Timeline",
            labels={'Collisions': 'Number of Collisions'},
            color_discrete_sequence=[CHART_COLORS[4]]
        )
        fig.update_layout(height=CHART_CONFIG["height"])
        st.plotly_chart(fig, use_container_width=True)

    except Exception as e:
        logger.error(f"Error creating timeline chart: {str(e)}")
        st.error("Unable to create collision timeline")


def display_correlation_matrix(data: pd.DataFrame, columns: Optional[list] = None) -> None:
    """
    Display a correlation matrix for numeric columns.

    Args:
        data: Collision data DataFrame
        columns: Specific columns to include (optional)
    """
    if columns is None:
        # Select numeric columns
        numeric_cols = data.select_dtypes(include=['int64', 'float64']).columns.tolist()
        columns = numeric_cols[:10]  # Limit to first 10 numeric columns

    if len(columns) < 2:
        st.info("Not enough numeric columns for correlation analysis")
        return

    try:
        corr_matrix = data[columns].corr()

        fig = px.imshow(
            corr_matrix,
            text_auto=True,
            aspect="auto",
            title="Feature Correlation Matrix",
            color_continuous_scale="RdBu_r"
        )
        fig.update_layout(height=CHART_CONFIG["height"])
        st.plotly_chart(fig, use_container_width=True)

    except Exception as e:
        logger.error(f"Error creating correlation matrix: {str(e)}")
        st.error("Unable to create correlation matrix")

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