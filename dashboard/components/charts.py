"""
Charts component for the dashboard.

Generates interactive charts and visualizations for collision data analysis.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Optional
from pathlib import Path
import sys

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent))

from ..utils import safe_dataframe_operation, setup_logging, _get_date_column, _get_neighbourhood_column, _get_lat_lon_columns, _get_hour_column_for_display
from ..config import CHART_CONFIG
from ..constants import AnalysisType, CHART_COLORS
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

# --------------------------------------------------
# Public chart router
# --------------------------------------------------
def display_collision_charts(data: pd.DataFrame, analysis_type: str) -> None:
    """
    Display charts based on the selected analysis type.

    Parameters
    ----------
    data : pd.DataFrame
        Collision data DataFrame.
    analysis_type : str
        Type of analysis to display.
    """
    if data is None or data.empty:
        st.warning("No data available to display charts")
        return

    analysis_key_map = {
        "Overview": AnalysisType.OVERVIEW.value,
        "Time Patterns": AnalysisType.TIME_PATTERNS.value,
        "Location Analysis": AnalysisType.LOCATION_ANALYSIS.value,
        "Severity Analysis": AnalysisType.SEVERITY_ANALYSIS.value
    }

    analysis_key = analysis_key_map.get(analysis_type, AnalysisType.OVERVIEW.value)

    chart_functions = {
        AnalysisType.OVERVIEW.value: display_overview_charts,
        AnalysisType.TIME_PATTERNS.value: display_time_pattern_charts,
        AnalysisType.LOCATION_ANALYSIS.value: display_location_charts,
        AnalysisType.SEVERITY_ANALYSIS.value: display_severity_charts
    }

    chart_function = chart_functions.get(analysis_key, display_overview_charts)
    render_chart_section(f"{analysis_type} Charts", chart_function, data)


# --------------------------------------------------
# Overview charts
# --------------------------------------------------
@safe_dataframe_operation
def display_overview_charts(data: pd.DataFrame) -> None:
    """Display overview charts showing general collision patterns."""
    col1, col2 = st.columns(2)

    def count_positive_flags(df: pd.DataFrame, column_name: str) -> int:
        """
        Count positive / involved values in a robust way for indicator-style columns.
        """
        if column_name not in df.columns:
            return 0

        series = df[column_name]

        if pd.api.types.is_bool_dtype(series):
            return int(series.fillna(False).sum())

        normalized = series.astype(str).str.strip().str.upper()

        return int(
            normalized.isin(
                [
                    "1",
                    "TRUE",
                    "YES",
                    "Y",
                    "INVOLVED",
                    "PEDESTRIAN INVOLVED",
                    "CYCLIST INVOLVED",
                    "FATAL",
                    "INJURY",
                    "PROPERTY DAMAGE",
                ]
            ).sum()
        )

    with col1:
        try:
            outcome_candidates = [
                ("Property Damage", "PD_COLLISIONS"),
                ("Injury", "INJURY_COLLISIONS"),
                ("Fatal", "FTR_COLLISIONS"),
                ("Fatal", "FATAL_COLLISIONS"),
            ]

            outcome_counts = {}
            fatal_added = False

            for label, col in outcome_candidates:
                if col in data.columns:
                    if label == "Fatal" and fatal_added:
                        continue

                    count = count_positive_flags(data, col)
                    if count > 0:
                        outcome_counts[label] = count

                    if label == "Fatal":
                        fatal_added = True

            if outcome_counts:
                outcomes_df = (
                    pd.DataFrame(
                        {
                            "Outcome": list(outcome_counts.keys()),
                            "Count": list(outcome_counts.values()),
                        }
                    )
                    .sort_values("Count", ascending=True)
                )

                fig = px.bar(
                    outcomes_df,
                    x="Count",
                    y="Outcome",
                    orientation="h",
                    title="Collision Outcomes Summary",
                    labels={"Count": "Collision Count", "Outcome": "Outcome"},
                    color_discrete_sequence=[CHART_COLORS[0]],
                    text="Count",
                )

                fig.update_traces(textposition="outside")
                fig.update_layout(
                    height=CHART_CONFIG["height"],
                    font=dict(size=CHART_CONFIG["fonts"]["label_size"]),
                    margin=dict(l=20, r=20, t=50, b=20),
                )

                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Collision outcome data not available")
        except Exception as e:
            logger.error(f"Error generating collision outcomes chart: {str(e)}")
            st.error("Unable to generate collision outcomes chart")

    with col2:
        try:
            involvement_candidates = [
                ("Automobile", "AUTOMOBILE"),
                ("Passenger", "PASSENGER"),
                ("Pedestrian", "PEDESTRIAN"),
                ("Bicycle", "BICYCLE"),
                ("Motorcycle", "MOTORCYCLE"),
            ]

            involvement_counts = {}

            for label, col in involvement_candidates:
                if col in data.columns:
                    count = count_positive_flags(data, col)
                    if count > 0:
                        involvement_counts[label] = count

            if involvement_counts:
                involvement_df = (
                    pd.DataFrame(
                        {
                            "Category": list(involvement_counts.keys()),
                            "Count": list(involvement_counts.values()),
                        }
                    )
                    .sort_values("Count", ascending=True)
                )

                fig = px.bar(
                    involvement_df,
                    x="Count",
                    y="Category",
                    orientation="h",
                    title="Road User / Vehicle Involvement",
                    labels={"Count": "Count", "Category": "Category"},
                    color_discrete_sequence=[CHART_COLORS[1]],
                    text="Count",
                )

                fig.update_traces(textposition="outside")
                fig.update_layout(
                    height=CHART_CONFIG["height"],
                    font=dict(size=CHART_CONFIG["fonts"]["label_size"]),
                    margin=dict(l=20, r=20, t=50, b=20),
                )

                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Road user / vehicle involvement data not available")
        except Exception as e:
            logger.error(f"Error generating road user involvement chart: {str(e)}")
            st.error("Unable to generate road user involvement chart")


# --------------------------------------------------
# Time pattern charts
# --------------------------------------------------
@safe_dataframe_operation
def display_time_pattern_charts(data: pd.DataFrame) -> None:
    """Display charts showing temporal patterns in collisions."""

    if analyze_collisions_by_hour is not None:
        try:
            hourly_counts = analyze_collisions_by_hour(data)

            fig = px.bar(
                hourly_counts,
                x="Hour",
                y="Collision_Count",
                title="When does collision risk peak during the day?",
                labels={"Hour": "Hour", "Collision_Count": "Number of Collisions"},
                color_discrete_sequence=[CHART_COLORS[1]]
            )
            fig.update_layout(
                xaxis=dict(tickmode="linear", tick0=0, dtick=1),
                height=CHART_CONFIG["height"]
            )
            st.plotly_chart(fig, use_container_width=True)

        except Exception as e:
            logger.error(f"Error generating hourly chart: {str(e)}")
            st.error("Unable to generate hourly collision chart")
    else:
        st.info("Hourly collision analysis not available")

    date_col = _get_date_column(data)

    if date_col is not None:
        try:
            data_copy = data.copy()
            data_copy[date_col] = pd.to_datetime(data_copy[date_col], errors="coerce")

            data_copy = data_copy.dropna(subset=[date_col])

            data_copy["YEAR"] = data_copy[date_col].dt.year
            data_copy["MONTH"] = data_copy[date_col].dt.month

            year_month_counts = (
                data_copy
                .groupby(["YEAR", "MONTH"])
                .size()
                .reset_index(name="Collision_Count")
            )

            avg_monthly = (
                year_month_counts
                .groupby("MONTH")["Collision_Count"]
                .mean()
                .reset_index()
            )

            fig_avg = px.bar(
                avg_monthly,
                x="MONTH",
                y="Collision_Count",
                title="Which months show higher average collision risk?",
                labels={
                    "MONTH": "Month",
                    "Collision_Count": "Average Collisions"
                },
                color_discrete_sequence=[CHART_COLORS[2]]
            )

            fig_avg.update_layout(height=CHART_CONFIG["height"])
            st.plotly_chart(fig_avg, use_container_width=True)

            data_copy["YEAR_MONTH"] = data_copy[date_col].dt.to_period("M").astype(str)

            monthly_trend = (
                data_copy
                .groupby("YEAR_MONTH")
                .size()
                .reset_index(name="Collision_Count")
            )

            fig_trend = px.line(
                monthly_trend,
                x="YEAR_MONTH",
                y="Collision_Count",
                title="How have collisions evolved over time?",
                labels={
                    "YEAR_MONTH": "Year-Month",
                    "Collision_Count": "Number of Collisions"
                },
                color_discrete_sequence=[CHART_COLORS[0]]
            )

            fig_trend.update_layout(height=CHART_CONFIG["height"])
            st.plotly_chart(fig_trend, use_container_width=True)

            st.info(
                "📈 Average monthly patterns highlight seasonal risk, while the time series reveals how collision volumes evolve over time."
            )

        except Exception as e:
            logger.error(f"Error generating monthly charts: {str(e)}")
            st.error("Unable to generate monthly collision charts")

# --------------------------------------------------
# Location charts
# --------------------------------------------------
@safe_dataframe_operation
def display_location_charts(data: pd.DataFrame) -> None:
    """Display charts showing location-based collision patterns."""
    col1, col2 = st.columns(2)
    primary_color = CHART_COLORS[3]

    with col1:
        if analyze_top_neighbourhoods_by_collision_count is not None:
            try:
                neighbourhood_counts = analyze_top_neighbourhoods_by_collision_count(
                    data,
                    top_n=10
                )

                neighbourhood_counts = neighbourhood_counts.sort_values(
                    by="Collision_Count",
                    ascending=True
                )

                fig = px.bar(
                    neighbourhood_counts,
                    x="Collision_Count",
                    y="Neighbourhood",
                    orientation="h",
                    title="Top 10 Neighbourhoods by Collision Count",
                    labels={
                        "Collision_Count": "Collision Count",
                        "Neighbourhood": "Neighbourhood"
                    },
                    color_discrete_sequence=[primary_color]
                )

                fig.update_layout(height=CHART_CONFIG["height"])

                st.plotly_chart(fig, use_container_width=True)

            except Exception as e:
                logger.error(f"Error generating neighbourhood chart: {str(e)}")
                st.error("Unable to generate top neighbourhoods chart")
        else:
            st.info("Neighbourhood analysis not available")

    with col2:
        neighbourhood_col = _get_neighbourhood_column(data)

        if neighbourhood_col is not None:
            try:
                cleaned_neighbourhoods = (
                    data[neighbourhood_col]
                    .dropna()
                    .astype(str)
                    .str.strip()
                )

                cleaned_neighbourhoods = cleaned_neighbourhoods[cleaned_neighbourhoods != ""]

                total_valid_neighbourhood_collisions = len(cleaned_neighbourhoods)

                if total_valid_neighbourhood_collisions == 0:
                    st.info("No valid neighbourhood records available for cumulative analysis")
                    return

                neighbourhood_counts = (
                    cleaned_neighbourhoods
                    .value_counts()
                    .head(8)
                    .reset_index()
                )

                neighbourhood_counts.columns = ["Neighbourhood", "Collision_Count"]

                neighbourhood_counts = neighbourhood_counts.sort_values(
                    by="Collision_Count",
                    ascending=False
                ).reset_index(drop=True)

                neighbourhood_counts["Share_Pct"] = (
                    neighbourhood_counts["Collision_Count"]
                    / total_valid_neighbourhood_collisions
                ) * 100

                neighbourhood_counts["Cumulative_Share_Pct"] = (
                    neighbourhood_counts["Share_Pct"].cumsum()
                )

                fig = px.line(
                    neighbourhood_counts,
                    x="Neighbourhood",
                    y="Cumulative_Share_Pct",
                    title="Cumulative Share of Total Collisions by Top Neighbourhoods (%)",
                    markers=True,
                    labels={
                        "Neighbourhood": "Neighbourhood",
                        "Cumulative_Share_Pct": "Cumulative Share (%)"
                    }
                )

                fig.update_traces(
                    line=dict(color=primary_color, width=3),
                    marker=dict(color=primary_color, size=8),
                    hovertemplate=(
                        "<b>%{x}</b><br>"
                        "Cumulative Share: %{y:.1f}%<br>"
                        "<extra></extra>"
                    )
                )

                fig.update_layout(
                    height=CHART_CONFIG["height"],
                    yaxis_tickformat=".1f",
                    margin=dict(l=20, r=20, t=60, b=110),
                    xaxis=dict(
                        tickangle=-45,
                        title="Neighbourhood"
                    ),
                    yaxis=dict(
                        title="Cumulative Share (%)"
                    )
                )

                st.plotly_chart(fig, use_container_width=True)

            except Exception as e:
                logger.error(f"Error generating cumulative neighbourhood share chart: {str(e)}")
                st.error("Unable to generate cumulative neighbourhood share chart")
        else:
            st.info("Neighbourhood data not available")
    
    


# --------------------------------------------------
# Severity charts
# --------------------------------------------------
@safe_dataframe_operation
def display_severity_charts(data: pd.DataFrame) -> None:
    """Display charts showing collision severity patterns."""

    if severity_distribution is not None:
        try:
            severity_df = severity_distribution(data)

            col1, col2 = st.columns(2)

            with col1:
                fig = px.bar(
                    severity_df,
                    x="severity",
                    y="count",
                    title="Collision Severity Distribution",
                    color="severity",
                    color_discrete_sequence=CHART_COLORS[:len(severity_df)]
                )
                fig.update_layout(height=CHART_CONFIG["height"])
                st.plotly_chart(fig, use_container_width=True)

            with col2:
                if fatal_hotspots_by_neighbourhood is not None:
                    try:
                        hotspots = fatal_hotspots_by_neighbourhood(data, use_rate=True)
                        top_hotspots = hotspots.head(10)

                        fig = px.bar(
                            top_hotspots,
                            x="fatal_rate",
                            y="NEIGHBOURHOOD_158",
                            orientation="h",
                            title="Top Neighbourhoods by Fatal Collision Rate",
                            labels={
                                "fatal_rate": "Fatal Collision Rate",
                                "NEIGHBOURHOOD_158": "Neighbourhood"
                            },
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
        st.info("Severity analysis not available")

    if severity_by_pedestrian is not None:
        try:
            ped_severity = severity_by_pedestrian(data)

            if not ped_severity.empty:
                ped_severity = ped_severity.copy()
                ped_severity["PEDESTRIAN"] = (
                    ped_severity["PEDESTRIAN"]
                    .astype(str)
                    .replace({
                        "True": "Pedestrian Involved",
                        "False": "No Pedestrian Involved",
                        "YES": "Pedestrian Involved",
                        "NO": "No Pedestrian Involved"
                    })
                )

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


# --------------------------------------------------
# Extra charts
# --------------------------------------------------
@safe_dataframe_operation
def create_collision_heatmap(data: pd.DataFrame) -> Optional[go.Figure]:
    """
    Create a heatmap showing collision density by location.
    """
    lat_col, lon_col = _get_lat_lon_columns(data)

    if lat_col is None or lon_col is None:
        return None

    valid_data = data.dropna(subset=[lat_col, lon_col]).copy()
    valid_data = valid_data[
        (valid_data[lat_col].between(43.5, 44.0)) &
        (valid_data[lon_col].between(-79.6, -79.2))
    ]

    if valid_data.empty:
        return None

    fig = px.density_mapbox(
        valid_data,
        lat=lat_col,
        lon=lon_col,
        radius=10,
        center=dict(lat=43.7, lon=-79.4),
        zoom=10,
        mapbox_style="open-street-map",
        title="Collision Density Heatmap"
    )
    return fig


def display_collision_timeline(data: pd.DataFrame, date_column: Optional[str] = None) -> None:
    """
    Display a timeline chart of collisions over time.
    """
    date_col = date_column or _get_date_column(data)

    if date_col is None or date_col not in data.columns:
        st.warning("No valid date column found in data")
        return

    try:
        working_df = data.copy()
        working_df[date_col] = pd.to_datetime(working_df[date_col], errors="coerce")

        daily_counts = (
            working_df.dropna(subset=[date_col])
            .groupby(working_df[date_col].dt.date)
            .size()
            .reset_index(name="Collisions")
        )
        daily_counts.columns = ["Date", "Collisions"]

        fig = px.line(
            daily_counts,
            x="Date",
            y="Collisions",
            title="Daily Collision Timeline",
            labels={"Collisions": "Number of Collisions"},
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
    """
    if columns is None:
        numeric_cols = data.select_dtypes(include=["int64", "float64", "Int64", "Float64"]).columns.tolist()
        columns = numeric_cols[:10]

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


