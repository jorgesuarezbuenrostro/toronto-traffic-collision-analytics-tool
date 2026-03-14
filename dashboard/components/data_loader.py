"""
Data loading component for the dashboard.

Handles loading and preprocessing of collision data for analysis.
"""

import pandas as pd
import streamlit as st
from pathlib import Path
import sys
import os

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent))

try:
    from data_pipeline.analytics_core import load_data, clean_data
except ImportError:
    st.error("Could not import data_pipeline modules. Please ensure the data pipeline is properly set up.")
    load_data = None
    clean_data = None


def load_collision_data() -> pd.DataFrame:
    """
    Load collision data for the dashboard.

    Returns:
        pd.DataFrame: Cleaned collision data, or None if loading fails
    """
    try:
        # For now, create sample data since we don't have the actual data file
        # In production, this would load from the actual data source
        st.info("Loading sample collision data...")

        # Create sample data structure
        sample_data = {
            'DATE': pd.date_range('2020-01-01', periods=1000, freq='D'),
            'TIME': pd.date_range('00:00', periods=1000, freq='1H').time,
            'HOUR': pd.date_range('00:00', periods=1000, freq='1H').hour,
            'STREET1': ['YONGE ST'] * 500 + ['BAY ST'] * 300 + ['KING ST'] * 200,
            'STREET2': ['QUEENS QUAY'] * 400 + ['FRONT ST'] * 400 + ['WELLINGTON ST'] * 200,
            'DISTRICT': ['Toronto East York'] * 400 + ['Toronto and East York'] * 400 + ['North York'] * 200,
            'NEIGHBOURHOOD': ['Waterfront Communities-The Island'] * 300 +
                           ['Bay Street Corridor'] * 300 +
                           ['Church-Yonge Corridor'] * 200 +
                           ['Kensington-Chinatown'] * 200,
            'LATITUDE': 43.7 + pd.Series(range(1000)) * 0.001,
            'LONGITUDE': -79.4 + pd.Series(range(1000)) * 0.001,
            'INJURY_COLLISIONS': pd.Series([0, 1] * 500).sample(1000, replace=True).values,
            'FATAL_COLLISIONS': pd.Series([0] * 950 + [1] * 50).sample(1000, replace=True).values,
            'PD_COLLISIONS': pd.Series([0, 1] * 500).sample(1000, replace=True).values,
            'VEHICLE_1_TYPE': ['Automobile'] * 600 + ['Truck'] * 200 + ['Motorcycle'] * 100 + ['Bicycle'] * 100,
            'VEHICLE_2_TYPE': ['Automobile'] * 700 + ['Pedestrian'] * 150 + ['Cyclist'] * 150,
            'COLLISION_TYPE': ['REAR END'] * 300 + ['ANGLE'] * 250 + ['SIDESWIPE'] * 200 +
                            ['TURNING MOVEMENT'] * 150 + ['PEDESTRIAN'] * 100
        }

        df = pd.DataFrame(sample_data)

        # Add some basic cleaning
        df['DATE'] = pd.to_datetime(df['DATE'])
        df['TIME'] = pd.to_datetime(df['TIME'], format='%H:%M:%S').dt.time

        return df

    except Exception as e:
        st.error(f"Error loading collision data: {str(e)}")
        return None


def get_data_summary(data: pd.DataFrame) -> dict:
    """
    Get summary statistics for the collision data.

    Args:
        data: Collision data DataFrame

    Returns:
        dict: Summary statistics
    """
    if data is None or data.empty:
        return {}

    summary = {
        'total_collisions': len(data),
        'date_range': f"{data['DATE'].min().date()} to {data['DATE'].max().date()}",
        'unique_neighbourhoods': data['NEIGHBOURHOOD'].nunique(),
        'injury_collisions': data['INJURY_COLLISIONS'].sum(),
        'fatal_collisions': data['FATAL_COLLISIONS'].sum(),
        'most_common_hour': data['HOUR'].mode().iloc[0] if not data['HOUR'].empty else None,
        'most_common_collision_type': data['COLLISION_TYPE'].mode().iloc[0] if not data['COLLISION_TYPE'].empty else None
    }

    return summary