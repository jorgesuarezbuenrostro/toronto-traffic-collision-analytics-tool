"""
clean_analytical.py
===================

US5 - Clean key analytical fields

This module contains the cleaning logic for key analytical fields used in the
Toronto Traffic Collision Analytics Tool.

Scope of this story
-------------------
- Clean placeholder and missing neighbourhood values
- Clean invalid coordinate values used for location-based analysis
- Return a new dataframe without mutating the original input
- Provide a simple validation summary for sample checks
"""

import pandas as pd


# ============================================================
# TASK #33 — DEFINE CLEANING RULES FOR MISSING AND PLACEHOLDER VALUES
# ------------------------------------------------------------
# These constants document the agreed cleaning rules for US5.
# They define which analytical fields will be cleaned and which
# placeholder values should be treated as missing.
# ============================================================

PLACEHOLDER_VALUES = {"NSA", "", "N/A", "NA", "NONE", "NULL", "UNKNOWN"}
NEIGHBOURHOOD_COLUMNS = ["NEIGHBOURHOOD_158", "HOOD_158"]
COORDINATE_COLUMNS = ["LAT_WGS84", "LONG_WGS84"]


def _standardize_text_value(value):
    """
    Normalize text values for placeholder checking.
    """
    if pd.isna(value):
        return pd.NA

    value = str(value).strip()
    if value.upper() in PLACEHOLDER_VALUES:
        return pd.NA

    return value


# ============================================================
# TASK #34 — IMPLEMENT CLEANING LOGIC IN clean_analytical.py
# ------------------------------------------------------------
# The functions below apply the cleaning rules defined above.
# They clean:
#   - neighbourhood fields
#   - coordinate fields
# and prepare the dataframe for downstream analytical use.
# ============================================================

def clean_neighbourhood_fields(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean key neighbourhood fields by replacing placeholder values with pd.NA.

    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe copy.

    Returns
    -------
    pd.DataFrame
        Dataframe with cleaned neighbourhood fields.
    """
    for col in NEIGHBOURHOOD_COLUMNS:
        if col in df.columns:
            df[col] = df[col].apply(_standardize_text_value)

    return df


def clean_coordinate_fields(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean coordinate fields used for analytical location work.

    Rules:
    - Convert to numeric
    - Replace 0 with pd.NA
    - Add HAS_VALID_COORDINATES boolean flag

    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe copy.

    Returns
    -------
    pd.DataFrame
        Dataframe with cleaned coordinate fields.
    """
    for col in COORDINATE_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
            df.loc[df[col] == 0, col] = pd.NA

    if all(col in df.columns for col in COORDINATE_COLUMNS):
        df["HAS_VALID_COORDINATES"] = (
            df["LAT_WGS84"].notna() & df["LONG_WGS84"].notna()
        )
    else:
        df["HAS_VALID_COORDINATES"] = False

    return df


# ============================================================
# TASK #35 — RETURN CLEANED DATAFRAME WITHOUT MUTATING ORIGINAL INPUT
# ------------------------------------------------------------
# This function creates a copy of the original dataframe and
# applies the analytical cleaning functions to the copy only.
# This ensures the original input is preserved unchanged.
# ============================================================

def clean_analytical_fields(df: pd.DataFrame) -> pd.DataFrame:
    """
    Main US5 cleaning function.

    This function:
    - creates a copy of the original dataframe
    - cleans neighbourhood placeholder values
    - cleans invalid coordinate values
    - returns a new cleaned dataframe

    Parameters
    ----------
    df : pd.DataFrame
        Original input dataframe.

    Returns
    -------
    pd.DataFrame
        Cleaned dataframe for downstream analytical use.
    """
    df_clean = df.copy()

    df_clean = clean_neighbourhood_fields(df_clean)
    df_clean = clean_coordinate_fields(df_clean)

    return df_clean


# ============================================================
# TASK #36 — VALIDATE CLEANED OUTPUTS USING SAMPLE CHECKS
# ------------------------------------------------------------
# This function provides a compact validation summary so the
# team can verify that the cleaning logic worked as expected.
# It supports sample checks and quick inspection in main.py.
# ============================================================

def validate_clean_analytical_fields(
    df_before: pd.DataFrame, df_after: pd.DataFrame
) -> dict:
    """
    Generate a compact validation summary for US5 sample checks.

    Parameters
    ----------
    df_before : pd.DataFrame
        Original dataframe before cleaning.
    df_after : pd.DataFrame
        Cleaned dataframe after US5 logic.

    Returns
    -------
    dict
        Validation summary.
    """
    summary = {
        "rows_before": len(df_before),
        "rows_after": len(df_after),
        "neighbourhood_158_missing_after": (
            int(df_after["NEIGHBOURHOOD_158"].isna().sum())
            if "NEIGHBOURHOOD_158" in df_after.columns else None
        ),
        "hood_158_missing_after": (
            int(df_after["HOOD_158"].isna().sum())
            if "HOOD_158" in df_after.columns else None
        ),
        "lat_missing_after": (
            int(df_after["LAT_WGS84"].isna().sum())
            if "LAT_WGS84" in df_after.columns else None
        ),
        "long_missing_after": (
            int(df_after["LONG_WGS84"].isna().sum())
            if "LONG_WGS84" in df_after.columns else None
        ),
        "valid_coordinate_rows_after": (
            int(df_after["HAS_VALID_COORDINATES"].sum())
            if "HAS_VALID_COORDINATES" in df_after.columns else None
        ),
        "invalid_coordinate_rows_after": (
            int((~df_after["HAS_VALID_COORDINATES"]).sum())
            if "HAS_VALID_COORDINATES" in df_after.columns else None
        ),
    }

    return summary
