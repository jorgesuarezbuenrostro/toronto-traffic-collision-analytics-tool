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
from src.severity_analysis import severity_distribution
from src.collision_analysis import (analyze_collisions_by_hour,
        analyze_top_neighbourhoods_by_collision_count,
        )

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

def _get_date_column(df: pd.DataFrame) -> Optional[str]:
    """Return the first available date column used by the dashboard."""
    for col in ["Date", "OCC_DATE", "DATE"]:
        if col in df.columns:
            return col
    return None

def _get_hour_column_for_display(data: pd.DataFrame) -> Optional[str]:
    for col in ["Hour", "OCC_HOUR_STD", "OCC_HOUR", "HOUR"]:
        if col in data.columns:
            return col
    return None

def _get_neighbourhood_column(df: pd.DataFrame) -> Optional[str]:
    """Return the first available neighbourhood column used by the dashboard."""
    for col in ["NEIGHBOURHOOD_158", "Neighbourhood", "NEIGHBOURHOOD"]:
        if col in df.columns:
            return col
    return None

def _get_lat_lon_columns(data: pd.DataFrame) -> tuple[Optional[str], Optional[str]]:
    lat_col = None
    lon_col = None

    for col in ["Latitude", "LAT_WGS84", "LATITUDE"]:
        if col in data.columns:
            lat_col = col
            break

    for col in ["Longitude", "LONG_WGS84", "LONGITUDE"]:
        if col in data.columns:
            lon_col = col
            break

    return lat_col, lon_col

def _resolve_validation_columns(validation_level: str) -> List[str]:
    """
    Resolve the required columns for a given validation level.

    Parameters
    ----------
    validation_level : str
        One of:
        - "raw"
        - "prepared"
        - "dashboard"

    Returns
    -------
    list[str]
        Required columns for that validation level.
    """
    from .config import DATA_CONFIG

    validation_map = {
        "raw": DATA_CONFIG.get("raw_required_columns", []),
        "prepared": DATA_CONFIG.get("prepared_columns", []),
        "dashboard": DATA_CONFIG.get("dashboard_alias_columns", []),
    }

    if validation_level not in validation_map:
        raise ValueError(
            f"Invalid validation_level '{validation_level}'. "
            "Expected one of: raw, prepared, dashboard."
        )

    return validation_map[validation_level]


