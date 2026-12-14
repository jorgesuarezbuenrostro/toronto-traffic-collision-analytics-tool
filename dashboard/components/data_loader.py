import pandas as pd
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from src.analytics_core import load_data as pipeline_load_data
from src.cleaning.general_cleaning import clean_data
from src.time_processing import standardize_time_fields
from dashboard.utils import create_sample_data


# --------------------------------------------------
# Internal helpers
# --------------------------------------------------
def _get_default_data_path() -> Path:
    """
    Resolve the default CSV path used by the dashboard.

    Returns
    -------
    Path
        Path to the Toronto collision dataset.
    """
    return Path(__file__).resolve().parents[2] / "data" / "Traffic_Collisions_Open_Data.csv"


def _ensure_dashboard_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create lightweight compatibility aliases expected by the dashboard UI.

    This function should not re-clean or re-engineer the dataset. It only
    standardizes a few display-facing aliases so the dashboard remains stable
    while backend modules evolve.

    Parameters
    ----------
    df : pd.DataFrame
        Cleaned dataframe.

    Returns
    -------
    pd.DataFrame
        Dataframe with dashboard-friendly alias columns added when possible.
    """
    df = df.copy()

    # --------------------------------------------------
    # Date aliases
    # --------------------------------------------------
    if "OCC_DATE" in df.columns:
        df["Date"] = df["OCC_DATE"]

    # --------------------------------------------------
    # Neighbourhood alias
    # --------------------------------------------------
    if "NEIGHBOURHOOD_158" in df.columns and "Neighbourhood" not in df.columns:
        df["Neighbourhood"] = df["NEIGHBOURHOOD_158"]

    # --------------------------------------------------
    # Hour alias
    # --------------------------------------------------
    if "OCC_HOUR_STD" in df.columns and "Hour" not in df.columns:
        df["Hour"] = df["OCC_HOUR_STD"]
    
    # --------------------------------------------------
    # Coordinate aliases
    # --------------------------------------------------
    if "LAT_WGS84" in df.columns and "Latitude" not in df.columns:
        df["Latitude"] = pd.to_numeric(df["LAT_WGS84"], errors="coerce")

    if "LONG_WGS84" in df.columns and "Longitude" not in df.columns:
        df["Longitude"] = pd.to_numeric(df["LONG_WGS84"], errors="coerce")

    # --------------------------------------------------
    # Valid coordinate alias
    # --------------------------------------------------
    if "HAS_VALID_COORDINATES" in df.columns and "valid_coordinates" not in df.columns:
        df["valid_coordinates"] = df["HAS_VALID_COORDINATES"]

    # --------------------------------------------------
    # Collision/fatal aliases used by current dashboard summaries
    # --------------------------------------------------
    # Keep the dashboard flag consistent with the pipeline's severity rules.
    if "SEVERITY" in df.columns:
        df["FATAL_COLLISIONS"] = df["SEVERITY"].eq("FATAL")

    if "INJURY_COLLISIONS" in df.columns and "INJURY" not in df.columns:
        # This is only a compatibility alias for the current dashboard.
        # The real injury/severity logic should come from src analysis modules.
        df["INJURY"] = df["INJURY_COLLISIONS"]

    # --------------------------------------------------
    # Year helpers
    # --------------------------------------------------
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        if "Year" not in df.columns:
            df["Year"] = df["Date"].dt.year

    return df


def _prepare_dashboard_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply the backend pipeline once, then add dashboard compatibility aliases.

    Parameters
    ----------
    df : pd.DataFrame
        Raw dataframe.

    Returns
    -------
    pd.DataFrame
        Final cleaned dataframe ready for dashboard use.
    """
    df = clean_data(df)
    df = standardize_time_fields(df)
    df = _ensure_dashboard_columns(df)
    return df


# --------------------------------------------------
# Public loader
# --------------------------------------------------
def load_collision_data(
    file_path: Optional[str] = None,
    use_sample: bool = False
) -> pd.DataFrame:
    """
    Load and prepare collision data for the dashboard.

    Parameters
    ----------
    file_path : str, optional
        Explicit CSV path. If omitted, the default project data path is used.
    use_sample : bool, default=False
        Whether to return sample data instead of the project dataset.

    Returns
    -------
    pd.DataFrame
        Cleaned dataframe ready for dashboard filtering and analysis.
    """
    if use_sample:
        sample_df = create_sample_data()
        return _prepare_dashboard_data(sample_df)

    resolved_path = Path(file_path) if file_path else _get_default_data_path()
    raw_df = pipeline_load_data(str(resolved_path))
    return _prepare_dashboard_data(raw_df)


