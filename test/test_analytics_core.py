"""
Test suite for analytics_core.py module.

This module contains comprehensive unit tests for all core analytics functions.
Tests are organized by function with fixtures for common test data and helpers.

Test Organization:
- Fixtures: Reusable test data and sample DataFrames
- TestLoadData: Tests for load_data() function
- TestCleanData: Tests for clean_data() function
- TestAggregateMetrics: Tests for aggregate_metrics() function
- TestApplyFilters: Tests for apply_filters() function
- TestFilterByRange: Tests for filter_by_range() function
- TestGetTopN: Tests for get_top_n() function
- TestEdgeCases: Edge cases and error handling
- TestIntegration: Integration tests combining multiple functions
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime
from data_pipeline.analytics_core import (
    load_data,
    clean_data,
    aggregate_metrics,
    apply_filters,
    filter_by_range,
    get_top_n,
)


# ============================================================================
# FIXTURES - Reusable test data
# ============================================================================

@pytest.fixture
def sample_raw_collision_data():
    """
    Fixture: Raw collision data (simulates CSV import).
    Contains realistic but minimal collision records for testing.
    """
    return pd.DataFrame({
        'OBJECTID': [1, 2, 3, 4, 5],
        'OCC_DATE': ['2024-01-15', '2024-02-20', '2024-03-10', '2024-01-25', '2024-04-05'],
        'OCC_HOUR': [9, 14, 22, 8, 16],
        'NEIGHBOURHOOD_NAME': ['Downtown', 'Midtown', 'Downtown', 'Suburbs', 'Midtown'],
        'PEDESTRIAN': ['Yes', 'No', 'Yes', 'No', 'No'],
        'CYCLIST': ['No', 'No', 'No', 'Yes', 'No'],
        'MOTOR_VEH': ['Yes', 'Yes', 'Yes', 'Yes', 'Yes'],
        'INJURY': ['No Injury', 'Injury', 'Fatal', 'No Injury', 'Injury'],
        'FATAL_COUNT': [0, 0, 1, 0, 0],
        'INJURY_COUNT': [0, 1, 0, 0, 2],
    })


@pytest.fixture
def sample_cleaned_collision_data():
    """
    Fixture: Cleaned collision data (post clean_data() processing).
    Includes proper data types and boolean fields.
    """
    return pd.DataFrame({
        'OBJECTID': [1, 2, 3, 4, 5],
        'OCC_DATE': pd.to_datetime(['2024-01-15', '2024-02-20', '2024-03-10', '2024-01-25', '2024-04-05']),
        'OCC_HOUR': [9, 14, 22, 8, 16],
        'NEIGHBOURHOOD_NAME': ['Downtown', 'Midtown', 'Downtown', 'Suburbs', 'Midtown'],
        'PEDESTRIAN': [True, False, True, False, False],
        'CYCLIST': [False, False, False, True, False],
        'MOTOR_VEH': [True, True, True, True, True],
        'INJURY': ['No Injury', 'Injury', 'Fatal', 'No Injury', 'Injury'],
        'FATAL_COUNT': [0, 0, 1, 0, 0],
        'INJURY_COUNT': [0, 1, 0, 0, 2],
    })


@pytest.fixture
def empty_dataframe():
    """Fixture: Empty DataFrame for testing edge cases."""
    return pd.DataFrame()


@pytest.fixture
def large_sample_data():
    """
    Fixture: Large sample dataset (~100 rows) for performance testing.
    """
    np.random.seed(42)
    dates = pd.date_range('2024-01-01', periods=100, freq='D')
    return pd.DataFrame({
        'OBJECTID': range(1, 101),
        'OCC_DATE': dates,
        'OCC_HOUR': np.random.randint(0, 24, 100),
        'NEIGHBOURHOOD_NAME': np.random.choice(['Downtown', 'Midtown', 'Suburbs', 'East', 'West'], 100),
        'PEDESTRIAN': np.random.choice([True, False], 100),
        'CYCLIST': np.random.choice([True, False], 100),
        'MOTOR_VEH': np.random.choice([True, False], 100),
        'FATAL_COUNT': np.random.randint(0, 3, 100),
        'INJURY_COUNT': np.random.randint(0, 5, 100),
    })


# ============================================================================
# TEST CLASSES
# ============================================================================

class TestLoadData:
    """Test cases for load_data() function."""
    
    def test_load_data_valid_file(self, tmp_path):
        """Test loading data from a valid CSV file."""
        # Create temporary CSV file
        csv_file = tmp_path / "test_data.csv"
        test_df = pd.DataFrame({'col1': [1, 2], 'col2': ['a', 'b']})
        test_df.to_csv(csv_file, index=False)
        
        # Test load_data
        result = load_data(str(csv_file))
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 2
        pd.testing.assert_frame_equal(result, test_df)
    
    def test_load_data_file_not_found(self):
        """Test load_data with non-existent file."""
        with pytest.raises(FileNotFoundError):
            load_data("/nonexistent/path/file.csv")
    
    def test_load_data_invalid_file_format(self, tmp_path):
        """Test load_data with invalid file format."""
        txt_file = tmp_path / "test.txt"
        txt_file.write_text("not a csv")
        
        with pytest.raises(Exception):  # Adjust exception type as needed
            load_data(str(txt_file))


class TestCleanData:
    """Test cases for clean_data() function."""
    
    def test_clean_data_converts_dates(self, sample_raw_collision_data):
        """Test that clean_data converts OCC_DATE to datetime."""
        result = clean_data(sample_raw_collision_data)
        assert pd.api.types.is_datetime64_any_dtype(result['OCC_DATE'])
    
    def test_clean_data_converts_yes_no_to_boolean(self, sample_raw_collision_data):
        """Test that clean_data converts YES/NO columns to boolean."""
        result = clean_data(sample_raw_collision_data)
        assert result['PEDESTRIAN'].dtype == bool
        assert result['CYCLIST'].dtype == bool
        assert result['MOTOR_VEH'].dtype == bool
    
    def test_clean_data_handles_missing_values(self):
        """Test that clean_data handles missing values appropriately."""
        df = pd.DataFrame({
            'OBJECTID': [1, 2, 3],
            'OCC_DATE': ['2024-01-01', None, '2024-01-03'],
            'PEDESTRIAN': ['Yes', None, 'No'],
        })
        result = clean_data(df)
        # Test depends on how missing values are handled (fill, drop, etc.)
        assert len(result) > 0
    
    def test_clean_data_empty_dataframe(self, empty_dataframe):
        """Test clean_data with empty DataFrame."""
        result = clean_data(empty_dataframe)
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0
    
    def test_clean_data_preserves_data_integrity(self, sample_raw_collision_data):
        """Test that clean_data preserves row count and data integrity."""
        original_len = len(sample_raw_collision_data)
        result = clean_data(sample_raw_collision_data)
        assert len(result) == original_len


class TestAggregateMetrics:
    """Test cases for aggregate_metrics() function."""
    
    def test_aggregate_metrics_single_group(self, sample_cleaned_collision_data):
        """Test aggregation with single grouping column."""
        result = aggregate_metrics(
            sample_cleaned_collision_data,
            group_cols=['OCC_HOUR'],
            aggregations={'count': ('OBJECTID', 'count')}
        )
        assert 'OCC_HOUR' in result.columns
        assert 'count' in result.columns
        assert len(result) <= len(sample_cleaned_collision_data)
    
    def test_aggregate_metrics_multiple_groups(self, sample_cleaned_collision_data):
        """Test aggregation with multiple grouping columns."""
        result = aggregate_metrics(
            sample_cleaned_collision_data,
            group_cols=['OCC_HOUR', 'NEIGHBOURHOOD_NAME'],
            aggregations={'count': ('OBJECTID', 'count')}
        )
        assert 'OCC_HOUR' in result.columns
        assert 'NEIGHBOURHOOD_NAME' in result.columns
    
    def test_aggregate_metrics_with_sorting(self, sample_cleaned_collision_data):
        """Test aggregation with sorting."""
        result = aggregate_metrics(
            sample_cleaned_collision_data,
            group_cols=['NEIGHBOURHOOD_NAME'],
            aggregations={'collision_count': ('OBJECTID', 'count')},
            sort_by='collision_count',
            ascending=False
        )
        # Verify sorting order
        assert result['collision_count'].iloc[0] >= result['collision_count'].iloc[-1]
    
    def test_aggregate_metrics_multiple_aggregations(self, sample_cleaned_collision_data):
        """Test aggregation with multiple aggregation functions."""
        result = aggregate_metrics(
            sample_cleaned_collision_data,
            group_cols=['NEIGHBOURHOOD_NAME'],
            aggregations={
                'collision_count': ('OBJECTID', 'count'),
                'total_injuries': ('INJURY_COUNT', 'sum'),
                'total_fatalities': ('FATAL_COUNT', 'sum'),
            }
        )
        assert 'collision_count' in result.columns
        assert 'total_injuries' in result.columns
        assert 'total_fatalities' in result.columns
    
    def test_aggregate_metrics_empty_result(self, empty_dataframe):
        """Test aggregation on empty DataFrame."""
        result = aggregate_metrics(
            empty_dataframe,
            group_cols=['COL1'],
            aggregations={'count': ('COL2', 'count')}
        )
        assert isinstance(result, pd.DataFrame)


class TestApplyFilters:
    """Test cases for apply_filters() function."""
    
    def test_apply_filters_single_filter(self, sample_cleaned_collision_data):
        """Test applying a single filter."""
        filters = {'PEDESTRIAN': True}
        result = apply_filters(sample_cleaned_collision_data, filters)
        assert all(result['PEDESTRIAN'] == True)
        assert len(result) <= len(sample_cleaned_collision_data)
    
    def test_apply_filters_multiple_filters(self, sample_cleaned_collision_data):
        """Test applying multiple filters (AND operation)."""
        filters = {
            'PEDESTRIAN': True,
            'NEIGHBOURHOOD_NAME': 'Downtown'
        }
        result = apply_filters(sample_cleaned_collision_data, filters)
        assert all(result['PEDESTRIAN'] == True)
        assert all(result['NEIGHBOURHOOD_NAME'] == 'Downtown')
    
    def test_apply_filters_no_matches(self, sample_cleaned_collision_data):
        """Test applying filters with no matching records."""
        filters = {'NEIGHBOURHOOD_NAME': 'NonExistent'}
        result = apply_filters(sample_cleaned_collision_data, filters)
        assert len(result) == 0
        assert isinstance(result, pd.DataFrame)
    
    def test_apply_filters_empty_dataframe(self, empty_dataframe):
        """Test applying filters to empty DataFrame."""
        result = apply_filters(empty_dataframe, {'COL': 'value'})
        assert len(result) == 0
    
    def test_apply_filters_empty_filter_dict(self, sample_cleaned_collision_data):
        """Test applying empty filter (should return all data)."""
        result = apply_filters(sample_cleaned_collision_data, {})
        pd.testing.assert_frame_equal(result, sample_cleaned_collision_data)


class TestFilterByRange:
    """Test cases for filter_by_range() function."""
    
    def test_filter_by_range_numeric(self, sample_cleaned_collision_data):
        """Test filtering numeric columns by range."""
        result = filter_by_range(
            sample_cleaned_collision_data,
            column='OCC_HOUR',
            min_value=8,
            max_value=17
        )
        assert all((result['OCC_HOUR'] >= 8) & (result['OCC_HOUR'] < 18))
    
    def test_filter_by_range_date(self, sample_cleaned_collision_data):
        """Test filtering date columns by range."""
        result = filter_by_range(
            sample_cleaned_collision_data,
            column='OCC_DATE',
            min_value=pd.Timestamp('2024-01-01'),
            max_value=pd.Timestamp('2024-02-01')
        )
        assert all((result['OCC_DATE'] >= pd.Timestamp('2024-01-01')))
    
    def test_filter_by_range_min_only(self, sample_cleaned_collision_data):
        """Test filtering with only min_value."""
        result = filter_by_range(
            sample_cleaned_collision_data,
            column='OCC_HOUR',
            min_value=10
        )
        assert all(result['OCC_HOUR'] >= 10)
    
    def test_filter_by_range_max_only(self, sample_cleaned_collision_data):
        """Test filtering with only max_value."""
        result = filter_by_range(
            sample_cleaned_collision_data,
            column='OCC_HOUR',
            max_value=15
        )
        assert all(result['OCC_HOUR'] < 15)
    
    def test_filter_by_range_empty_result(self, sample_cleaned_collision_data):
        """Test filtering with no matching records."""
        result = filter_by_range(
            sample_cleaned_collision_data,
            column='OCC_HOUR',
            min_value=100,
            max_value=200
        )
        assert len(result) == 0


class TestGetTopN:
    """Test cases for get_top_n() function."""
    
    def test_get_top_n_default(self, sample_cleaned_collision_data):
        """Test get_top_n with default n=10."""
        result = get_top_n(sample_cleaned_collision_data, column='INJURY_COUNT')
        assert len(result) <= 10
        # Verify sorting (descending)
        assert result['INJURY_COUNT'].iloc[0] >= result['INJURY_COUNT'].iloc[-1]
    
    def test_get_top_n_custom_n(self, sample_cleaned_collision_data):
        """Test get_top_n with custom n value."""
        n = 2
        result = get_top_n(sample_cleaned_collision_data, column='INJURY_COUNT', n=n)
        assert len(result) <= n
    
    def test_get_top_n_more_than_available(self, sample_cleaned_collision_data):
        """Test get_top_n when n exceeds available records."""
        n = 1000
        result = get_top_n(sample_cleaned_collision_data, column='OBJECTID', n=n)
        assert len(result) == len(sample_cleaned_collision_data)
    
    def test_get_top_n_n_equals_zero(self, sample_cleaned_collision_data):
        """Test get_top_n with n=0."""
        result = get_top_n(sample_cleaned_collision_data, column='INJURY_COUNT', n=0)
        assert len(result) == 0
    
    def test_get_top_n_empty_dataframe(self, empty_dataframe):
        """Test get_top_n with empty DataFrame."""
        result = get_top_n(empty_dataframe, column='COL', n=10)
        assert len(result) == 0


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

class TestIntegration:
    """Integration tests combining multiple functions."""
    
    def test_full_pipeline_pedestrian_analysis(self, sample_raw_collision_data):
        """Test full pipeline: load → clean → filter → aggregate."""
        # Clean data
        df = clean_data(sample_raw_collision_data)
        
        # Filter pedestrian collisions
        pedestrian_collisions = apply_filters(df, {'PEDESTRIAN': True})
        
        # Aggregate by neighbourhood
        results = aggregate_metrics(
            pedestrian_collisions,
            group_cols=['NEIGHBOURHOOD_NAME'],
            aggregations={
                'count': ('OBJECTID', 'count'),
                'injuries': ('INJURY_COUNT', 'sum'),
            }
        )
        
        assert isinstance(results, pd.DataFrame)
        assert len(results) > 0
        assert 'NEIGHBOURHOOD_NAME' in results.columns
    
    def test_full_pipeline_hour_trend_analysis(self, large_sample_data):
        """Test pipeline for hourly collision trends."""
        # Assume data is already cleaned
        df = clean_data(large_sample_data)
        
        # Get top hours by collision count
        hourly_stats = aggregate_metrics(
            df,
            group_cols=['OCC_HOUR'],
            aggregations={'collision_count': ('OBJECTID', 'count')},
            sort_by='collision_count',
            ascending=False
        )
        
        top_hours = get_top_n(hourly_stats, column='collision_count', n=5)
        
        assert isinstance(top_hours, pd.DataFrame)
        assert len(top_hours) <= 5
    
    def test_full_pipeline_with_range_filter(self, sample_cleaned_collision_data):
        """Test pipeline with date range filtering."""
        # Filter by date range
        df = filter_by_range(
            sample_cleaned_collision_data,
            column='OCC_DATE',
            min_value=pd.Timestamp('2024-01-01'),
            max_value=pd.Timestamp('2024-03-01')
        )
        
        # Aggregate results
        results = aggregate_metrics(
            df,
            group_cols=['NEIGHBOURHOOD_NAME'],
            aggregations={'count': ('OBJECTID', 'count')}
        )
        
        assert isinstance(results, pd.DataFrame)


# ============================================================================
# EDGE CASES AND ERROR HANDLING
# ============================================================================

class TestEdgeCases:
    """Test edge cases and error handling."""
    
    def test_single_row_dataframe(self):
        """Test functions with single-row DataFrame."""
        df = pd.DataFrame({
            'OBJECTID': [1],
            'VALUE': [100],
            'CATEGORY': ['A']
        })
        result = get_top_n(df, column='VALUE', n=1)
        assert len(result) == 1
    
    def test_null_values_in_grouping_column(self):
        """Test aggregation with null values in grouping column."""
        df = pd.DataFrame({
            'OBJECTID': [1, 2, 3],
            'CATEGORY': ['A', None, 'A'],
            'COUNT': [10, 20, 15]
        })
        result = aggregate_metrics(
            df,
            group_cols=['CATEGORY'],
            aggregations={'total': ('COUNT', 'sum')}
        )
        assert isinstance(result, pd.DataFrame)
    
    def test_special_characters_in_filter(self, sample_cleaned_collision_data):
        """Test filtering with special characters in values."""
        df = sample_cleaned_collision_data.copy()
        df['LOCATION'] = ["Downtown's", "Midtown", "Downtown's", "Suburbs", "Midtown"]
        result = apply_filters(df, {'LOCATION': "Downtown's"})
        assert isinstance(result, pd.DataFrame)
    
    def test_unicode_characters(self):
        """Test handling of unicode characters."""
        df = pd.DataFrame({
            'OBJECTID': [1, 2, 3],
            'LOCATION': ['São Paulo', 'Montréal', 'Zürich'],
            'COUNT': [10, 20, 30]
        })
        result = apply_filters(df, {'LOCATION': 'Montréal'})
        assert len(result) == 1


# ============================================================================
# PERFORMANCE TESTS
# ============================================================================

class TestPerformance:
    """Performance tests with larger datasets."""
    
    def test_aggregate_metrics_performance(self, large_sample_data):
        """Test aggregation performance on larger dataset."""
        result = aggregate_metrics(
            large_sample_data,
            group_cols=['NEIGHBOURHOOD_NAME'],
            aggregations={'count': ('OBJECTID', 'count')}
        )
        assert isinstance(result, pd.DataFrame)
        assert len(result) <= len(large_sample_data)
    
    def test_filter_performance(self, large_sample_data):
        """Test filter performance on larger dataset."""
        result = apply_filters(large_sample_data, {'PEDESTRIAN': True})
        assert isinstance(result, pd.DataFrame)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
