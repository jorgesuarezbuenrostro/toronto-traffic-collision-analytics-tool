"""
Dashboard package for Toronto Traffic Collision Analytics.

This package contains modular components for the Streamlit dashboard,
including data loading, metrics display, and chart generation.

Package Structure:
- config.py: Dashboard configuration settings
- constants.py: Constants and enumerations
- utils.py: Utility functions for data processing and formatting
- layouts.py: Reusable layout components
- components/: Individual dashboard components
  - data_loader.py: Data loading and filtering utilities
  - metrics.py: Key performance indicators and metrics display
  - charts.py: Interactive chart generation
- pages/: Additional dashboard pages (extensible)

Usage:
    from dashboard.config import DASHBOARD_CONFIG
    from dashboard.components.metrics import display_key_metrics
    from dashboard.layouts import render_header
"""

__version__ = "1.0.0"

# Expose main configuration
from .config import DASHBOARD_CONFIG, ANALYSIS_TYPES, DATA_CONFIG

# Expose key utilities
from .utils import (
    setup_logging, validate_dataframe, format_number,
    format_percentage, create_sample_data
)

# Expose layout components
from .layouts import (
    render_header, render_sidebar, render_metric_grid,
    render_data_preview, render_empty_state
)

# Expose component functions
from .components.data_loader import load_collision_data, get_data_summary
from .components.metrics import display_key_metrics, display_data_quality_metrics
from .components.charts import display_collision_charts

__all__ = [
    # Configuration
    "DASHBOARD_CONFIG", "ANALYSIS_TYPES", "DATA_CONFIG",

    # Utilities
    "setup_logging", "validate_dataframe", "format_number",
    "format_percentage", "create_sample_data",

    # Layouts
    "render_header", "render_sidebar", "render_metric_grid",
    "render_data_preview", "render_empty_state",

    # Components
    "load_collision_data", "get_data_summary",
    "display_key_metrics", "display_data_quality_metrics",
    "display_collision_charts"
]