# --------------------------------------------------
# Filtering helpers
# --------------------------------------------------
def filter_data_by_date_range(
    df: pd.DataFrame,
    start_date: Optional[str],
    end_date: Optional[str]
) -> pd.DataFrame:
    """
    Filter dashboard data by date range using the Date alias when available.

    Parameters
    ----------
    df : pd.DataFrame
        Prepared dashboard dataframe.
    start_date : str or None
        Inclusive start date.
    end_date : str or None
        Inclusive end date.

    Returns
    -------
    pd.DataFrame
        Filtered dataframe.
    """
    if df is None or df.empty:
        return df

    if "Date" not in df.columns:
        return df

    filtered = df.copy()
    filtered["Date"] = pd.to_datetime(filtered["Date"], errors="coerce")

    if start_date:
        start_ts = pd.to_datetime(start_date, errors="coerce")
        filtered = filtered[filtered["Date"] >= start_ts]

    if end_date:
        end_ts = pd.to_datetime(end_date, errors="coerce")
        filtered = filtered[filtered["Date"] <= end_ts]

    return filtered.reset_index(drop=True)


def filter_data_by_year(df: pd.DataFrame, selected_years: Iterable[int]) -> pd.DataFrame:
    """
    Filter dashboard data by selected years.

    Parameters
    ----------
    df : pd.DataFrame
        Prepared dashboard dataframe.
    selected_years : iterable of int
        Years to keep.

    Returns
    -------
    pd.DataFrame
        Filtered dataframe.
    """
    if df is None or df.empty:
        return df

    selected_years = list(selected_years or [])
    if not selected_years:
        return df

    working_df = df.copy()

    if "Year" not in working_df.columns:
        if "Date" in working_df.columns:
            working_df["Date"] = pd.to_datetime(working_df["Date"], errors="coerce")
            working_df["Year"] = working_df["Date"].dt.year
        else:
            return working_df

    return working_df[working_df["Year"].isin(selected_years)].reset_index(drop=True)


def filter_data_by_neighbourhood(
    df: pd.DataFrame,
    neighbourhoods: Iterable[str]
) -> pd.DataFrame:
    """
    Filter dashboard data by neighbourhood.

    Parameters
    ----------
    df : pd.DataFrame
        Prepared dashboard dataframe.
    neighbourhoods : iterable of str
        Neighbourhood names to keep.

    Returns
    -------
    pd.DataFrame
        Filtered dataframe.
    """
    if df is None or df.empty:
        return df

    neighbourhoods = [n for n in (neighbourhoods or []) if n]
    if not neighbourhoods:
        return df

    neighbourhood_col = None
    for col in ["NEIGHBOURHOOD_158", "Neighbourhood"]:
        if col in df.columns:
            neighbourhood_col = col
            break

    if neighbourhood_col is None:
        return df

    return df[df[neighbourhood_col].isin(neighbourhoods)].reset_index(drop=True)


def apply_advanced_filters(
    df: pd.DataFrame,
    filters: Optional[Dict[str, Any]]
) -> pd.DataFrame:
    """
    Apply optional advanced filters from the dashboard sidebar.

    Supported keys may include:
    - severity_levels
    - pedestrian_only
    - cyclist_only
    - valid_coordinates_only

    Parameters
    ----------
    df : pd.DataFrame
        Prepared dashboard dataframe.
    filters : dict or None
        Filter settings from sidebar.

    Returns
    -------
    pd.DataFrame
        Filtered dataframe.
    """
    if df is None or df.empty:
        return df

    if not filters:
        return df

    filtered = df.copy()

    severity_levels = filters.get("severity_levels")
    if severity_levels and "SEVERITY" in filtered.columns:
        filtered = filtered[filtered["SEVERITY"].isin(severity_levels)]

    if filters.get("pedestrian_only") and "PEDESTRIAN" in filtered.columns:
        ped = filtered["PEDESTRIAN"].astype("string").str.strip().str.upper()
        filtered = filtered[ped.isin(["YES", "TRUE"])]

    if filters.get("cyclist_only") and "BICYCLE" in filtered.columns:
        cyc = filtered["BICYCLE"].astype("string").str.strip().str.upper()
        filtered = filtered[cyc.isin(["YES", "TRUE"])]

    if filters.get("valid_coordinates_only"):
        if "HAS_VALID_COORDINATES" in filtered.columns:
            filtered = filtered[filtered["HAS_VALID_COORDINATES"] == True]
        elif "valid_coordinates" in filtered.columns:
            filtered = filtered[filtered["valid_coordinates"] == True]

    return filtered.reset_index(drop=True)


