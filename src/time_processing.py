import pandas as pd


TIME_COLUMNS = ["OCC_DATE", "OCC_MONTH", "OCC_DOW", "OCC_YEAR", "OCC_HOUR"]


def identify_time_columns(df: pd.DataFrame) -> list[str]:
    """
    Identify time-related columns available in the dataset.

    Parameters
    ----------
    df : pd.DataFrame
        Dataset to inspect.

    Returns
    -------
    list[str]
        List of detected time-related columns present in the dataset.
    """

    return [col for col in TIME_COLUMNS if col in df.columns]


def standardize_time_fields(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardize time-related fields for collision analysis.

    This function ensures that time columns are properly formatted and
    validated before performing time-based analytics.

    The following transformations are applied:
    - Convert OCC_DATE to datetime format
    - Ensure OCC_YEAR and OCC_HOUR are numeric
    - Validate OCC_HOUR values between 0 and 23
    - Standardize OCC_MONTH and OCC_DOW text formatting
    - Create derived fields OCC_HOUR_STD and IS_WEEKEND

    Parameters
    ----------
    df : pd.DataFrame
        Dataset containing collision records.

    Returns
    -------
    pd.DataFrame
        DataFrame with standardized time fields and derived features.
    """

    df = df.copy()

    # Convert OCC_DATE to datetime
    if "OCC_DATE" in df.columns:
        df["OCC_DATE"] = pd.to_datetime(df["OCC_DATE"], errors="coerce")

    # Convert numeric time fields
    for col in ["OCC_YEAR", "OCC_HOUR"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Validate hour range
    if "OCC_HOUR" in df.columns:
        df.loc[~df["OCC_HOUR"].between(0, 23, inclusive="both"), "OCC_HOUR"] = pd.NA
        df["OCC_HOUR_STD"] = df["OCC_HOUR"]

    # Standardize month formatting (text values like January, February)
    if "OCC_MONTH" in df.columns:
        df["OCC_MONTH"] = df["OCC_MONTH"].astype("string").str.strip().str.title()

    # Standardize day-of-week formatting
    if "OCC_DOW" in df.columns:
        df["OCC_DOW"] = df["OCC_DOW"].astype("string").str.strip().str.title()

    # Create weekend indicator
    weekend_values = {"Saturday", "Sunday"}

    if "OCC_DOW" in df.columns:
        df["IS_WEEKEND"] = df["OCC_DOW"].isin(weekend_values)
    elif "OCC_DATE" in df.columns:
        df["IS_WEEKEND"] = df["OCC_DATE"].dt.dayofweek >= 5

    return df


def validate_time_fields(df: pd.DataFrame) -> dict:
    """
    Validate standardized time fields and return a summary report.

    This function performs simple validation checks on time-related
    fields and reports counts of valid and missing values.

    Parameters
    ----------
    df : pd.DataFrame
        Dataset containing standardized time fields.

    Returns
    -------
    dict
        Dictionary containing validation statistics for time columns.
    """

    summary = {}

    if "OCC_DATE" in df.columns:
        summary["valid_occ_date"] = int(df["OCC_DATE"].notna().sum())

    if "OCC_YEAR" in df.columns:
        summary["valid_occ_year"] = int(df["OCC_YEAR"].notna().sum())

    if "OCC_MONTH" in df.columns:
        summary["valid_occ_month"] = int(df["OCC_MONTH"].notna().sum())
        summary["missing_occ_month"] = int(df["OCC_MONTH"].isna().sum())

    if "OCC_HOUR" in df.columns:
        summary["valid_occ_hour"] = int(df["OCC_HOUR"].notna().sum())
        summary["invalid_occ_hour"] = int(df["OCC_HOUR"].isna().sum())

    if "IS_WEEKEND" in df.columns:
        summary["weekend_true_count"] = int(df["IS_WEEKEND"].sum())

    return summary