def validate_dataframe(
    df: pd.DataFrame,
    required_columns: Optional[List[str]] = None,
    validation_level: str = "prepared",
    check_completeness: bool = True,
    check_min_sample: bool = True
) -> Tuple[bool, str]:
    """
    Validate a DataFrame for structure and basic quality.

    This validator supports multiple stages of the dashboard pipeline:
    - raw: original dataset columns before cleaning
    - prepared: cleaned/backend-ready dataframe
    - dashboard: dataframe with dashboard alias columns

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame to validate.
    required_columns : list[str], optional
        Explicit required columns. If provided, overrides validation_level.
    validation_level : str, default="prepared"
        Validation stage to use when required_columns is not provided.
        One of: "raw", "prepared", "dashboard".
    check_completeness : bool, default=True
        Whether to apply completeness threshold validation.
    check_min_sample : bool, default=True
        Whether to enforce the minimum row count threshold.

    Returns
    -------
    tuple[bool, str]
        (is_valid, message)
    """
    if df is None:
        return False, "DataFrame is None"

    if df.empty:
        return False, "DataFrame is empty"

    # --------------------------------------------------
    # Resolve required columns
    # --------------------------------------------------
    if required_columns is None:
        required_columns = _resolve_validation_columns(validation_level)

    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        return False, f"Missing required columns for '{validation_level}' validation: {missing_columns}"

    # --------------------------------------------------
    # Optional completeness check
    # --------------------------------------------------
    if check_completeness:
        total_cells = len(df) * len(df.columns)
        if total_cells > 0:
            completeness = 1 - (df.isnull().sum().sum() / total_cells)

            if completeness < DATA_COMPLETENESS_THRESHOLD:
                return (
                    False,
                    f"Data completeness too low: {completeness:.1%} "
                    f"(required: {DATA_COMPLETENESS_THRESHOLD:.1%})"
                )

    # --------------------------------------------------
    # Optional minimum sample size check
    # --------------------------------------------------
    if check_min_sample and len(df) < MIN_SAMPLE_SIZE:
        return False, f"Dataset too small: {len(df)} rows (minimum: {MIN_SAMPLE_SIZE})"

    return True, f"DataFrame validation passed for '{validation_level}' data"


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
    Calculate comprehensive data quality metrics for dashboard display.

    Args:
        df: DataFrame to analyze

    Returns:
        Dictionary of quality metrics
    """
    if df is None or df.empty:
        return {
            "total_rows": 0,
            "total_columns": 0,
            "total_cells": 0,
            "missing_cells": 0,
            "missing_percentage": 0.0,
            "duplicate_rows": 0,
            "duplicate_percentage": 0.0,
            "completeness_score": 0.0,
            "completeness_ratio": 0.0,
            "valid_coordinate_count": 0,
            "valid_coordinate_ratio": 0.0,
            "missing_value_count": 0,
            "column_completeness": {},
        }

    total_rows = len(df)
    total_columns = len(df.columns)
    total_cells = total_rows * total_columns
    missing_cells = int(df.isnull().sum().sum())
    duplicate_rows = int(df.duplicated().sum())

    missing_percentage = (missing_cells / total_cells) if total_cells > 0 else 0.0
    completeness_ratio = 1 - missing_percentage if total_cells > 0 else 0.0
    duplicate_percentage = (duplicate_rows / total_rows) if total_rows > 0 else 0.0

    # Detect coordinate columns robustly
    lat_candidates = ["LAT_WGS84", "LATITUDE", "lat", "latitude"]
    lon_candidates = ["LONG_WGS84", "LONGITUDE", "lon", "longitude"]

    lat_col = next((col for col in lat_candidates if col in df.columns), None)
    lon_col = next((col for col in lon_candidates if col in df.columns), None)

    if lat_col and lon_col:
        valid_coordinate_count = int(df[[lat_col, lon_col]].dropna().shape[0])
        valid_coordinate_ratio = valid_coordinate_count / total_rows if total_rows > 0 else 0.0
    else:
        valid_coordinate_count = 0
        valid_coordinate_ratio = 0.0

    # Column-wise completeness
    column_completeness = {}
    for col in df.columns:
        column_completeness[col] = 1 - (df[col].isnull().sum() / total_rows) if total_rows > 0 else 0.0

    metrics = {
        "total_rows": total_rows,
        "total_columns": total_columns,
        "total_cells": total_cells,
        "missing_cells": missing_cells,
        "missing_percentage": missing_percentage,
        "duplicate_rows": duplicate_rows,
        "duplicate_percentage": duplicate_percentage,
        "completeness_score": completeness_ratio,
        "completeness_ratio": completeness_ratio,
        "valid_coordinate_count": valid_coordinate_count,
        "valid_coordinate_ratio": valid_coordinate_ratio,
        "missing_value_count": missing_cells,
        "column_completeness": column_completeness,
    }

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
        DataColumn.TIME.value: pd.date_range('00:00', periods=n_rows, freq='1h').time,
        DataColumn.HOUR.value: pd.date_range('00:00', periods=n_rows, freq='1h').hour,
        DataColumn.STREET1.value: np.random.choice(['YONGE ST', 'BAY ST', 'KING ST', 'QUEEN ST'], n_rows),
        DataColumn.STREET2.value: np.random.choice(['QUEENS QUAY', 'FRONT ST', 'WELLINGTON ST'], n_rows),
        DataColumn.DISTRICT.value: np.random.choice(['Toronto East York', 'Toronto and East York', 'North York'], n_rows),
        DataColumn.NEIGHBOURHOOD.value: np.random.choice([
            'Waterfront Communities-The Island', 'Bay Street Corridor',
            'Church-Yonge Corridor', 'Kensington-Chinatown'
        ], n_rows),
        DataColumn.LATITUDE.value: 43.7 + np.random.normal(0, 0.01, n_rows),
        DataColumn.LONGITUDE.value: -79.4 + np.random.normal(0, 0.01, n_rows),
        # Exercise the same input schema and severity calculation as a CSV load.
        "FATALITIES": np.random.choice([0, 1, 2], n_rows, p=[0.95, 0.04, 0.01]),
        DataColumn.FTR_COLLISIONS.value: np.random.choice(["YES", "NO"], n_rows),
        DataColumn.INJURY_COLLISIONS.value: np.random.choice(["YES", "NO"], n_rows, p=[0.3, 0.7]),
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

    df["OBJECTID"] = np.arange(1, n_rows + 1)
    df["OCC_DATE"] = df[DataColumn.DATE.value]
    df["OCC_HOUR"] = df[DataColumn.HOUR.value]
    df["NEIGHBOURHOOD_158"] = df[DataColumn.NEIGHBOURHOOD.value]
    df["LAT_WGS84"] = df[DataColumn.LATITUDE.value]
    df["LONG_WGS84"] = df[DataColumn.LONGITUDE.value]
    df["PD_COLLISIONS"] = np.where(
        df["FATALITIES"].eq(0) & df["INJURY_COLLISIONS"].eq("NO"), "YES", "NO"
    )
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
    Generate a lightweight summary for a specific dashboard analysis view.

    This function is intended for dashboard storytelling and summary text.
    It should reuse backend analysis functions where possible rather than
    recomputing analytical logic inside the dashboard layer.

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

    date_col = _get_date_column(data)
    neighbourhood_col = _get_neighbourhood_column(data)

    if analysis_type == "overview":
        date_range = None
        if date_col is not None:
            date_series = pd.to_datetime(data[date_col], errors="coerce").dropna()
            if not date_series.empty:
                date_range = f"{date_series.min().date()} to {date_series.max().date()}"

        unique_neighbourhoods = (
            int(data[neighbourhood_col].dropna().nunique())
            if neighbourhood_col is not None else None
        )

        summary.update({
            "date_range": date_range,
            "unique_neighbourhoods": unique_neighbourhoods,
            "unique_collision_types": (
                int(data["IMPACTYPE"].dropna().nunique())
                if "IMPACTYPE" in data.columns else None
            ),
            "unique_vehicle_types": (
                int(data["VEHTYPE"].dropna().nunique())
                if "VEHTYPE" in data.columns else None
            )
        })

    elif analysis_type == "time_patterns":
        try:
            hourly_df = analyze_collisions_by_hour(data)

            if not hourly_df.empty:
                top_row = hourly_df.sort_values(
                    by=["Collision_Count", "Hour"],
                    ascending=[False, True]
                ).iloc[0]

                peak_hour = int(top_row["Hour"])
                peak_count = int(top_row["Collision_Count"])

                summary.update({
                    "peak_hour": peak_hour,
                    "peak_hour_count": peak_count,
                    "most_common_time_period": get_time_period(peak_hour)
                })
        except Exception:
            summary.update({
                "peak_hour": None,
                "peak_hour_count": None,
                "most_common_time_period": None
            })

    elif analysis_type == "location_analysis":
        unique_neighbourhoods = (
            int(data[neighbourhood_col].dropna().nunique())
            if neighbourhood_col is not None else None
        )

        try:
            top_df = analyze_top_neighbourhoods_by_collision_count(data, top_n=1)

            top_neighbourhood = None
            top_neighbourhood_count = None

            if not top_df.empty:
                top_neighbourhood = str(top_df.iloc[0]["Neighbourhood"])
                top_neighbourhood_count = int(top_df.iloc[0]["Collision_Count"])

            summary.update({
                "unique_neighbourhoods": unique_neighbourhoods,
                "top_neighbourhood": top_neighbourhood,
                "top_neighbourhood_count": top_neighbourhood_count
            })
        except Exception:
            summary.update({
                "unique_neighbourhoods": unique_neighbourhoods,
                "top_neighbourhood": None,
                "top_neighbourhood_count": None
            })

    elif analysis_type == "severity_analysis":
        try:
            severity_df = severity_distribution(data)

            dominant_severity = None
            dominant_severity_share = None
            injury_share = 0.0
            fatal_share = 0.0

            if not severity_df.empty:
                ranked = severity_df.sort_values("count", ascending=False).reset_index(drop=True)
                dominant_severity = str(ranked.iloc[0]["severity"])
                dominant_severity_share = float(ranked.iloc[0]["percentage"])

                injury_row = severity_df[severity_df["severity"] == "INJURY"]
                fatal_row = severity_df[severity_df["severity"] == "FATAL"]

                if not injury_row.empty:
                    injury_share = float(injury_row["percentage"].iloc[0])

                if not fatal_row.empty:
                    fatal_share = float(fatal_row["percentage"].iloc[0])

            summary.update({
                "dominant_severity": dominant_severity,
                "dominant_severity_share": dominant_severity_share,
                "injury_rate": injury_share,
                "fatality_rate": fatal_share,
                "severity_distribution": (
                    severity_df.set_index("severity")["count"].to_dict()
                    if not severity_df.empty else {}
                )
            })
        except Exception:
            summary.update({
                "dominant_severity": None,
                "dominant_severity_share": None,
                "injury_rate": None,
                "fatality_rate": None,
                "severity_distribution": {}
            })

    return summary
