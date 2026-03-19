"""
Dashboard utility functions.

Common utility functions for data processing, validation, and formatting.
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Any, Optional, Tuple, Union
from pathlib import Path
import streamlit as st

from .constants import (
    DataColumn, SeverityLevel, SESSION_KEYS,
    DATA_COMPLETENESS_THRESHOLD, MIN_SAMPLE_SIZE
)
from .config import ERROR_MESSAGES, SUCCESS_MESSAGES


def setup_logging() -> logging.Logger:
    """Set up logging for the dashboard."""
    from .config import LOGGING_CONFIG

    logging.basicConfig(
        level=getattr(logging, LOGGING_CONFIG["level"]),
        format=LOGGING_CONFIG["format"]
    )

    logger = logging.getLogger("dashboard")
    return logger


def validate_dataframe(df: pd.DataFrame, required_columns: Optional[List[str]] = None) -> Tuple[bool, str]:
    """
    Validate a DataFrame for required structure and quality.

    Args:
        df: DataFrame to validate
        required_columns: List of required column names

    Returns:
        Tuple of (is_valid, error_message)
    """
    if df is None or df.empty:
        return False, "DataFrame is None or empty"

    if required_columns is None:
        from .config import DATA_CONFIG
        required_columns = DATA_CONFIG["required_columns"]

    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        return False, f"Missing required columns: {missing_columns}"

    # Check data completeness
    completeness = 1 - (df.isnull().sum().sum() / (len(df) * len(df.columns)))
    if completeness < DATA_COMPLETENESS_THRESHOLD:
        return False, f"Data completeness too low: {completeness:.1%} (required: {DATA_COMPLETENESS_THRESHOLD:.1%})"

    if len(df) < MIN_SAMPLE_SIZE:
        return False, f"Dataset too small: {len(df)} rows (minimum: {MIN_SAMPLE_SIZE})"

    return True, "DataFrame validation passed"


def safe_dataframe_operation(func):
    """
    Decorator for safe DataFrame operations with error handling.

    Args:
        func: Function to wrap

    Returns:
        Wrapped function with error handling
    """
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            logger = setup_logging()
            logger.error(f"Error in {func.__name__}: {str(e)}")
            st.error(f"Operation failed: {str(e)}")
            return None
    return wrapper


def format_number(num: Union[int, float], decimals: int = 0) -> str:
    """
    Format a number for display.

    Args:
        num: Number to format
        decimals: Number of decimal places

    Returns:
        Formatted string
    """
    if isinstance(num, (int, float)) and not np.isnan(num):
        if decimals == 0:
            return f"{int(num):,}"
        else:
            return f"{num:,.{decimals}f}"
    return "N/A"


def format_percentage(value: float, decimals: int = 1) -> str:
    """
    Format a value as a percentage.

    Args:
        value: Value to format (0-1 range)
        decimals: Number of decimal places

    Returns:
        Formatted percentage string
    """
    if isinstance(value, (int, float)) and not np.isnan(value):
        return f"{value * 100:.{decimals}f}%"
    return "N/A"


def calculate_data_quality_metrics(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Calculate comprehensive data quality metrics.

    Args:
        df: DataFrame to analyze

    Returns:
        Dictionary of quality metrics
    """
    if df is None or df.empty:
        return {}

    metrics = {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "total_cells": len(df) * len(df.columns),
        "missing_cells": df.isnull().sum().sum(),
        "missing_percentage": 0.0,
        "duplicate_rows": df.duplicated().sum(),
        "duplicate_percentage": 0.0,
        "completeness_score": 0.0
    }

    if metrics["total_cells"] > 0:
        metrics["missing_percentage"] = metrics["missing_cells"] / metrics["total_cells"]
        metrics["completeness_score"] = 1 - metrics["missing_percentage"]

    if len(df) > 0:
        metrics["duplicate_percentage"] = metrics["duplicate_rows"] / len(df)

    # Column-wise completeness
    column_completeness = {}
    for col in df.columns:
        completeness = 1 - (df[col].isnull().sum() / len(df))
        column_completeness[col] = completeness

    metrics["column_completeness"] = column_completeness

    return metrics