# --------------------------------------------------
# Insight helpers
# --------------------------------------------------
def get_severity_chart_insight(data: pd.DataFrame) -> str:
    """
    Generate a short insight for severity distribution.
    """
    if data is None or data.empty or severity_distribution is None:
        return ""

    try:
        severity_df = severity_distribution(data)
        if severity_df.empty:
            return ""

        top_row = severity_df.sort_values("count", ascending=False).iloc[0]
        top_category = str(top_row["severity"])
        top_pct = float(top_row["percentage"]) * 100

        if len(severity_df) > 1:
            second_row = severity_df.sort_values("count", ascending=False).iloc[1]
            second_category = str(second_row["severity"])
            second_pct = float(second_row["percentage"]) * 100

            return (
                f"📊 **{top_category.title()}** collisions are the dominant outcome, "
                f"representing **{top_pct:.1f}%** of severity-coded records, ahead of "
                f"**{second_category.title()}** at **{second_pct:.1f}%**."
            )

        return (
            f"📊 **{top_category.title()}** accounts for **{top_pct:.1f}%** "
            f"of the severity-coded records in the current filtered selection."
        )
    except Exception:
        return ""


def get_time_pattern_insight(data: pd.DataFrame) -> str:
    """
    Generate a short insight for hour-based collision patterns.
    """
    if data is None or data.empty or analyze_collisions_by_hour is None:
        return ""

    try:
        hourly_df = analyze_collisions_by_hour(data)
        if hourly_df.empty:
            return ""

        top_row = hourly_df.sort_values(
            by=["Collision_Count", "Hour"],
            ascending=[False, True]
        ).iloc[0]

        peak_hour = int(top_row["Hour"])
        peak_count = int(top_row["Collision_Count"])
        total = int(hourly_df["Collision_Count"].sum())
        peak_pct = (peak_count / total) * 100 if total > 0 else 0.0

        return (
            f"⏰ Collision activity peaks at **{peak_hour:02d}:00**, "
            f"which accounts for **{peak_pct:.1f}%** of hour-coded incidents "
            f"in the current selection."
        )
    except Exception:
        return ""


