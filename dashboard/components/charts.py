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

# Try to import analytical functions from the data pipeline
try:
    from src.collision_analysis import (
        analyze_collisions_by_hour,
        analyze_top_neighbourhoods_by_collision_count
    )
    from src.severity_analysis import (
        severity_distribution,
        severity_by_hour,
        severity_by_pedestrian,
        fatal_hotspots_by_neighbourhood
    )
    from src.pedestrian_analysis import analyze_pedestrian_involvement
    from src.cyclist_analysis import analyze_cyclist_involvement

    logger.info("Successfully imported data pipeline analysis functions")
except ImportError:
    logger.warning("Could not import data pipeline analysis module. Some charts may not be available.")
    analyze_collisions_by_hour = None
    analyze_top_neighbourhoods_by_collision_count = None
    severity_distribution = None
    severity_by_hour = None
    severity_by_pedestrian = None
    fatal_hotspots_by_neighbourhood = None
    analyze_pedestrian_involvement = None
    analyze_cyclist_involvement = None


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

    # Participant involvement (pedestrian / cyclist)
    with st.expander("🧍 Pedestrian & Cyclist Involvement"):
        row1, row2 = st.columns(2)

        with row1:
            if analyze_pedestrian_involvement is not None:
                try:
                    ped_df = analyze_pedestrian_involvement(data, include_unknown=True)
                    fig = px.bar(
                        ped_df,
                        x="Collision_Count",
                        y="Pedestrian_Involvement",
                        orientation='h',
                        title="Pedestrian Involvement",
                        labels={"Collision_Count": "Collision Count", "Pedestrian_Involvement": "Involvement"},
                        color_discrete_sequence=[CHART_COLORS[4]]
                    )
                    fig.update_layout(height=CHART_CONFIG["height"])
                    st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    logger.error(f"Error generating pedestrian involvement chart: {str(e)}")
                    st.error("Unable to generate pedestrian involvement chart")
            else:
                st.info("Pedestrian involvement analysis not available")

        with row2:
            if analyze_cyclist_involvement is not None:
                try:
                    cyc_df = analyze_cyclist_involvement(data, include_unknown=True)
                    fig = px.bar(
                        cyc_df,
                        x="Collision_Count",
                        y="Cyclist_Involvement",
                        orientation='h',
                        title="Cyclist Involvement",
                        labels={"Collision_Count": "Collision Count", "Cyclist_Involvement": "Involvement"},
                        color_discrete_sequence=[CHART_COLORS[5]]
                    )
                    fig.update_layout(height=CHART_CONFIG["height"])
                    st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    logger.error(f"Error generating cyclist involvement chart: {str(e)}")
                    st.error("Unable to generate cyclist involvement chart")
            else:
                st.info("Cyclist involvement analysis not available")