def get_time_period(hour: int) -> str:
    """
    Get the time period label for a given hour.

    Args:
        hour: Hour of day (0-23)

    Returns:
        Time period label
    """
    from .constants import TIME_PERIODS, TIME_PERIOD_LABELS

    for period, (start, end) in TIME_PERIODS.items():
        if start <= hour < end:
            return TIME_PERIOD_LABELS[period]

    return "Unknown"


def create_sample_data(n_rows: int = 1000, seed: int = 42) -> pd.DataFrame:
    """
    Create sample collision data for testing and demonstration.

    Args:
        n_rows: Number of rows to generate
        seed: Random seed for reproducibility

    Returns:
        Sample DataFrame
    """
    np.random.seed(seed)

    # Generate sample data
    data = {
        DataColumn.DATE.value: pd.date_range('2020-01-01', periods=n_rows, freq='D'),
        DataColumn.TIME.value: pd.date_range('00:00', periods=n_rows, freq='1H').time,
        DataColumn.HOUR.value: pd.date_range('00:00', periods=n_rows, freq='1H').hour,
        DataColumn.STREET1.value: np.random.choice(['YONGE ST', 'BAY ST', 'KING ST', 'QUEEN ST'], n_rows),
        DataColumn.STREET2.value: np.random.choice(['QUEENS QUAY', 'FRONT ST', 'WELLINGTON ST'], n_rows),
        DataColumn.DISTRICT.value: np.random.choice(['Toronto East York', 'Toronto and East York', 'North York'], n_rows),
        DataColumn.NEIGHBOURHOOD.value: np.random.choice([
            'Waterfront Communities-The Island', 'Bay Street Corridor',
            'Church-Yonge Corridor', 'Kensington-Chinatown'
        ], n_rows),
        DataColumn.LATITUDE.value: 43.7 + np.random.normal(0, 0.01, n_rows),
        DataColumn.LONGITUDE.value: -79.4 + np.random.normal(0, 0.01, n_rows),
        DataColumn.INJURY_COLLISIONS.value: np.random.choice([0, 1], n_rows, p=[0.7, 0.3]),
        DataColumn.FATAL_COLLISIONS.value: np.random.choice([0, 1], n_rows, p=[0.95, 0.05]),
        DataColumn.PD_COLLISIONS.value: np.random.choice([0, 1], n_rows, p=[0.8, 0.2]),
        DataColumn.VEHICLE_1_TYPE.value: np.random.choice(['Automobile', 'Truck', 'Motorcycle', 'Bicycle'], n_rows),
        DataColumn.VEHICLE_2_TYPE.value: np.random.choice(['Automobile', 'Pedestrian', 'Cyclist'], n_rows),
        DataColumn.COLLISION_TYPE.value: np.random.choice([
            'REAR END', 'ANGLE', 'SIDESWIPE', 'TURNING MOVEMENT', 'PEDESTRIAN'
        ], n_rows)
    }

    df = pd.DataFrame(data)

    # Ensure coordinates are within Toronto bounds
    df.loc[df[DataColumn.LATITUDE.value] < 43.6, DataColumn.LATITUDE.value] = 43.6
    df.loc[df[DataColumn.LATITUDE.value] > 43.8, DataColumn.LATITUDE.value] = 43.8
    df.loc[df[DataColumn.LONGITUDE.value] < -79.5, DataColumn.LONGITUDE.value] = -79.5
    df.loc[df[DataColumn.LONGITUDE.value] > -79.3, DataColumn.LONGITUDE.value] = -79.3

    return df


def get_session_data(key: str, default: Any = None) -> Any:
    """
    Safely get data from Streamlit session state.

    Args:
        key: Session state key
        default: Default value if key not found

    Returns:
        Session state value or default
    """
    return st.session_state.get(key, default)


def set_session_data(key: str, value: Any) -> None:
    """
    Safely set data in Streamlit session state.

    Args:
        key: Session state key
        value: Value to store
    """
    st.session_state[key] = value


def clear_session_data(keys: List[str] = None) -> None:
    """
    Clear data from Streamlit session state.

    Args:
        keys: List of keys to clear, or None to clear all dashboard keys
    """
    if keys is None:
        from .constants import SESSION_KEYS
        keys = list(SESSION_KEYS.values())

    for key in keys:
        if key in st.session_state:
            del st.session_state[key]


