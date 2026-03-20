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
        "start": "2014-01-01",
        "end": "2025-12-31"
    },
    "required_columns": [
        "DATE", "HOUR", "NEIGHBOURHOOD", "LATITUDE", "LONGITUDE",
        "INJURY_COLLISIONS", "FATAL_COLLISIONS", "PD_COLLISIONS"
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
    "date_range_default": ("2014-01-01", "2025-12-31"),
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

# Storytelling Content
STORYTELLING_CONTENT = {
    "overview": {
        "hero_title": "🚨 How serious is Toronto’s traffic collision problem?",
        "hero_description": (
            "Start with the big picture. This overview summarizes the scale of collisions, "
            "the proportion involving injuries or fatalities, and the breadth of neighbourhood impact."
        ),
        "metrics_title": "Collision overview at a glance",
        "metrics_description": (
            "These core indicators establish the overall magnitude of the problem before moving into deeper analysis."
        ),
        "charts_title": "What overall patterns stand out?",
        "charts_description": (
            "Use these visual summaries to identify broad traffic collision patterns across time, place, and road-user involvement."
        ),
        "insight": (
            "Toronto’s collision data suggests a persistent city-wide safety issue, with impacts distributed across many neighbourhoods and road users."
        ),
    },
    "time_patterns": {
        "hero_title": "⏰ When are collisions most likely to happen?",
        "hero_description": (
            "This section focuses on temporal risk. Explore peak hours, daily averages, and monthly trends to understand when collisions are concentrated."
        ),
        "metrics_title": "Time-based risk indicators",
        "metrics_description": (
            "These metrics highlight when collision activity intensifies and help identify high-risk periods."
        ),
        "charts_title": "When does collision risk peak?",
        "charts_description": (
            "Review hourly and monthly patterns to detect rush-hour concentration and seasonal variation."
        ),
        "insight": (
            "Collision activity tends to intensify during commuting periods, suggesting that traffic volume and travel routines play a major role in urban risk."
        ),
    },
    "location_analysis": {
        "hero_title": "📍 Where are collisions most concentrated?",
        "hero_description": (
            "This section reveals the geographic distribution of collisions and highlights neighbourhood-level concentration."
        ),
        "metrics_title": "Location-based safety indicators",
        "metrics_description": (
            "These metrics summarize how widely collisions are distributed and where the highest concentration appears."
        ),
        "charts_title": "Which areas show the greatest safety pressure?",
        "charts_description": (
            "Use these charts to compare neighbourhood concentration and identify possible high-risk locations."
        ),
        "insight": (
            "A relatively small group of neighbourhoods appears to absorb a disproportionate share of total collisions, making location-based prevention especially important."
        ),
    },
    "severity_analysis": {
        "hero_title": "⚠️ How severe are Toronto’s collisions?",
        "hero_description": (
            "This section examines the consequences of collisions, including injury and fatality patterns."
        ),
        "metrics_title": "Severity impact indicators",
        "metrics_description": (
            "These indicators show how often collisions lead to harmful outcomes and where severity may be concentrated."
        ),
        "charts_title": "How do outcomes differ across collisions?",
        "charts_description": (
            "Review severity distributions and fatality-related patterns to understand the human impact behind the counts."
        ),
        "insight": (
            "Although many collisions may be non-fatal, injury and fatality patterns reveal that the public safety impact is still substantial and unevenly distributed."
        ),
    },
}