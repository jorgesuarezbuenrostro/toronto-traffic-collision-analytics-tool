"""
conftest.py
===========

Pytest configuration and shared fixtures for all tests.

This file is automatically discovered by pytest and provides:
1. Shared fixtures used across multiple test files
2. Custom pytest plugins and hooks
3. Session-level configuration

Fixtures defined here are available to all tests without explicit import.
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime


# ============================================================================
# SESSION-LEVEL FIXTURES (created once per test session)
# ============================================================================

@pytest.fixture(scope="session")
def collision_data_structure():
    """
    Session fixture: Define the expected structure of collision data.
    
    This provides a reference for what columns and data types
    are expected in collision datasets.
    """
    return {
        'OBJECTID': 'int64',
        'OCC_DATE': 'datetime64',
        'OCC_HOUR': 'int64',
        'NEIGHBOURHOOD_NAME': 'object',
        'PEDESTRIAN': 'bool',
        'CYCLIST': 'bool',
        'MOTOR_VEH': 'bool',
        'INJURY': 'object',
        'FATAL_COUNT': 'int64',
        'INJURY_COUNT': 'int64',
    }


# ============================================================================
# FUNCTION-LEVEL FIXTURES (created for each test)
# ============================================================================

@pytest.fixture
def minimal_collision_data():
    """Minimal collision dataset for basic testing."""
    return pd.DataFrame({
        'OBJECTID': [1, 2, 3],
        'OCC_DATE': ['2024-01-01', '2024-01-02', '2024-01-03'],
        'OCC_HOUR': [9, 14, 22],
        'NEIGHBOURHOOD_NAME': ['Downtown', 'Midtown', 'Suburbs'],
        'PEDESTRIAN': [True, False, False],
        'CYCLIST': [False, False, True],
        'MOTOR_VEH': [True, True, True],
        'FATAL_COUNT': [0, 0, 1],
        'INJURY_COUNT': [0, 1, 0],
    })


@pytest.fixture
def realistic_collision_data():
    """
    Realistic collision dataset with varied data.
    Suitable for most functional tests.
    """
    np.random.seed(42)
    dates = pd.date_range('2024-01-01', periods=50, freq='D')
    
    return pd.DataFrame({
        'OBJECTID': range(1, 51),
        'OCC_DATE': dates,
        'OCC_HOUR': np.random.randint(0, 24, 50),
        'NEIGHBOURHOOD_NAME': np.random.choice(
            ['Downtown', 'Midtown', 'Suburbs', 'East End', 'West End'],
            50
        ),
        'PEDESTRIAN': np.random.choice([True, False], 50, p=[0.3, 0.7]),
        'CYCLIST': np.random.choice([True, False], 50, p=[0.2, 0.8]),
        'MOTOR_VEH': np.random.choice([True, False], 50, p=[0.9, 0.1]),
        'INJURY': np.random.choice(
            ['No Injury', 'Injury', 'Fatal'],
            50,
            p=[0.6, 0.35, 0.05]
        ),
        'FATAL_COUNT': np.random.randint(0, 3, 50),
        'INJURY_COUNT': np.random.randint(0, 5, 50),
    })


@pytest.fixture
def large_collision_dataset():
    """
    Large collision dataset for performance testing.
    ~1000 records with realistic distribution.
    """
    np.random.seed(42)
    dates = pd.date_range('2023-01-01', periods=1000, freq='H')
    
    return pd.DataFrame({
        'OBJECTID': range(1, 1001),
        'OCC_DATE': dates,
        'OCC_HOUR': dates.hour,
        'NEIGHBOURHOOD_NAME': np.random.choice(
            ['Downtown', 'Midtown', 'Suburbs', 'East End', 'West End',
             'North York', 'Etobicoke', 'Scarborough'],
            1000
        ),
        'PEDESTRIAN': np.random.choice([True, False], 1000, p=[0.25, 0.75]),
        'CYCLIST': np.random.choice([True, False], 1000, p=[0.15, 0.85]),
        'MOTOR_VEH': np.random.choice([True, False], 1000, p=[0.85, 0.15]),
        'INJURY': np.random.choice(
            ['No Injury', 'Injury', 'Fatal'],
            1000,
            p=[0.65, 0.30, 0.05]
        ),
        'FATAL_COUNT': np.random.choice([0, 1, 2], 1000, p=[0.95, 0.04, 0.01]),
        'INJURY_COUNT': np.random.randint(0, 6, 1000),
    })


@pytest.fixture
def collision_data_with_nulls():
    """
    Collision dataset with null/missing values for edge case testing.
    """
    return pd.DataFrame({
        'OBJECTID': [1, 2, 3, 4, 5],
        'OCC_DATE': ['2024-01-01', None, '2024-01-03', '2024-01-04', '2024-01-05'],
        'OCC_HOUR': [9, 14, None, 8, 16],
        'NEIGHBOURHOOD_NAME': ['Downtown', 'Midtown', 'Downtown', None, 'Midtown'],
        'PEDESTRIAN': [True, False, None, False, False],
        'CYCLIST': [False, None, False, True, False],
        'MOTOR_VEH': [True, True, True, True, None],
        'FATAL_COUNT': [0, None, 1, 0, 0],
        'INJURY_COUNT': [None, 1, 0, 0, 2],
    })


# ============================================================================
# PARAMETRIZATION FIXTURES
# ============================================================================

@pytest.fixture(params=['Downtown', 'Midtown', 'Suburbs'])
def neighbourhood_names(request):
    """
    Parametrized fixture: Tests will run once for each neighbourhood.
    
    Usage:
        def test_filter_neighbourhood(self, neighbourhood_names):
            # Test runs 3 times with different values
    """
    return request.param


@pytest.fixture(params=[0, 6, 12, 18, 23])
def hour_values(request):
    """Parametrized fixture: Different hours of day."""
    return request.param


# ============================================================================
# CUSTOM PYTEST HOOKS
# ============================================================================

def pytest_configure(config):
    """
    Hook: Called before test collection begins.
    Use for custom configuration and setup.
    """
    # Add custom marker documentation
    config.addinivalue_line(
        "markers",
        "requires_data: marks tests that require external data files"
    )


def pytest_collection_modifyitems(config, items):
    """
    Hook: Called after test collection.
    Can modify test items before execution.
    """
    # Example: Add markers or skip tests based on conditions
    for item in items:
        # Add markers based on test names
        if "performance" in item.nodeid:
            item.add_marker(pytest.mark.performance)
        if "edge_case" in item.nodeid:
            item.add_marker(pytest.mark.edge_case)


def pytest_runtest_logreport(report):
    """
    Hook: Called after each test runs.
    Use for custom logging or test result tracking.
    """
    if report.when == "call":
        # Custom logging after test execution
        pass


# ============================================================================
# HELPER FUNCTIONS FOR TESTS
# ============================================================================

def assert_dataframe_structure(df, expected_columns, expected_dtypes=None):
    """
    Helper: Assert DataFrame has expected structure.
    
    Args:
        df: DataFrame to validate
        expected_columns: List of expected column names
        expected_dtypes: Dict of column -> dtype mappings (optional)
    
    Example:
        assert_dataframe_structure(
            result,
            ['OBJECTID', 'OCC_DATE', 'COUNT'],
            {'OBJECTID': 'int64', 'COUNT': 'int64'}
        )
    """
    assert set(df.columns) >= set(expected_columns), \
        f"Missing columns: {set(expected_columns) - set(df.columns)}"
    
    if expected_dtypes:
        for col, expected_dtype in expected_dtypes.items():
            assert df[col].dtype == expected_dtype, \
                f"Column '{col}' has dtype {df[col].dtype}, expected {expected_dtype}"


def assert_no_nulls(df, columns=None):
    """
    Helper: Assert no null values in specified columns.
    
    Args:
        df: DataFrame to check
        columns: List of columns to check (None = all columns)
    
    Example:
        assert_no_nulls(result, ['OBJECTID', 'OCC_DATE'])
    """
    cols_to_check = columns if columns else df.columns
    null_counts = df[cols_to_check].isnull().sum()
    assert null_counts.sum() == 0, \
        f"Found null values:\n{null_counts[null_counts > 0]}"


def assert_no_duplicates(df, subset=None):
    """
    Helper: Assert no duplicate rows.
    
    Args:
        df: DataFrame to check
        subset: Columns to check for duplicates (None = all columns)
    
    Example:
        assert_no_duplicates(result, subset=['OBJECTID'])
    """
    duplicates = df.duplicated(subset=subset).sum()
    assert duplicates == 0, f"Found {duplicates} duplicate rows"


def create_collision_sample(n_rows=10, seed=42):
    """
    Helper: Create a collision dataset with n rows.
    
    Args:
        n_rows: Number of rows to generate
        seed: Random seed for reproducibility
    
    Returns:
        pd.DataFrame: Generated collision data
    """
    np.random.seed(seed)
    dates = pd.date_range('2024-01-01', periods=n_rows, freq='D')
    
    return pd.DataFrame({
        'OBJECTID': range(1, n_rows + 1),
        'OCC_DATE': dates,
        'OCC_HOUR': np.random.randint(0, 24, n_rows),
        'NEIGHBOURHOOD_NAME': np.random.choice(
            ['Downtown', 'Midtown', 'Suburbs'],
            n_rows
        ),
        'PEDESTRIAN': np.random.choice([True, False], n_rows),
        'CYCLIST': np.random.choice([True, False], n_rows),
        'MOTOR_VEH': np.random.choice([True, False], n_rows),
        'FATAL_COUNT': np.random.randint(0, 2, n_rows),
        'INJURY_COUNT': np.random.randint(0, 4, n_rows),
    })


# ============================================================================
# AUTOUSE FIXTURES (run automatically for each test)
# ============================================================================

@pytest.fixture(autouse=True)
def reset_random_seed():
    """
    Autouse fixture: Reset random seed before each test.
    Ensures test reproducibility.
    """
    np.random.seed(42)
    yield
    # Cleanup after test (if needed)


# ============================================================================
# PLUGIN-LIKE FUNCTIONALITY
# ============================================================================

class TestDataFactory:
    """
    Factory class for creating various test datasets.
    Useful for complex test data generation.
    """
    
    @staticmethod
    def create_empty_dataframe():
        """Create an empty DataFrame."""
        return pd.DataFrame()
    
    @staticmethod
    def create_single_row():
        """Create a single-row DataFrame."""
        return pd.DataFrame({
            'OBJECTID': [1],
            'OCC_DATE': ['2024-01-01'],
            'OCC_HOUR': [12],
            'NEIGHBOURHOOD_NAME': ['Downtown'],
            'PEDESTRIAN': [True],
        })
    
    @staticmethod
    def create_with_missing_columns(missing_cols=None):
        """Create DataFrame with specific columns missing."""
        default_cols = {
            'OBJECTID': [1, 2],
            'OCC_DATE': ['2024-01-01', '2024-01-02'],
            'OCC_HOUR': [9, 14],
        }
        
        if missing_cols:
            for col in missing_cols:
                default_cols.pop(col, None)
        
        return pd.DataFrame(default_cols)


@pytest.fixture
def test_data_factory():
    """Fixture: Provides TestDataFactory for test use."""
    return TestDataFactory()
