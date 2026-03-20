"""
Toronto Traffic Collision Analytics Dashboard

A Streamlit-based dashboard for analyzing traffic collision patterns in Toronto.
This dashboard provides interactive visualizations and insights into collision data.

Usage:
    streamlit run dashboard.py
"""

import streamlit as st
from pathlib import Path
import sys
from typing import List, Optional

# Add src to path for imports
sys.path.append(str(Path(__file__).parent))

# Import organized dashboard components
from dashboard.config import DASHBOARD_CONFIG, STORYTELLING_CONTENT
from dashboard.layouts import (
    render_header,
    render_sidebar,
    render_data_preview,
    render_empty_state,
    render_success_message,
    render_error_message,
    render_story_block,
    render_story_navigation,
    render_chart_insight,
)
from dashboard.components.data_loader import (
    load_collision_data,
    filter_data_by_date_range,
    filter_data_by_year,
    filter_data_by_neighbourhood,
    apply_advanced_filters,
)
from dashboard.components.metrics import (
    display_key_metrics,
    display_data_quality_metrics,
    display_severity_metrics,
    display_time_metrics,
    display_location_metrics,
)
from dashboard.components.charts import display_collision_charts, get_chart_insight_by_analysis
from dashboard.utils import (
    get_session_data,
    set_session_data,
    setup_logging,
    export_dataframe,
    get_analysis_summary,
)
from dashboard.constants import SESSION_KEYS

# Backend analysis functions for overview storytelling
from src.collision_analysis import (
    analyze_collisions_by_hour,
    analyze_top_neighbourhoods_by_collision_count,
)
from src.severity_analysis import severity_distribution

# Set up logging
logger = setup_logging()

# Page configuration
st.set_page_config(
    page_title=DASHBOARD_CONFIG["title"],
    page_icon=DASHBOARD_CONFIG["icon"],
    layout=DASHBOARD_CONFIG["layout"],
    initial_sidebar_state=DASHBOARD_CONFIG["sidebar_state"],
)

# Custom CSS styling
st.markdown(
    f"""
<style>
    .main-header {{
        font-size: 2.5rem;
        font-weight: bold;
        color: {DASHBOARD_CONFIG["theme"]["primary_color"]};
        text-align: center;
        margin-bottom: 1rem;
    }}
    .metric-card {{
        background-color: rgba(255, 255, 255, 0.08);
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid {DASHBOARD_CONFIG["theme"]["primary_color"]};
    }}
    .chart-container {{
        background-color: {DASHBOARD_CONFIG["theme"]["secondary_background_color"]};
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }}
    .section-intro {{
        margin-top: 0.5rem;
        margin-bottom: 1rem;
        color: #c9d1d9;
        font-size: 0.98rem;
    }}
</style>
""",
    unsafe_allow_html=True,
)


def merge_refinement_filters(
    primary_values: Optional[List[str]],
    advanced_values: Optional[List[str]],
) -> List[str]:
    """
    Combine primary and advanced neighbourhood filters.

    Rules:
    - If only one exists, use it.
    - If both exist, use intersection.
    - If neither exists, return empty list.
    """
    primary_set = set(primary_values or [])
    advanced_set = set(advanced_values or [])

    if primary_set and advanced_set:
        return sorted(primary_set.intersection(advanced_set))
    if primary_set:
        return sorted(primary_set)
    if advanced_set:
        return sorted(advanced_set)
    return []


def format_summary_for_display(summary: dict) -> dict:
    """
    Convert analysis summary values to display-safe strings.
    """
    if not isinstance(summary, dict):
        return {}

    cleaned = {}
    for key, value in summary.items():
        if value is None:
            cleaned[key] = "Not available"
        else:
            cleaned[key] = str(value)
    return cleaned


