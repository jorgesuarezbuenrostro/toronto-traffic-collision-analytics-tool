"""
Toronto Traffic Collision Analytics Dashboard

A Streamlit-based dashboard for analyzing traffic collision patterns in Toronto.
This dashboard provides interactive visualizations and insights into collision data.

Usage:
    streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import sys
import os

# Add src to path for imports
sys.path.append(str(Path(__file__).parent))

# Import dashboard components
from dashboard.components.metrics import display_key_metrics
from dashboard.components.charts import display_collision_charts
from dashboard.components.data_loader import load_collision_data

# Page configuration
st.set_page_config(
    page_title="Toronto Traffic Collision Analytics",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .chart-container {
        background-color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)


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
        if st.button("Load Collision Data", type="primary"):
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
            help="Choose the type of analysis to display"
        )

        # Date range filter (placeholder)
        st.subheader("Filters")
        date_range = st.date_input(
            "Date Range",
            value=(pd.Timestamp('2020-01-01'), pd.Timestamp('2024-12-31')),
            help="Select date range for analysis"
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