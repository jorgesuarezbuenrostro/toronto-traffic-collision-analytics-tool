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

# Import data pipeline utilities
try:
    from data_pipeline.analytics_core import load_data as pipeline_load_data, clean_data, add_severity_category
    from data_pipeline.clean_analytical import clean_analytical_fields
    from data_pipeline.time_processing import standardize_time_fields
    PIPELINE_AVAILABLE = True
except ImportError:
    PIPELINE_AVAILABLE = False

logger = setup_logging()


@safe_dataframe_operation
def load_collision_data(
    use_sample: bool = False,
    file_path: str = None
) -> Optional[pd.DataFrame]:
    """Load collision data for the dashboard.

    Args:
        use_sample: If True, generate and return synthetic sample data.
        file_path: Optional path to a collision data file. If not provided,
            the default `data/Traffic_Collisions_Open_Data.csv` from the repo
            is used.

    Returns:
        pd.DataFrame: Cleaned collision data, or None if loading fails
    """
    try:
        logger.info("Loading collision data...")

        if use_sample or not PIPELINE_AVAILABLE:
            # Fallback to synthetic data when pipeline utilities are unavailable
            st.info("Loading sample collision data...")
            df = create_sample_data(DATA_CONFIG["sample_size"])
        else:
            # Load real data using the data pipeline
            if not file_path:
                # Default to data file in the repository
                file_path = str(Path(__file__).resolve().parents[2] / "data" / "Traffic_Collisions_Open_Data.csv")

            if not Path(file_path).exists():
                raise FileNotFoundError(f"Collision data file not found: {file_path}")

            st.info("Loading collision data from file...")
            df = pipeline_load_data(file_path)
            df = clean_data(df)
            df = clean_analytical_fields(df)
            df = standardize_time_fields(df)
            df = add_severity_category(df)

            # Add dashboard-friendly column aliases for compatibility
            if "OCC_DATE" in df.columns:
                df[DataColumn.DATE.value] = pd.to_datetime(df["OCC_DATE"], errors="coerce")

            if "OCC_HOUR_STD" in df.columns:
                df[DataColumn.HOUR.value] = df["OCC_HOUR_STD"].astype("Int64")
            elif "OCC_HOUR" in df.columns:
                df[DataColumn.HOUR.value] = pd.to_numeric(df["OCC_HOUR"], errors="coerce").astype("Int64")

            if "NEIGHBOURHOOD_158" in df.columns:
                df[DataColumn.NEIGHBOURHOOD.value] = df["NEIGHBOURHOOD_158"]
            elif "HOOD_158" in df.columns:
                df[DataColumn.NEIGHBOURHOOD.value] = df["HOOD_158"]

            if "LAT_WGS84" in df.columns:
                df[DataColumn.LATITUDE.value] = pd.to_numeric(df["LAT_WGS84"], errors="coerce")
            if "LONG_WGS84" in df.columns:
                df[DataColumn.LONGITUDE.value] = pd.to_numeric(df["LONG_WGS84"], errors="coerce")

            # Map pipeline columns to dashboard column expectations
            if "FTR_COLLISIONS" in df.columns:
                df[DataColumn.FATAL_COLLISIONS.value] = df["FTR_COLLISIONS"]

            # Create a TIME column for compatibility when only hour is available
            if DataColumn.HOUR.value in df.columns and DataColumn.TIME.value not in df.columns:
                try:
                    df[DataColumn.TIME.value] = pd.to_datetime(
                        df[DataColumn.HOUR.value].astype(str).str.zfill(2) + ":00",
                        format="%H:%M",
                        errors="coerce"
                    ).dt.time
                except Exception:
                    # Leave TIME missing if conversion fails
                    pass

            # Convert boolean indicators to numeric (0/1) for dashboard metrics
            for col in ["INJURY_COLLISIONS", "FTR_COLLISIONS", "PD_COLLISIONS"]:
                if col in df.columns:
                    df[col] = df[col].astype(str).str.upper().map({
                        "TRUE": 1, "FALSE": 0, "YES": 1, "NO": 0, "1": 1, "0": 0
                    }).fillna(0).astype(int)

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
        }

        # Date range
        date_col = DataColumn.DATE.value
        if date_col in data.columns and not data[date_col].empty:
            summary['date_range'] = f"{data[date_col].min().date()} to {data[date_col].max().date()}"
        else:
            summary['date_range'] = "N/A"

        # Unique neighbourhoods
        neigh_col = DataColumn.NEIGHBOURHOOD.value
        if neigh_col in data.columns:
            summary['unique_neighbourhoods'] = data[neigh_col].nunique()
        else:
            summary['unique_neighbourhoods'] = 0

        # Injury collisions
        injury_col = DataColumn.INJURY_COLLISIONS.value
        if injury_col in data.columns:
            summary['injury_collisions'] = pd.to_numeric(data[injury_col], errors='coerce').fillna(0).sum()
        else:
            summary['injury_collisions'] = 0

        # Fatal collisions
        fatal_col = DataColumn.FATAL_COLLISIONS.value
        if fatal_col in data.columns:
            summary['fatal_collisions'] = pd.to_numeric(data[fatal_col], errors='coerce').fillna(0).sum()
        else:
            summary['fatal_collisions'] = 0

        # Most common hour
        hour_col = DataColumn.HOUR.value
        if hour_col in data.columns and not data[hour_col].empty:
            summary['most_common_hour'] = data[hour_col].mode().iloc[0]
        else:
            summary['most_common_hour'] = None

        # Most common collision type
        collision_col = DataColumn.COLLISION_TYPE.value
        if collision_col in data.columns and not data[collision_col].empty:
            summary['most_common_collision_type'] = data[collision_col].mode().iloc[0]
        else:
            summary['most_common_collision_type'] = None

        # Calculate rates
        total_collisions = summary['total_collisions']
        if total_collisions > 0:
            summary['injury_rate'] = summary['injury_collisions'] / total_collisions
            summary['fatality_rate'] = summary['fatal_collisions'] / total_collisions
            date_col = DataColumn.DATE.value
            if date_col in data.columns:
                summary['daily_average'] = total_collisions / max(1, data[date_col].nunique())
            else:
                summary['daily_average'] = 0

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