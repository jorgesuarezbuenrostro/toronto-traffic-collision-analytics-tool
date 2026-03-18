"""
Data loading component for the dashboard.

Handles loading and preprocessing of collision data for analysis.
"""

import pandas as pd
import streamlit as st
from pathlib import Path
from typing import Optional, Tuple, Dict, Any, List
import sys

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent))

from ..utils import (
    validate_dataframe, safe_dataframe_operation,
    create_sample_data, calculate_data_quality_metrics,
    setup_logging
)
from ..config import DATA_CONFIG, ERROR_MESSAGES, SUCCESS_MESSAGES
from ..constants import DataColumn

logger = setup_logging()


@safe_dataframe_operation
def load_collision_data() -> Optional[pd.DataFrame]:
    """
    Load collision data for the dashboard.

    Returns:
        pd.DataFrame: Cleaned collision data, or None if loading fails
    """
    try:
        logger.info("Loading collision data...")

        # For now, create sample data since we don't have the actual data file
        # In production, this would load from the actual data source
        st.info("Loading sample collision data...")

        df = create_sample_data(DATA_CONFIG["sample_size"])

        # Validate the loaded data
        is_valid, error_msg = validate_dataframe(df)
        if not is_valid:
            st.error(f"Data validation failed: {error_msg}")
            logger.error(f"Data validation failed: {error_msg}")
            return None

        logger.info(f"Successfully loaded {len(df)} collision records")
        return df

    except Exception as e:
        error_msg = f"Error loading collision data: {str(e)}"
        st.error(error_msg)
        logger.error(error_msg)
        return None


def load_collision_data_from_file(file_path: str) -> Optional[pd.DataFrame]:
    """
    Load collision data from a file.

    Args:
        file_path: Path to the data file

    Returns:
        pd.DataFrame: Loaded collision data, or None if loading fails
    """
    try:
        logger.info(f"Loading collision data from file: {file_path}")

        # Try to import data pipeline functions
        try:
            from data_pipeline.analytics_core import load_data, clean_data
            df = load_data(file_path)
            df = clean_data(df)
        except ImportError:
            # Fallback to direct pandas loading
            logger.warning("Data pipeline not available, using direct pandas loading")
            if file_path.endswith('.csv'):
                df = pd.read_csv(file_path)
            elif file_path.endswith(('.xlsx', '.xls')):
                df = pd.read_excel(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_path}")

        # Validate the loaded data
        is_valid, error_msg = validate_dataframe(df)
        if not is_valid:
            st.error(f"Data validation failed: {error_msg}")
            logger.error(f"Data validation failed: {error_msg}")
            return None

        logger.info(f"Successfully loaded {len(df)} collision records from {file_path}")
        return df

    except Exception as e:
        error_msg = f"Error loading collision data from file: {str(e)}"
        st.error(error_msg)
        logger.error(error_msg)
        return None


def get_available_years(data: pd.DataFrame) -> List[int]:
    """
    Get list of available years from the data.

    Args:
        data: Collision data DataFrame

    Returns:
        List of available years, sorted
    """
    if data is None or data.empty:
        return []

    try:
        years = pd.to_datetime(data[DataColumn.DATE.value]).dt.year.unique()
        return sorted(years.tolist())
    except Exception as e:
        logger.error(f"Error getting available years: {str(e)}")
        return []


def get_available_neighbourhoods(data: pd.DataFrame) -> List[str]:
    """
    Get list of available neighbourhoods from the data.

    Args:
        data: Collision data DataFrame

    Returns:
        List of available neighbourhoods, sorted
    """
    if data is None or data.empty:
        return []

    try:
        neighbourhoods = data[DataColumn.NEIGHBOURHOOD.value].dropna().unique()
        return sorted(neighbourhoods.tolist())
    except Exception as e:
        logger.error(f"Error getting available neighbourhoods: {str(e)}")
        return []


def get_data_summary(data: pd.DataFrame) -> Dict[str, Any]:
    """
    Get summary statistics for the collision data.

    Args:
        data: Collision data DataFrame

    Returns:
        dict: Summary statistics
    """
    if data is None or data.empty:
        return {}

    try:
        summary = {
            'total_collisions': len(data),
            'date_range': f"{data[DataColumn.DATE.value].min().date()} to {data[DataColumn.DATE.value].max().date()}",
            'unique_neighbourhoods': data[DataColumn.NEIGHBOURHOOD.value].nunique(),
            'injury_collisions': data[DataColumn.INJURY_COLLISIONS.value].sum(),
            'fatal_collisions': data[DataColumn.FATAL_COLLISIONS.value].sum(),
            'most_common_hour': data[DataColumn.HOUR.value].mode().iloc[0] if not data[DataColumn.HOUR.value].empty else None,
            'most_common_collision_type': data[DataColumn.COLLISION_TYPE.value].mode().iloc[0] if not data[DataColumn.COLLISION_TYPE.value].empty else None
        }

        # Calculate rates
        total_collisions = summary['total_collisions']
        if total_collisions > 0:
            summary['injury_rate'] = summary['injury_collisions'] / total_collisions
            summary['fatality_rate'] = summary['fatal_collisions'] / total_collisions
            summary['daily_average'] = total_collisions / max(1, data[DataColumn.DATE.value].nunique())

        # Add data quality metrics
        quality_metrics = calculate_data_quality_metrics(data)
        summary['data_quality'] = quality_metrics

        return summary

    except Exception as e:
        logger.error(f"Error calculating data summary: {str(e)}")
        return {}


