"""
Dashboard constants and enumerations.

Centralized constants for consistent usage across the dashboard.
"""

from enum import Enum
from typing import List, Dict, Any


class AnalysisType(Enum):
    """Enumeration of available analysis types."""
    OVERVIEW = "overview"
    TIME_PATTERNS = "time_patterns"
    LOCATION_ANALYSIS = "location_analysis"
    SEVERITY_ANALYSIS = "severity_analysis"


class DataColumn(Enum):
    """Enumeration of standard data columns."""
    DATE = "DATE"
    TIME = "TIME"
    HOUR = "HOUR"
    STREET1 = "STREET1"
    STREET2 = "STREET2"
    DISTRICT = "DISTRICT"
    NEIGHBOURHOOD = "NEIGHBOURHOOD"
    LATITUDE = "LATITUDE"
    LONGITUDE = "LONGITUDE"
    INJURY_COLLISIONS = "INJURY_COLLISIONS"
    FATAL_COLLISIONS = "FATAL_COLLISIONS"
    PD_COLLISIONS = "PD_COLLISIONS"
    VEHICLE_1_TYPE = "VEHICLE_1_TYPE"
    VEHICLE_2_TYPE = "VEHICLE_2_TYPE"
    COLLISION_TYPE = "COLLISION_TYPE"


class SeverityLevel(Enum):
    """Enumeration of collision severity levels."""
    NON_INJURY = "Non-Injury"
    INJURY = "Injury"
    FATAL = "Fatal"


class VehicleType(Enum):
    """Enumeration of vehicle types."""
    AUTOMOBILE = "Automobile"
    TRUCK = "Truck"
    MOTORCYCLE = "Motorcycle"
    BICYCLE = "Bicycle"
    PEDESTRIAN = "Pedestrian"
    CYCLIST = "Cyclist"


class CollisionType(Enum):
    """Enumeration of collision types."""
    REAR_END = "REAR END"
    ANGLE = "ANGLE"
    SIDESWIPE = "SIDESWIPE"
    TURNING_MOVEMENT = "TURNING MOVEMENT"
    PEDESTRIAN = "PEDESTRIAN"


# Time-related constants
HOURS_IN_DAY = 24
DAYS_IN_WEEK = 7
MONTHS_IN_YEAR = 12

# Chart constants
DEFAULT_CHART_HEIGHT = 400
MAX_PREVIEW_ROWS = 100

# Data quality thresholds
DATA_COMPLETENESS_THRESHOLD = 0.8  # 80% completeness required
MIN_SAMPLE_SIZE = 100

# Session state keys
SESSION_KEYS = {
    "collision_data": "collision_data",
    "filtered_data": "filtered_data",
    "analysis_results": "analysis_results",
    "last_analysis_type": "last_analysis_type",
    "data_summary": "data_summary"
}

# CSS class names
CSS_CLASSES = {
    "main_header": "main-header",
    "metric_card": "metric-card",
    "chart_container": "chart-container",
    "sidebar_header": "sidebar-header",
    "data_preview": "data-preview"
}

# File extensions
EXPORT_FORMATS = {
    "csv": ".csv",
    "json": ".json",
    "excel": ".xlsx",
    "parquet": ".parquet"
}

# Default chart colors (Plotly compatible)
CHART_COLORS = [
    '#1f77b4',  # blue
    '#ff7f0e',  # orange
    '#2ca02c',  # green
    '#d62728',  # red
    '#9467bd',  # purple
    '#8c564b',  # brown
    '#e377c2',  # pink
    '#7f7f7f',  # gray
    '#bcbd22',  # olive
    '#17becf'   # cyan
]

# Severity color mapping
SEVERITY_COLORS = {
    SeverityLevel.NON_INJURY.value: '#2ca02c',  # green
    SeverityLevel.INJURY.value: '#ff7f0e',      # orange
    SeverityLevel.FATAL.value: '#d62728'       # red
}

# Time period mappings
TIME_PERIODS = {
    "early_morning": (0, 6),
    "morning": (6, 12),
    "afternoon": (12, 18),
    "evening": (18, 24)
}

TIME_PERIOD_LABELS = {
    "early_morning": "Early Morning (12AM-6AM)",
    "morning": "Morning (6AM-12PM)",
    "afternoon": "Afternoon (12PM-6PM)",
    "evening": "Evening (6PM-12AM)"
}