def build_key_findings(data) -> List[str]:
    """
    Generate concise overview findings from the currently filtered dataset.

    These findings are intended for storytelling in the Overview section and
    should rely on the reusable backend analysis layer whenever possible.
    """
    findings = []

    if data is None or data.empty:
        return findings

    total_collisions = len(data)

    # 1) Overall scale
    findings.append(
        f"🚗 The current selection contains **{total_collisions:,} collision records**, indicating a substantial volume of traffic incidents."
    )

    # 2) Geographic spread + most affected neighbourhood
    neighbourhood_col = None
    for col in ["NEIGHBOURHOOD_158", "Neighbourhood", "neighbourhood"]:
        if col in data.columns:
            neighbourhood_col = col
            break

    if neighbourhood_col:
        neighbourhood_count = int(data[neighbourhood_col].dropna().nunique())
        findings.append(
            f"📍 Collisions are distributed across **{neighbourhood_count:,} neighbourhoods**, showing that traffic risk is geographically widespread."
        )

        try:
            top_neighbourhood_df = analyze_top_neighbourhoods_by_collision_count(data, top_n=1)
            if not top_neighbourhood_df.empty:
                top_area = str(top_neighbourhood_df.iloc[0]["Neighbourhood"])
                top_count = int(top_neighbourhood_df.iloc[0]["Collision_Count"])
                findings.append(
                    f"🗺️ **{top_area}** currently records the highest collision count in the filtered dataset, with **{top_count:,} incidents**."
                )
        except Exception:
            pass

    # 3) Peak hour from backend hourly analysis
    try:
        hourly_df = analyze_collisions_by_hour(data)
        if not hourly_df.empty:
            top_hour_row = hourly_df.sort_values(
                by=["Collision_Count", "Hour"],
                ascending=[False, True]
            ).iloc[0]

            peak_hour = int(top_hour_row["Hour"])
            peak_count = int(top_hour_row["Collision_Count"])

            findings.append(
                f"⏰ Collision activity peaks at **{peak_hour:02d}:00**, with **{peak_count:,} collisions** in that hour bucket."
            )
    except Exception:
        pass

    # 4) Severity summary from backend severity analysis
    try:
        severity_df = severity_distribution(data)
        if not severity_df.empty:
            top_severity = severity_df.sort_values("count", ascending=False).iloc[0]
            severity_name = str(top_severity["severity"]).title()
            severity_pct = float(top_severity["percentage"]) * 100

            findings.append(
                f"⚠️ **{severity_name}** is the dominant severity outcome, representing **{severity_pct:.1f}%** of severity-coded records."
            )
    except Exception:
        pass

    return findings[:4]


def render_key_findings(findings: List[str]) -> None:
    """
    Render a compact storytelling section with key findings.
    """
    if not findings:
        return

    st.subheader("🔍 Key Findings")
    st.caption(
        "These highlights summarize the most important patterns visible in the current filtered selection."
    )

    for finding in findings:
        st.markdown(f"- {finding}")


