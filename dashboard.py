"""
Toronto Traffic Collision Analytics Dashboard

A Streamlit-based dashboard for analyzing traffic collision patterns in Toronto.
This dashboard provides interactive visualizations and insights into collision data.

Usage:
    streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
from pathlib import Path
import sys

# Add src to path for imports
sys.path.append(str(Path(__file__).parent))

# Import organized dashboard components
from dashboard.config import DASHBOARD_CONFIG
from dashboard.layouts import (
    render_header, render_sidebar, render_data_preview,
    render_empty_state, render_success_message, render_error_message
)
from dashboard.components.data_loader import (
    load_collision_data, filter_data_by_date_range, apply_advanced_filters
)
from dashboard.components.metrics import (
    display_key_metrics, display_data_quality_metrics,
    display_severity_metrics, display_time_metrics, display_location_metrics
)
from dashboard.components.charts import display_collision_charts
from dashboard.utils import (
    get_session_data, set_session_data, setup_logging,
    export_dataframe, get_analysis_summary
)
from dashboard.constants import SESSION_KEYS

# Set up logging
logger = setup_logging()

# Page configuration
st.set_page_config(
    page_title=DASHBOARD_CONFIG["title"],
    page_icon=DASHBOARD_CONFIG["icon"],
    layout=DASHBOARD_CONFIG["layout"],
    initial_sidebar_state=DASHBOARD_CONFIG["sidebar_state"]
)

# Custom CSS styling
st.markdown(f"""
<style>
    .main-header {{
        font-size: 2.5rem;
        font-weight: bold;
        color: {DASHBOARD_CONFIG["theme"]["primary_color"]};
        text-align: center;
        margin-bottom: 2rem;
    }}
    .metric-card {{
        background-color: {DASHBOARD_CONFIG["theme"]["background_color"]};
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
</style>
""", unsafe_allow_html=True)


def main():
    """Main dashboard function with organized layout and error handling."""
    try:
        # Render header
        render_header()

        st.markdown("""
        Welcome to the Toronto Traffic Collision Analytics Dashboard.
        This tool provides insights into traffic collision patterns to help improve road safety.
        """)

        # Render sidebar and get controls
        sidebar_controls = render_sidebar()

        # Handle data loading
        if sidebar_controls.get("load_data", False):
            with st.spinner("Loading collision data..."):
                data = load_collision_data()
                if data is not None:
                    set_session_data(SESSION_KEYS["collision_data"], data)
                    render_success_message(f"✅ Loaded {len(data):,} collision records")
                    logger.info(f"Successfully loaded {len(data)} collision records")
                else:
                    render_error_message("❌ Failed to load collision data")
                    logger.error("Failed to load collision data")

        # Get current data
        data = get_session_data(SESSION_KEYS["collision_data"])

        # Handle data filtering
        if data is not None and sidebar_controls.get("date_range"):
            start_date, end_date = sidebar_controls["date_range"]
            data = filter_data_by_date_range(data, str(start_date), str(end_date))
            set_session_data(SESSION_KEYS["filtered_data"], data)

            # Apply advanced filters if provided
            advanced_filters = sidebar_controls.get("advanced_filters", {})
            if advanced_filters:
                data = apply_advanced_filters(data, advanced_filters)
                set_session_data(SESSION_KEYS["filtered_data"], data)

        # Handle data export
        if sidebar_controls.get("export_data", False) and data is not None:
            export_format = sidebar_controls.get("export_format", "csv")
            exported_file = export_dataframe(data, export_format)
            if exported_file:
                render_success_message(f"✅ Data exported to {exported_file}")
                logger.info(f"Data exported to {exported_file}")
            else:
                render_error_message("❌ Failed to export data")

        # Main content area
        if data is None or data.empty:
            # Welcome screen when no data is loaded
            render_empty_state(
                message="👆 Please load collision data from the sidebar to begin analysis",
                action_text="Load Sample Data",
                action_function=lambda: handle_load_sample_data()
            )

            # Show feature overview
            st.markdown("""
            ### 🚀 Features:
            - **Time Pattern Analysis**: Identify peak collision hours and days
            - **Location Insights**: Discover high-risk neighborhoods
            - **Severity Analysis**: Understand collision outcomes and trends
            - **Interactive Charts**: Explore data with dynamic visualizations
            - **Data Quality Metrics**: Monitor data completeness and integrity
            - **Export Capabilities**: Download filtered data in multiple formats
            """)

        else:
            # Data is loaded, show analysis
            analysis_type = sidebar_controls.get("analysis_type", "Overview")

            # Key metrics section
            st.header("📈 Key Metrics")
            display_key_metrics(data)

            # Analysis-specific metrics
            analysis_key = sidebar_controls.get("analysis_key", "overview")
            if analysis_key == "severity_analysis":
                display_severity_metrics(data)
            elif analysis_key == "time_patterns":
                display_time_metrics(data)
            elif analysis_key == "location_analysis":
                display_location_metrics(data)

            # Charts section
            st.header("📊 Analysis Charts")
            display_collision_charts(data, analysis_type)

            # Data quality section
            with st.expander("🔍 Data Quality & Summary"):
                col1, col2 = st.columns(2)
                with col1:
                    display_data_quality_metrics(data)
                with col2:
                    # Analysis summary
                    summary = get_analysis_summary(analysis_key, data)
                    st.subheader("Analysis Summary")
                    st.json(summary)

            # Data preview
            render_data_preview(data, title="Data Preview")

    except Exception as e:
        logger.error(f"Dashboard error: {str(e)}")
        render_error_message(f"An error occurred: {str(e)}")
        st.error("Please refresh the page and try again.")


def handle_load_sample_data():
    """Handle loading sample data when no data is available."""
    try:
        with st.spinner("Loading sample data..."):
            data = load_collision_data()
            if data is not None:
                set_session_data(SESSION_KEYS["collision_data"], data)
                render_success_message(f"✅ Loaded {len(data):,} sample collision records")
                st.rerun()
    except Exception as e:
        render_error_message(f"Failed to load sample data: {str(e)}")


if __name__ == "__main__":
    main()


def main():
    """Main dashboard function."""

    # Header
    st.markdown('<h1 class="main-header">🚗 Toronto Traffic Collision Analytics</h1>', unsafe_allow_html=True)

    st.markdown("""
    Welcome to the Toronto Traffic Collision Analytics Dashboard.
    This tool provides insights into traffic collision patterns to help improve road safety.
    """)

    # Sidebar
    with st.sidebar:
        st.header("📊 Dashboard Controls")

        # Data loading section
        st.subheader("Data Loading")
        if st.button("Load Collision Data", type="primary", key="main_load_data_button"):
            with st.spinner("Loading data..."):
                data = load_collision_data()
                if data is not None:
                    st.session_state['collision_data'] = data
                    st.success(f"✅ Loaded {len(data):,} collision records")
                else:
                    st.error("❌ Failed to load data")

        # Analysis options
        st.subheader("Analysis Options")
        analysis_type = st.selectbox(
            "Select Analysis",
            ["Overview", "Time Patterns", "Location Analysis", "Severity Analysis"],
            help="Choose the type of analysis to display",
            key="main_analysis_selector"
        )

        # Date range filter (placeholder)
        st.subheader("Filters")
        date_range = st.date_input(
            "Date Range",
            value=(pd.Timestamp('2020-01-01'), pd.Timestamp('2024-12-31')),
            help="Select date range for analysis",
            key="main_date_range_filter"
        )

    # Main content area
    if 'collision_data' not in st.session_state:
        # Welcome screen when no data is loaded
        col1, col2, col3 = st.columns([1, 2, 1])

        with col2:
            st.info("👆 Please load collision data from the sidebar to begin analysis")
            st.markdown("""
            ### Features:
            - **Time Pattern Analysis**: Identify peak collision hours and days
            - **Location Insights**: Discover high-risk neighborhoods
            - **Severity Analysis**: Understand collision outcomes
            - **Interactive Charts**: Explore data with dynamic visualizations
            """)

    else:
        # Data is loaded, show analysis
        data = st.session_state['collision_data']

        # Key metrics section
        st.header("📈 Key Metrics")
        display_key_metrics(data)

        # Charts section
        st.header("📊 Analysis Charts")
        display_collision_charts(data, analysis_type)

        # Data preview
        with st.expander("🔍 Data Preview"):
            st.dataframe(data.head(100), use_container_width=True)


if __name__ == "__main__":
    main()