def get_location_chart_insight(data: pd.DataFrame) -> str:
    """
    Generate a short insight for neighbourhood concentration.
    """
    if data is None or data.empty or analyze_top_neighbourhoods_by_collision_count is None:
        return ""

    try:
        top_df = analyze_top_neighbourhoods_by_collision_count(data, top_n=1)
        if top_df.empty:
            return ""

        top_area = str(top_df.iloc[0]["Neighbourhood"])
        top_count = int(top_df.iloc[0]["Collision_Count"])

        neighbourhood_df = analyze_top_neighbourhoods_by_collision_count(
            data,
            top_n=999999
        )
        total = int(neighbourhood_df["Collision_Count"].sum()) if not neighbourhood_df.empty else 0
        top_pct = (top_count / total) * 100 if total > 0 else 0.0

        return (
            f"📍 **{top_area}** is currently the most affected neighbourhood in the "
            f"filtered dataset, accounting for **{top_pct:.1f}%** of neighbourhood-coded collisions."
        )
    except Exception:
        return ""


def get_overview_chart_insight(data: pd.DataFrame) -> str:
    """
    Generate a short high-level insight for overview charts.
    """
    if data is None or data.empty:
        return ""

    total = len(data)
    neighbourhood_col = _get_neighbourhood_column(data)

    if neighbourhood_col is not None:
        unique_areas = data[neighbourhood_col].dropna().nunique()
        return (
            f"🚗 The dashboard currently summarizes **{total:,} collision records** "
            f"across **{unique_areas:,} neighbourhoods**, reinforcing the city-wide scale of the issue."
        )

    return (
        f"🚗 The dashboard currently summarizes **{total:,} collision records**, "
        f"highlighting the scale of the collision burden in Toronto."
    )


def get_chart_insight_by_analysis(analysis_key: str, data: pd.DataFrame) -> str:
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