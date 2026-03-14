"""
Test suite for collision_analysis.py module.

This module contains unit tests for collision analysis functions.
Add your collision analysis tests here.
"""

import pytest
import pandas as pd

from src.collision_analysis import count_collisions_by_hour


class TestCollisionAnalysisFunctions:
    """Test cases for collision analysis functions."""

    @pytest.fixture
    def sample_data(self):
        """Fixture: Sample collision data for testing."""
        return pd.DataFrame(
            {
                "OBJECTID": [1, 2, 3, 4],
                "OCC_HOUR": [8, 9, 8, 10],
                "NEIGHBOURHOOD_NAME": ["Downtown", "Midtown", "Downtown", "Suburbs"],
            }
        )

    def test_count_collisions_by_hour(self, sample_data):
        """count_collisions_by_hour should return correct counts grouped by hour."""
        result = count_collisions_by_hour(sample_data)

        assert result.loc[8] == 2
        assert result.loc[9] == 1
        assert result.loc[10] == 1

    def test_count_collisions_by_hour_missing_column(self, sample_data):
        """count_collisions_by_hour should raise if the hour column is missing."""
        with pytest.raises(ValueError):
            count_collisions_by_hour(sample_data, hour_column="NON_EXISTENT")
