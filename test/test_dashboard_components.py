"""
Tests for dashboard components.
"""

import pytest
import pandas as pd
from dashboard.components.data_loader import load_collision_data, get_data_summary
from dashboard.components.metrics import display_key_metrics, display_data_quality_metrics


class TestDashboardComponents:
    """Test dashboard component functions."""

    def test_load_collision_data_returns_dataframe(self):
        """Test that load_collision_data returns a pandas DataFrame."""
        data = load_collision_data()
        assert isinstance(data, pd.DataFrame)
        assert not data.empty
        assert len(data) > 0

    def test_get_data_summary_with_data(self):
        """Test get_data_summary with valid data."""
        data = load_collision_data()
        summary = get_data_summary(data)

        assert isinstance(summary, dict)
        assert 'total_collisions' in summary
        assert 'unique_neighbourhoods' in summary
        assert summary['total_collisions'] == len(data)

    def test_get_data_summary_with_none(self):
        """Test get_data_summary with None input."""
        summary = get_data_summary(None)
        assert summary == {}

    def test_display_key_metrics_with_data(self):
        """Test display_key_metrics doesn't crash with valid data."""
        data = load_collision_data()
        # This should not raise an exception
        try:
            display_key_metrics(data)
        except Exception as e:
            pytest.fail(f"display_key_metrics raised an exception: {e}")

    def test_display_data_quality_metrics_with_data(self):
        """Test display_data_quality_metrics doesn't crash with valid data."""
        data = load_collision_data()
        # This should not raise an exception
        try:
            display_data_quality_metrics(data)
        except Exception as e:
            pytest.fail(f"display_data_quality_metrics raised an exception: {e}")