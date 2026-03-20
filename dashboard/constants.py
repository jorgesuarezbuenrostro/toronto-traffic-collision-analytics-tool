"""
Dashboard constants and enumerations.

Centralized constants for consistent usage across the dashboard.
"""

from enum import Enum


class AnalysisType(Enum):
    """Enumeration of available analysis types."""
    OVERVIEW = "overview"
    TIME_PATTERNS = "time_patterns"
    LOCATION_ANALYSIS = "location_analysis"
    SEVERITY_ANALYSIS = "severity_analysis"


class DataColumn(Enum):
    """
    Enumeration of dashboard-facing and backend-relevant data columns.

    The dashboard should prefer the prepared/aliased columns first:
    - Date
    - Hour
    - Neighbourhood
    - Latitude
    - Longitude

    Backend/raw columns are also listed here so shared helpers can still
    resolve data consistently when the alias columns are not present.
    """

    # --------------------------------------------------
    # Dashboard-prepared aliases
    # --------------------------------------------------
    DATE = "Date"
    HOUR = "Hour"
    NEIGHBOURHOOD = "Neighbourhood"
    LATITUDE = "Latitude"
    LONGITUDE = "Longitude"
    YEAR = "Year"
    VALID_COORDINATES = "valid_coordinates"

    # --------------------------------------------------
    # Backend / cleaned pipeline columns
    # --------------------------------------------------
    OCC_DATE = "OCC_DATE"
    OCC_HOUR = "OCC_HOUR"
    OCC_HOUR_STD = "OCC_HOUR_STD"
    NEIGHBOURHOOD_158 = "NEIGHBOURHOOD_158"
    LAT_WGS84 = "LAT_WGS84"
    LONG_WGS84 = "LONG_WGS84"
    HAS_VALID_COORDINATES = "HAS_VALID_COORDINATES"
    SEVERITY = "SEVERITY"
    OBJECTID = "OBJECTID"

    # --------------------------------------------------
    # Collision outcome / participant columns
    # --------------------------------------------------
    INJURY_COLLISIONS = "INJURY_COLLISIONS"
    FTR_COLLISIONS = "FTR_COLLISIONS"
    PD_COLLISIONS = "PD_COLLISIONS"
    FATAL_COLLISIONS = "FATAL_COLLISIONS"   # dashboard compatibility alias
    PEDESTRIAN = "PEDESTRIAN"
    BICYCLE = "BICYCLE"
    AUTOMOBILE = "AUTOMOBILE"
    MOTORCYCLE = "MOTORCYCLE"
    PASSENGER = "PASSENGER"

    # --------------------------------------------------
    # Additional descriptive/raw columns used in charts
    # --------------------------------------------------
    IMPACTYPE = "IMPACTYPE"
    VEHTYPE = "VEHTYPE"
    STREET1 = "STREET1"
    STREET2 = "STREET2"
    DISTRICT = "DISTRICT"
    TIME = "TIME"
    COLLISION_TYPE = "COLLISION_TYPE"
    VEHICLE_1_TYPE = "VEHICLE_1_TYPE"
    VEHICLE_2_TYPE = "VEHICLE_2_TYPE"


class SeverityLevel(Enum):
    """Enumeration of backend collision severity levels."""
    PROPERTY = "PROPERTY"
    INJURY = "INJURY"
    FATAL = "FATAL"


class VehicleType(Enum):
    """Enumeration of common road-user / vehicle categories."""
    AUTOMOBILE = "AUTOMOBILE"
    TRUCK = "TRUCK"
    MOTORCYCLE = "MOTORCYCLE"
    BICYCLE = "BICYCLE"
    PEDESTRIAN = "PEDESTRIAN"
    CYCLIST = "CYCLIST"


class CollisionType(Enum):
    """Enumeration of common collision types."""
    REAR_END = "REAR END"
    ANGLE = "ANGLE"
    SIDESWIPE = "SIDESWIPE"
    TURNING_MOVEMENT = "TURNING MOVEMENT"
    PEDESTRIAN = "PEDESTRIAN"


# --------------------------------------------------
# Preferred column resolution groups
# --------------------------------------------------
DATE_COLUMNS = [
    DataColumn.DATE.value,
    DataColumn.OCC_DATE.value,
]

HOUR_COLUMNS = [
    DataColumn.HOUR.value,
    DataColumn.OCC_HOUR_STD.value,
    DataColumn.OCC_HOUR.value,
]

NEIGHBOURHOOD_COLUMNS = [
    DataColumn.NEIGHBOURHOOD_158.value,
    DataColumn.NEIGHBOURHOOD.value,
]

LATITUDE_COLUMNS = [
    DataColumn.LATITUDE.value,
    DataColumn.LAT_WGS84.value,
]

LONGITUDE_COLUMNS = [
    DataColumn.LONGITUDE.value,
    DataColumn.LONG_WGS84.value,
]

VALID_COORDINATE_COLUMNS = [
    DataColumn.HAS_VALID_COORDINATES.value,
    DataColumn.VALID_COORDINATES.value,
]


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
    "data_summary": "data_summary",
}

# CSS class names
CSS_CLASSES = {
    "main_header": "main-header",
    "metric_card": "metric-card",
    "chart_container": "chart-container",
    "sidebar_header": "sidebar-header",
    "data_preview": "data-preview",
}

# File extensions
EXPORT_FORMATS = {
    "csv": ".csv",
    "json": ".json",
    "excel": ".xlsx",
    "parquet": ".parquet",
}

# Default chart colors (Plotly compatible)
CHART_COLORS = [
    "#1f77b4",  # blue
    "#ff7f0e",  # orange
    "#2ca02c",  # green
    "#d62728",  # red
    "#9467bd",  # purple
    "#8c564b",  # brown
    "#e377c2",  # pink
    "#7f7f7f",  # gray
    "#bcbd22",  # olive
    "#17becf",  # cyan
]

# Severity display labels
SEVERITY_LABELS = {
    SeverityLevel.PROPERTY.value: "Property Damage",
    SeverityLevel.INJURY.value: "Injury",
    SeverityLevel.FATAL.value: "Fatal",
}

# Severity color mapping
SEVERITY_COLORS = {
    SeverityLevel.PROPERTY.value: "#2ca02c",  # green
    SeverityLevel.INJURY.value: "#ff7f0e",    # orange
    SeverityLevel.FATAL.value: "#d62728",     # red
}

# Time period mappings
TIME_PERIODS = {
    "early_morning": (0, 6),
    "morning": (6, 12),
    "afternoon": (12, 18),
    "evening": (18, 24),
}

TIME_PERIOD_LABELS = {
    "early_morning": "Early Morning (12AM-6AM)",
    "morning": "Morning (6AM-12PM)",
    "afternoon": "Afternoon (12PM-6PM)",
    "evening": "Evening (6PM-12AM)",
}