def export_dataframe(df: pd.DataFrame, format: str = "csv", filename: str = None) -> Optional[str]:
    """
    Export DataFrame to various formats.

    Args:
        df: DataFrame to export
        format: Export format ('csv', 'json', 'excel')
        filename: Output filename (without extension)

    Returns:
        Path to exported file, or None if failed
    """
    if df is None or df.empty:
        return None

    if filename is None:
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"collision_data_{timestamp}"

    try:
        if format == "csv":
            filepath = f"{filename}.csv"
            df.to_csv(filepath, index=False)
        elif format == "json":
            filepath = f"{filename}.json"
            df.to_json(filepath, orient="records", date_format="iso")
        elif format == "excel":
            filepath = f"{filename}.xlsx"
            df.to_excel(filepath, index=False)
        else:
            raise ValueError(f"Unsupported format: {format}")

        return filepath

    except Exception as e:
        logger = setup_logging()
        logger.error(f"Export failed: {str(e)}")
        return None


def get_analysis_summary(analysis_type: str, data: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate a summary for a specific analysis type.

    Args:
        analysis_type: Type of analysis
        data: DataFrame to analyze

    Returns:
        Analysis summary dictionary
    """
    if data is None or data.empty:
        return {}

    summary = {
        "analysis_type": analysis_type,
        "data_rows": len(data),
        "timestamp": pd.Timestamp.now()
    }

    if analysis_type == "overview":
        summary.update({
            "unique_collision_types": data[DataColumn.COLLISION_TYPE.value].nunique() if DataColumn.COLLISION_TYPE.value in data.columns else None,
            "unique_vehicle_types": data[DataColumn.VEHICLE_1_TYPE.value].nunique() if DataColumn.VEHICLE_1_TYPE.value in data.columns else None,
            "total_injuries": data[DataColumn.INJURY_COLLISIONS.value].sum() if DataColumn.INJURY_COLLISIONS.value in data.columns else None,
            "total_fatalities": data[DataColumn.FATAL_COLLISIONS.value].sum() if DataColumn.FATAL_COLLISIONS.value in data.columns else None
        })

    elif analysis_type == "time_patterns":
        peak_hour = None
        if DataColumn.HOUR.value in data.columns and not data[DataColumn.HOUR.value].empty:
            peak_hour = data[DataColumn.HOUR.value].mode().iloc[0]

        summary.update({
            "peak_hour": peak_hour,
            "most_common_time_period": get_time_period(peak_hour if peak_hour is not None else 12)
        })

    elif analysis_type == "location_analysis":
        summary.update({
            "unique_neighbourhoods": data[DataColumn.NEIGHBOURHOOD.value].nunique() if DataColumn.NEIGHBOURHOOD.value in data.columns else None,
            "unique_districts": data[DataColumn.DISTRICT.value].nunique() if DataColumn.DISTRICT.value in data.columns else None,
            "top_neighbourhood": (data[DataColumn.NEIGHBOURHOOD.value].mode().iloc[0]
                                   if DataColumn.NEIGHBOURHOOD.value in data.columns and not data[DataColumn.NEIGHBOURHOOD.value].empty
                                   else None)
        })

    elif analysis_type == "severity_analysis":
        total_collisions = len(data)
        injury_sum = data[DataColumn.INJURY_COLLISIONS.value].sum() if DataColumn.INJURY_COLLISIONS.value in data.columns else 0
        fatal_sum = data[DataColumn.FATAL_COLLISIONS.value].sum() if DataColumn.FATAL_COLLISIONS.value in data.columns else 0

        injury_rate = injury_sum / total_collisions if total_collisions > 0 else 0
        fatality_rate = fatal_sum / total_collisions if total_collisions > 0 else 0

        summary.update({
            "injury_rate": injury_rate,
            "fatality_rate": fatality_rate,
            "severity_distribution": {
                SeverityLevel.NON_INJURY.value: total_collisions - injury_sum - fatal_sum,
                SeverityLevel.INJURY.value: injury_sum,
                SeverityLevel.FATAL.value: fatal_sum
            }
        })

    return summary