def filter_data_by_date_range(data: pd.DataFrame,
                            start_date: str,
                            end_date: str) -> pd.DataFrame:
    """
    Filter data by date range.

    Args:
        data: Collision data DataFrame
        start_date: Start date string
        end_date: End date string

    Returns:
        Filtered DataFrame
    """
    if data is None or data.empty:
        return data

    try:
        start = pd.to_datetime(start_date)
        end = pd.to_datetime(end_date)

        mask = (data[DataColumn.DATE.value] >= start) & (data[DataColumn.DATE.value] <= end)
        filtered_data = data[mask].copy()

        logger.info(f"Filtered data from {len(data)} to {len(filtered_data)} rows")
        return filtered_data

    except Exception as e:
        logger.error(f"Error filtering data by date range: {str(e)}")
        return data


def filter_data_by_year(data: pd.DataFrame, selected_years: List[int]) -> pd.DataFrame:
    """
    Filter data by selected years.

    Args:
        data: Collision data DataFrame
        selected_years: List of years to include, or empty list for all years

    Returns:
        Filtered DataFrame
    """
    if data is None or data.empty or not selected_years:
        return data

    try:
        # Extract year from DATE column
        data_years = pd.to_datetime(data[DataColumn.DATE.value]).dt.year
        mask = data_years.isin(selected_years)
        filtered_data = data[mask].copy()

        logger.info(f"Filtered data by years {selected_years}, reduced from {len(data)} to {len(filtered_data)} rows")
        return filtered_data

    except Exception as e:
        logger.error(f"Error filtering data by year: {str(e)}")
        return data


def filter_data_by_neighbourhood(data: pd.DataFrame, selected_neighbourhoods: List[str]) -> pd.DataFrame:
    """
    Filter data by selected neighbourhoods.

    Args:
        data: Collision data DataFrame
        selected_neighbourhoods: List of neighbourhoods to include, or empty list for all neighbourhoods

    Returns:
        Filtered DataFrame
    """
    if data is None or data.empty or not selected_neighbourhoods:
        return data

    try:
        mask = data[DataColumn.NEIGHBOURHOOD.value].isin(selected_neighbourhoods)
        filtered_data = data[mask].copy()

        logger.info(f"Filtered data by neighbourhoods {selected_neighbourhoods}, reduced from {len(data)} to {len(filtered_data)} rows")
        return filtered_data

    except Exception as e:
        logger.error(f"Error filtering data by neighbourhood: {str(e)}")
        return data


def apply_advanced_filters(data: pd.DataFrame, filters: Dict[str, Any]) -> pd.DataFrame:
    """
    Apply advanced filters to the data.

    Args:
        data: Collision data DataFrame
        filters: Dictionary of filter criteria

    Returns:
        Filtered DataFrame
    """
    if data is None or data.empty or not filters:
        return data

    filtered_data = data.copy()

    try:
        # Year filter
        if 'years' in filters and filters['years']:
            data_years = pd.to_datetime(filtered_data[DataColumn.DATE.value]).dt.year
            filtered_data = filtered_data[data_years.isin(filters['years'])]

        # Neighbourhood filter
        if 'neighbourhoods' in filters and filters['neighbourhoods']:
            filtered_data = filtered_data[
                filtered_data[DataColumn.NEIGHBOURHOOD.value].isin(filters['neighbourhoods'])
            ]

        # Collision type filter
        if 'collision_types' in filters and filters['collision_types']:
            filtered_data = filtered_data[
                filtered_data[DataColumn.COLLISION_TYPE.value].isin(filters['collision_types'])
            ]

        # Vehicle type filter
        if 'vehicle_types' in filters and filters['vehicle_types']:
            vehicle_mask = (
                filtered_data[DataColumn.VEHICLE_1_TYPE.value].isin(filters['vehicle_types']) |
                filtered_data[DataColumn.VEHICLE_2_TYPE.value].isin(filters['vehicle_types'])
            )
            filtered_data = filtered_data[vehicle_mask]

        # Severity filter
        if 'severity_levels' in filters and filters['severity_levels']:
            severity_mask = pd.Series(False, index=filtered_data.index)

            if 'Non-Injury' in filters['severity_levels']:
                severity_mask |= (
                    (filtered_data[DataColumn.INJURY_COLLISIONS.value] == 0) &
                    (filtered_data[DataColumn.FATAL_COLLISIONS.value] == 0)
                )

            if 'Injury' in filters['severity_levels']:
                severity_mask |= (filtered_data[DataColumn.INJURY_COLLISIONS.value] > 0)

            if 'Fatal' in filters['severity_levels']:
                severity_mask |= (filtered_data[DataColumn.FATAL_COLLISIONS.value] > 0)

            filtered_data = filtered_data[severity_mask]

        logger.info(f"Applied advanced filters, reduced data from {len(data)} to {len(filtered_data)} rows")
        return filtered_data

    except Exception as e:
        logger.error(f"Error applying advanced filters: {str(e)}")
        return data