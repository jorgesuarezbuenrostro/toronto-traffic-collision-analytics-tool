"""
Dashboard components package.

This package contains individual dashboard components that can be
imported and used independently or as part of the main dashboard.

Components:
- data_loader.py: Data loading and filtering utilities
- metrics.py: Key performance indicators and metrics display
- charts.py: Interactive chart generation
"""

from .data_loader import (
    load_collision_data, get_data_summary, filter_data_by_date_range,
    apply_advanced_filters
)

from .metrics import (
    display_key_metrics, display_severity_metrics, display_time_metrics,
    display_data_quality_metrics, display_location_metrics
)

from .charts import (
    display_collision_charts, display_overview_charts, display_time_pattern_charts,
    create_collision_heatmap
)

__all__ = [
    # Data loader functions
    "load_collision_data", "get_data_summary", "filter_data_by_date_range",
    "apply_advanced_filters",

    # Metrics functions
    "display_key_metrics", "display_severity_metrics", "display_time_metrics",
    "display_data_quality_metrics", "display_location_metrics",

    # Charts functions
    "display_collision_charts", "display_overview_charts", "display_time_pattern_charts",
    "create_collision_heatmap"
]