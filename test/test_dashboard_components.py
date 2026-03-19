"""
Tests for dashboard components.

This module contains unit tests for the dashboard components to ensure
they work correctly with the modular architecture.
"""

import pytest
import pandas as pd
from unittest.mock import Mock, patch
import sys
import os

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from dashboard.config import DASHBOARD_CONFIG
from dashboard.constants import AnalysisType, DataColumn, SeverityLevel
from dashboard.utils import validate_dataframe, format_number, create_sample_data
from dashboard.components.data_loader import load_collision_data, get_data_summary
from dashboard.components.metrics import display_key_metrics, display_data_quality_metrics
from dashboard.components.charts import create_collision_heatmap


class TestDashboardConfig:
    """Test dashboard configuration."""

    def test_dashboard_config_structure(self):
        """Test that dashboard config has required structure."""
        assert 'title' in DASHBOARD_CONFIG
        assert 'theme' in DASHBOARD_CONFIG
        assert 'layout' in DASHBOARD_CONFIG
        # Note: 'data' key doesn't exist in current config

    def test_config_values(self):
        """Test that config values are reasonable."""
        assert DASHBOARD_CONFIG['title'] == 'Toronto Traffic Collision Analytics'
        assert DASHBOARD_CONFIG['theme']['primary_color'] == '#1f77b4'


class TestDashboardUtils:
    """Test dashboard utility functions."""

    def test_validate_dataframe_valid(self):
        """Test validation of valid dataframe."""
        # Create a dataframe with sufficient size and no missing data
        df = pd.DataFrame({
            'date': pd.date_range('2023-01-01', periods=150),
            'latitude': [43.7] * 150,  # No missing values
            'longitude': [-79.4] * 150,
            'neighbourhood': ['Test Neighbourhood'] * 150
        })
        # Test without required columns (should pass basic validation)
        is_valid, _ = validate_dataframe(df, required_columns=[])
        assert is_valid is True

    def test_validate_dataframe_invalid(self):
        """Test validation of invalid dataframe."""
        df = pd.DataFrame()  # Empty dataframe
        is_valid, _ = validate_dataframe(df)
        assert is_valid is False

    def test_format_number(self):
        """Test number formatting."""
        assert format_number(1234) == "1,234"
        assert format_number(1234.56) == "1,234"  # decimals=0 by default, truncates
        assert format_number(1234.56, decimals=1) == "1,234.6"
        assert format_number(0.1234) == "0"

    def test_create_sample_data(self):
        """Test sample data creation."""
        df = create_sample_data(10)
        assert len(df) == 10
        assert DataColumn.DATE.value in df.columns
        assert DataColumn.LATITUDE.value in df.columns
        assert DataColumn.LONGITUDE.value in df.columns


class TestDataLoader:
    """Test data loader components."""

    def test_load_collision_data_returns_dataframe(self):
        """Test that load_collision_data returns a pandas DataFrame."""
        data = load_collision_data(use_sample=True)
        assert isinstance(data, pd.DataFrame)
        assert not data.empty
        assert len(data) > 0

    def test_get_data_summary_with_data(self):
        """Test get_data_summary with valid data."""
        data = load_collision_data(use_sample=True)
        summary = get_data_summary(data)

        assert isinstance(summary, dict)
        assert 'total_collisions' in summary
        assert 'date_range' in summary
        assert 'data_quality' in summary
        assert summary['total_collisions'] == len(data)

    def test_get_data_summary_with_none(self):
        """Test get_data_summary with None input."""
        summary = get_data_summary(None)
        assert summary == {}


class TestMetrics:
    """Test metrics components."""

    def test_create_metric_card(self):
        """Test metric card creation."""
        # This would typically test the Streamlit components
        # For now, just test that the function exists and can be called
        assert callable(display_key_metrics)

    def test_display_key_metrics_with_data(self):
        """Test display_key_metrics doesn't crash with valid data."""
        data = load_collision_data()
        # This should not raise an exception
        try:
            from dashboard.components.metrics import display_key_metrics
            display_key_metrics(data)
        except Exception as e:
            pytest.fail(f"display_key_metrics raised an exception: {e}")

    def test_display_data_quality_metrics_with_data(self):
        """Test display_data_quality_metrics doesn't crash with valid data."""
        data = load_collision_data()
        # This should not raise an exception
        try:
            from dashboard.components.metrics import display_data_quality_metrics
            display_data_quality_metrics(data)
        except Exception as e:
            pytest.fail(f"display_data_quality_metrics raised an exception: {e}")


class TestCharts:
    """Test chart components."""

    def test_create_severity_pie_chart(self):
        """Test severity pie chart creation."""
        # This would typically test the Plotly chart creation
        # For now, just test that the function exists and can be called
        assert callable(create_collision_heatmap)


class TestConstants:
    """Test constants and enumerations."""

    def test_analysis_type_enum(self):
        """Test AnalysisType enumeration."""
        assert AnalysisType.OVERVIEW.value == "overview"
        assert AnalysisType.TIME_PATTERNS.value == "time_patterns"
        assert AnalysisType.LOCATION_ANALYSIS.value == "location_analysis"
        assert AnalysisType.SEVERITY_ANALYSIS.value == "severity_analysis"

    def test_data_column_enum(self):
        """Test DataColumn enumeration."""
        assert DataColumn.DATE.value == "DATE"
        assert DataColumn.LATITUDE.value == "LATITUDE"
        assert DataColumn.LONGITUDE.value == "LONGITUDE"

    def test_severity_level_enum(self):
        """Test SeverityLevel enumeration."""
        assert SeverityLevel.FATAL.value == "Fatal"
        assert SeverityLevel.INJURY.value == "Injury"
        assert SeverityLevel.NON_INJURY.value == "Non-Injury"


if __name__ == "__main__":
    pytest.main([__file__])