@safe_dataframe_operation
def display_time_pattern_charts(data: pd.DataFrame) -> None:
    """Display charts showing temporal patterns in collisions."""

    # Hourly collision pattern
    if analyze_collisions_by_hour is not None:
        try:
            hour_col = "OCC_HOUR_STD" if "OCC_HOUR_STD" in data.columns else DataColumn.HOUR.value
            hourly_counts = analyze_collisions_by_hour(data, hour_col=hour_col)

            fig = px.bar(
                hourly_counts,
                x="Hour",
                y="Collision_Count",
                title="Collisions by Hour of Day",
                labels={"Hour": "Hour", "Collision_Count": "Number of Collisions"},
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
        # Top neighbourhoods by collision count (pipeline function)
        if analyze_top_neighbourhoods_by_collision_count is not None:
            try:
                neighbourhood_col = (
                    "NEIGHBOURHOOD_158" if "NEIGHBOURHOOD_158" in data.columns else DataColumn.NEIGHBOURHOOD.value
                )
                neighbourhood_counts = analyze_top_neighbourhoods_by_collision_count(
                    data,
                    neighbourhood_col=neighbourhood_col,
                    collision_id_col="OBJECTID",
                    top_n=10,
                    exclude_placeholders=True
                )

                fig = px.bar(
                    neighbourhood_counts,
                    x="Collision_Count",
                    y="Neighbourhood",
                    orientation='h',
                    title="Top 10 Neighbourhoods by Collision Count",
                    labels={'Collision_Count': 'Collision Count', 'Neighbourhood': 'Neighbourhood'},
                    color_discrete_sequence=[CHART_COLORS[3]]
                )
                fig.update_layout(height=CHART_CONFIG["height"])
                st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                logger.error(f"Error generating neighbourhood chart: {str(e)}")
                st.error("Unable to generate top neighbourhoods chart")
        elif DataColumn.NEIGHBOURHOOD.value in data.columns:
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
        else:
            st.info("Neighbourhood data not available for location analysis")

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
        else:
            st.info("District data not available for location analysis")


@safe_dataframe_operation
def display_severity_charts(data: pd.DataFrame) -> None:
    """Display charts showing collision severity patterns."""

    # Severity distribution
    if severity_distribution is not None:
        try:
            severity_df = severity_distribution(data, plot=False)
            col1, col2 = st.columns(2)

            with col1:
                fig = px.bar(
                    severity_df,
                    x="severity",
                    y="count",
                    title="Collision Severity Distribution",
                    color="severity",
                    color_discrete_map=SEVERITY_COLORS
                )
                fig.update_layout(height=CHART_CONFIG["height"])
                st.plotly_chart(fig, use_container_width=True)

            with col2:
                if fatal_hotspots_by_neighbourhood is not None:
                    try:
                        hotspots = fatal_hotspots_by_neighbourhood(data, plot=False, use_rate=True)
                        top_hotspots = hotspots.head(10)
                        fig = px.bar(
                            top_hotspots,
                            x="fatal_rate",
                            y="NEIGHBOURHOOD_158",
                            orientation='h',
                            title="Top Neighbourhoods by Fatal Collision Rate",
                            labels={"fatal_rate": "Fatal Collision Rate", "NEIGHBOURHOOD_158": "Neighbourhood"},
                            color_discrete_sequence=[CHART_COLORS[2]]
                        )
                        fig.update_layout(height=CHART_CONFIG["height"])
                        st.plotly_chart(fig, use_container_width=True)
                    except Exception as e:
                        logger.error(f"Error generating fatal hotspots chart: {str(e)}")
                        st.error("Unable to generate fatal hotspots chart")
                else:
                    st.info("Fatal hotspots analysis not available")

        except Exception as e:
            logger.error(f"Error generating severity distribution chart: {str(e)}")
            st.error("Unable to generate severity distribution chart")

    else:
        st.info("Severity analysis not available - missing severity_analysis module")

    # Severity by pedestrian involvement (optional)
    if severity_by_pedestrian is not None:
        try:
            ped_severity = severity_by_pedestrian(data, plot=False)
            if not ped_severity.empty:
                fig = px.bar(
                    ped_severity,
                    x="SEVERITY",
                    y="count",
                    color="PEDESTRIAN",
                    barmode="group",
                    title="Severity vs Pedestrian Involvement",
                    labels={"count": "Collision Count"}
                )
                fig.update_layout(height=CHART_CONFIG["height"])
                st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            logger.error(f"Error generating severity vs pedestrian chart: {str(e)}")
            st.error("Unable to generate severity vs pedestrian involvement chart")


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

def get_severity_chart_insight(data) -> str:
    """
    Generate a short insight for severity distribution.
    """
    if data is None or data.empty:
        return ""

    severity_col = None
    for col in ["SEVERITY", "severity", "ACCLASS"]:
        if col in data.columns:
            severity_col = col
            break

    if severity_col is None:
        return ""

    counts = (
        data[severity_col]
        .dropna()
        .astype(str)
        .str.upper()
        .value_counts()
    )

    if counts.empty:
        return ""

    top_category = counts.idxmax()
    top_count = counts.iloc[0]
    total = counts.sum()
    top_pct = (top_count / total) * 100

    if len(counts) > 1:
        second_category = counts.index[1]
        second_count = counts.iloc[1]
        second_pct = (second_count / total) * 100
        return (
            f"📊 **{top_category.title()}** collisions are the dominant outcome, "
            f"representing **{top_pct:.1f}%** of severity-coded records, well above "
            f"**{second_category.title()}** at **{second_pct:.1f}%**."
        )

    return (
        f"📊 **{top_category.title()}** accounts for **{top_pct:.1f}%** of the severity-coded records in the current filtered selection."
    )

def get_time_pattern_insight(data) -> str:
    """
    Generate a short insight for hour-based collision patterns.
    """
    if data is None or data.empty:
        return ""

    hour_col = None
    for col in ["OCC_HOUR", "occ_hour", "Hour"]:
        if col in data.columns:
            hour_col = col
            break

    if hour_col is None:
        return ""

    valid_hours = data[hour_col].dropna()
    if valid_hours.empty:
        return ""

    hour_counts = valid_hours.value_counts().sort_values(ascending=False)
    peak_hour = hour_counts.index[0]
    peak_count = hour_counts.iloc[0]
    total = hour_counts.sum()
    peak_pct = (peak_count / total) * 100

    return (
        f"⏰ Collision activity peaks at **{int(peak_hour)}:00**, which accounts for **{peak_pct:.1f}%** of hour-coded incidents in the current selection."
    )

def get_location_chart_insight(data) -> str:
    """
    Generate a short insight for neighbourhood concentration.
    """
    if data is None or data.empty:
        return ""

    neighbourhood_col = None
    for col in ["NEIGHBOURHOOD_158", "Neighbourhood", "neighbourhood"]:
        if col in data.columns:
            neighbourhood_col = col
            break

    if neighbourhood_col is None:
        return ""

    counts = data[neighbourhood_col].dropna().astype(str).value_counts()
    if counts.empty:
        return ""

    top_area = counts.index[0]
    top_count = counts.iloc[0]
    total = counts.sum()
    top_pct = (top_count / total) * 100

    return (
        f"📍 **{top_area}** is currently the most affected neighbourhood in the filtered dataset, accounting for **{top_pct:.1f}%** of neighbourhood-coded collisions."
    )

def get_overview_chart_insight(data) -> str:
    """
    Generate a short high-level insight for overview charts.
    """
    if data is None or data.empty:
        return ""

    total = len(data)

    neighbourhood_col = None
    for col in ["NEIGHBOURHOOD_158", "Neighbourhood", "neighbourhood"]:
        if col in data.columns:
            neighbourhood_col = col
            break

    if neighbourhood_col:
        unique_areas = data[neighbourhood_col].dropna().nunique()
        return (
            f"🚗 The dashboard currently summarizes **{total:,} collision records** across **{unique_areas:,} neighbourhoods**, reinforcing the city-wide scale of the issue."
        )

    return f"🚗 The dashboard currently summarizes **{total:,} collision records**, highlighting the scale of the collision burden in Toronto."

def get_chart_insight_by_analysis(analysis_key: str, data) -> str:
    """
    Return the appropriate insight text for the current analysis view.
    """
    if analysis_key == "overview":
        return get_overview_chart_insight(data)
    if analysis_key == "time_patterns":
        return get_time_pattern_insight(data)
    if analysis_key == "location_analysis":
        return get_location_chart_insight(data)
    if analysis_key == "severity_analysis":
        return get_severity_chart_insight(data)
    return ""