def main():
    """Main dashboard function with organized layout and error handling."""
    try:
        # Render header
        render_header()

        st.markdown(
            """
            Welcome to the Toronto Traffic Collision Analytics Dashboard.  
            Explore collision patterns, severity trends, and neighbourhood-level safety insights across Toronto.
            """
        )

        # Render sidebar and get controls
        sidebar_controls = render_sidebar()

        # Handle data loading
        if sidebar_controls.get("load_data", False):
            with st.spinner("Loading collision data..."):
                data = load_collision_data()
                if data is not None:
                    set_session_data(SESSION_KEYS["collision_data"], data)
                    render_success_message(f"Loaded {len(data):,} collision records")
                    logger.info(f"Successfully loaded {len(data)} collision records")
                else:
                    render_error_message("Failed to load collision data")
                    logger.error("Failed to load collision data")

        # Get current base data from session
        base_data = get_session_data(SESSION_KEYS["collision_data"])
        data = base_data

        # Handle filtering
        if data is not None and not data.empty and sidebar_controls.get("date_range"):
            start_date, end_date = sidebar_controls["date_range"]

            # 1) Date filter
            data = filter_data_by_date_range(data, str(start_date), str(end_date))

            # 2) Year filter
            selected_years = sidebar_controls.get("selected_years", [])
            if selected_years:
                data = filter_data_by_year(data, selected_years)

            # 3) Merge primary + advanced neighbourhood filters
            selected_neighbourhoods = sidebar_controls.get("selected_neighbourhoods", [])

            advanced_filters = sidebar_controls.get("advanced_filters", {}).copy()
            advanced_neighbourhoods = advanced_filters.pop("neighbourhoods", [])

            final_neighbourhoods = merge_refinement_filters(
                primary_values=selected_neighbourhoods,
                advanced_values=advanced_neighbourhoods,
            )

            if (selected_neighbourhoods or advanced_neighbourhoods) and not final_neighbourhoods:
                st.warning(
                    "No neighbourhoods match both the primary and advanced filters. "
                    "Please adjust your selections."
                )

            if final_neighbourhoods:
                data = filter_data_by_neighbourhood(data, final_neighbourhoods)

            # 4) Apply remaining advanced filters
            if advanced_filters:
                data = apply_advanced_filters(data, advanced_filters)

            set_session_data(SESSION_KEYS["filtered_data"], data)

        # Handle data export
        if sidebar_controls.get("export_data", False) and data is not None:
            export_format = sidebar_controls.get("export_format", "csv")
            exported_file = export_dataframe(data, export_format)
            if exported_file:
                render_success_message(f"Data exported to {exported_file}")
                logger.info(f"Data exported to {exported_file}")
            else:
                render_error_message("Failed to export data")

        # Main content area
        if data is None or data.empty:
            render_empty_state(
                message="Please load collision data from the sidebar to begin analysis.",
                action_text="Load Collision Data",
                action_function=handle_load_data,
            )

            st.markdown("### What you can explore")
            st.markdown(
                """
                - **Time Pattern Analysis**: Identify peak collision periods  
                - **Location Insights**: Discover high-risk neighbourhoods  
                - **Severity Analysis**: Understand collision outcomes and trends  
                - **Data Quality Metrics**: Review completeness and integrity  
                - **Export Tools**: Download filtered views in multiple formats  
                """
            )
            return

        # Analysis controls
        sidebar_analysis_type = sidebar_controls.get("analysis_type", "Overview")
        sidebar_analysis_key = sidebar_controls.get("analysis_key", "overview")

        # Main storytelling navigation
        analysis_key = render_story_navigation(sidebar_analysis_key)

        analysis_type_map = {
            "overview": "Overview",
            "time_patterns": "Time Patterns",
            "location_analysis": "Location Analysis",
            "severity_analysis": "Severity Analysis",
        }

        analysis_type = analysis_type_map.get(analysis_key, sidebar_analysis_type)

        # Load storytelling content for selected analysis
        story = STORYTELLING_CONTENT.get(
            analysis_key,
            STORYTELLING_CONTENT["overview"]
        )

        # Hero storytelling block
        render_story_block(
            title=story["hero_title"],
            description=story["hero_description"],
            insight=story.get("insight"),
        )

        # Key findings for overview only
        if analysis_key == "overview":
            findings = build_key_findings(data)
            render_key_findings(findings)

        st.markdown("---")

        # Metrics section
        st.header(story["metrics_title"])
        st.caption(story["metrics_description"])

        # Always show core overview metrics
        display_key_metrics(data)

        # Analysis-specific metrics
        if analysis_key == "severity_analysis":
            display_severity_metrics(data)
        elif analysis_key == "time_patterns":
            display_time_metrics(data)
        elif analysis_key == "location_analysis":
            display_location_metrics(data)

        st.markdown("---")

        # Charts section
        st.header(story["charts_title"])
        st.caption(story["charts_description"])
        display_collision_charts(data, analysis_type)

        chart_insight = get_chart_insight_by_analysis(analysis_key, data)
        render_chart_insight(chart_insight, insight_type="info")

        # Secondary/technical sections
        st.markdown("---")
        st.subheader("🧩 Supporting Technical Details")
        st.caption(
            "The sections below provide additional context for data quality, summary diagnostics, and filtered record inspection."
        )

        with st.expander("📋 Data Quality Checks", expanded=False):
            display_data_quality_metrics(data)

        with st.expander("🛠️ Analysis Diagnostics", expanded=False):
            summary = get_analysis_summary(analysis_key, data)
            st.subheader("Analysis Summary")
            st.json(format_summary_for_display(summary))

        with st.expander("🔎 Filtered Data Preview", expanded=False):
            render_data_preview(data, title="Filtered Data Preview")

    except Exception as e:
        logger.error(f"Dashboard error: {str(e)}")
        render_error_message(f"An error occurred: {str(e)}")
        st.error("Please refresh the page and try again.")


def handle_load_data():
    """Handle loading collision data when no data is available."""
    try:
        with st.spinner("Loading collision data..."):
            data = load_collision_data(use_sample=False)
            if data is not None:
                set_session_data(SESSION_KEYS["collision_data"], data)
                render_success_message(f"Loaded {len(data):,} collision records")
                st.rerun()
    except Exception as e:
        render_error_message(f"Failed to load collision data: {str(e)}")


if __name__ == "__main__":
    main()