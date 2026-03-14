"""
Dashboard configuration settings.

Centralized configuration for the Toronto Traffic Collision Analytics Dashboard.
"""

from typing import Dict, List, Tuple
import streamlit as st


# Dashboard Configuration
DASHBOARD_CONFIG = {
    "title": "Toronto Traffic Collision Analytics",
    "icon": "🚗",
    "layout": "wide",
    "sidebar_state": "expanded",
    "theme": {
        "primary_color": "#1f77b4",
        "background_color": "#f0f2f6",
        "secondary_background_color": "#ffffff",
    }
}

# Analysis Types Configuration
ANALYSIS_TYPES = {
    "overview": {
        "name": "Overview",
        "description": "General collision patterns and distributions",
        "icon": "📊"
    },
    "time_patterns": {
        "name": "Time Patterns",
        "description": "Temporal analysis of collision occurrences",
        "icon": "⏰"
    },
    "location_analysis": {
        "name": "Location Analysis",
        "description": "Geographic patterns and high-risk areas",
        "icon": "📍"
    },
    "severity_analysis": {
        "name": "Severity Analysis",
        "description": "Collision outcomes and severity patterns",
        "icon": "⚠️"
    }
}

# Data Configuration
DATA_CONFIG = {
    "sample_size": 1000,
    "date_range": {
        "start": "2020-01-01",
        "end": "2024-12-31"
    },
    "required_columns": [
        "DATE", "TIME", "HOUR", "STREET1", "STREET2",
        "DISTRICT", "NEIGHBOURHOOD", "LATITUDE", "LONGITUDE",
        "INJURY_COLLISIONS", "FATAL_COLLISIONS", "PD_COLLISIONS",
        "VEHICLE_1_TYPE", "VEHICLE_2_TYPE", "COLLISION_TYPE"
    ]
}

# Chart Configuration
CHART_CONFIG = {
    "height": 400,
    "width": None,  # Use container width
    "colors": {
        "primary": "#1f77b4",
        "secondary": "#ff7f0e",
        "tertiary": "#2ca02c",
        "quaternary": "#d62728",
        "background": "#f0f2f6"
    },
    "fonts": {
        "title_size": 16,
        "label_size": 12,
        "tick_size": 10
    }
}

# Metric Configuration
METRIC_CONFIG = {
    "card_colors": {
        "total_collisions": "#1f77b4",
        "injury_collisions": "#ff7f0e",
        "fatal_collisions": "#d62728",
        "peak_hour": "#2ca02c",
        "daily_average": "#9467bd",
        "injury_rate": "#8c564b",
        "fatality_rate": "#e377c2"
    },
    "thresholds": {
        "high_collision_rate": 50,  # collisions per day
        "high_injury_rate": 0.3,    # 30% of collisions
        "high_fatality_rate": 0.01  # 1% of collisions
    }
}

# Filter Configuration
FILTER_CONFIG = {
    "date_range_default": ("2020-01-01", "2024-12-31"),
    "max_preview_rows": 100,
    "export_formats": ["csv", "json", "xlsx"]
}

# Error Messages
ERROR_MESSAGES = {
    "data_load_failed": "Failed to load collision data. Please check your data source.",
    "no_data": "No collision data available. Please load data first.",
    "invalid_analysis_type": "Invalid analysis type selected.",
    "chart_generation_failed": "Failed to generate chart. Please check your data.",
    "export_failed": "Failed to export data. Please try again."
}

# Success Messages
SUCCESS_MESSAGES = {
    "data_loaded": "✅ Collision data loaded successfully",
    "analysis_complete": "✅ Analysis completed successfully",
    "export_complete": "✅ Data exported successfully"
}

# Logging Configuration
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": "dashboard.log"
}