# --------------------------------------------------
# Sidebar option helpers
# --------------------------------------------------
def get_available_years(df: pd.DataFrame) -> List[int]:
    """
    Return sorted available years for the sidebar.

    Parameters
    ----------
    df : pd.DataFrame
        Prepared dashboard dataframe.

    Returns
    -------
    list[int]
        Sorted list of years.
    """
    if df is None or df.empty:
        return []

    working_df = df.copy()

    if "Year" not in working_df.columns and "Date" in working_df.columns:
        working_df["Date"] = pd.to_datetime(working_df["Date"], errors="coerce")
        working_df["Year"] = working_df["Date"].dt.year

    if "Year" not in working_df.columns:
        return []

    years = (
        working_df["Year"]
        .dropna()
        .astype(int)
        .sort_values()
        .unique()
        .tolist()
    )
    return years


def get_available_neighbourhoods(df: pd.DataFrame) -> List[str]:
    """
    Return sorted available neighbourhood values for the sidebar.

    Parameters
    ----------
    df : pd.DataFrame
        Prepared dashboard dataframe.

    Returns
    -------
    list[str]
        Sorted neighbourhood names.
    """
    if df is None or df.empty:
        return []

    neighbourhood_col = None
    for col in ["NEIGHBOURHOOD_158", "Neighbourhood"]:
        if col in df.columns:
            neighbourhood_col = col
            break

    if neighbourhood_col is None:
        return []

    values = (
        df[neighbourhood_col]
        .dropna()
        .astype(str)
        .str.strip()
    )
    values = values[values != ""].sort_values().unique().tolist()
    return values


# --------------------------------------------------
# Dashboard-level summary
# --------------------------------------------------
def get_data_summary(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate a lightweight dashboard summary from the prepared dataframe.

    This helper is intended for display-level summaries only.
    More detailed analytical summaries should be computed through src modules.

    Parameters
    ----------
    df : pd.DataFrame
        Prepared dashboard dataframe.

    Returns
    -------
    dict
        Summary statistics used by dashboard display components.
    """
    if df is None or df.empty:
        return {
            "total_collisions": 0,
            "date_range": "Not available",
            "years_covered": 0,
            "neighbourhood_count": 0,
            "valid_coordinate_count": 0,
        }

    total_collisions = len(df)

    date_range = "Not available"
    if "Date" in df.columns:
        date_series = pd.to_datetime(df["Date"], errors="coerce").dropna()
        if not date_series.empty:
            date_range = f"{date_series.min().date()} to {date_series.max().date()}"

    years_covered = 0
    if "Year" in df.columns:
        years_covered = int(df["Year"].dropna().nunique())

    neighbourhood_count = 0
    for col in ["NEIGHBOURHOOD_158", "Neighbourhood"]:
        if col in df.columns:
            neighbourhood_count = int(df[col].dropna().nunique())
            break

    valid_coordinate_count = 0
    if "HAS_VALID_COORDINATES" in df.columns:
        valid_coordinate_count = int(df["HAS_VALID_COORDINATES"].fillna(False).sum())
    elif "valid_coordinates" in df.columns:
        valid_coordinate_count = int(df["valid_coordinates"].fillna(False).sum())

    return {
        "total_collisions": total_collisions,
        "date_range": date_range,
        "years_covered": years_covered,
        "neighbourhood_count": neighbourhood_count,
        "valid_coordinate_count": valid_coordinate_count,
    }
