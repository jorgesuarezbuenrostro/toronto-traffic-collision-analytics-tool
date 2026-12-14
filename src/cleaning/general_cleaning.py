import pandas as pd

from src.cleaning.clean_analytical import clean_analytical_fields
from src.analytics_core import add_severity_category


# ============================================================
# GENERAL DATA CLEANING HELPERS
# ------------------------------------------------------------
# These helpers handle broad dataset-wide cleaning steps that
# are not specific to one analytical user story.
# ============================================================

YES_NO_BOOLEAN_COLUMNS = [
    "AUTOMOBILE",
    "MOTORCYCLE",
    "PASSENGER",
    "BICYCLE",
    "PEDESTRIAN",
    "INJURY_COLLISIONS",
    "FTR_COLLISIONS",
    "PD_COLLISIONS",
]


def convert_occ_date(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convert OCC_DATE to pandas datetime.

    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe.

    Returns
    -------
    pd.DataFrame
        Dataframe with OCC_DATE converted when present.
    """
    if "OCC_DATE" in df.columns:
        df["OCC_DATE"] = pd.to_datetime(df["OCC_DATE"], errors="coerce")

    return df


def standardize_yes_no_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardize YES/NO-style columns into boolean values.

    Mapping:
    - YES -> True
    - NO  -> False
    - anything else -> pd.NA

    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe.

    Returns
    -------
    pd.DataFrame
        Dataframe with standardized boolean indicator columns.
    """
    for col in YES_NO_BOOLEAN_COLUMNS:
        if col in df.columns:
            df[col] = (
                df[col]
                .astype(str)
                .str.strip()
                .str.upper()
                .map({"YES": True, "NO": False})
            )

    return df


def drop_critical_missing_rows(df: pd.DataFrame) -> pd.DataFrame:
    """
    Drop rows missing values in critical indicator columns.

    This step is intentionally separated from the rest of the
    cleaning logic so the pipeline remains easy to read and test.

    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe.

    Returns
    -------
    pd.DataFrame
        Dataframe with rows containing missing critical indicators removed.
    """
    # A missing fail-to-remain flag should not exclude a collision from
    # the denominator used to compute severity shares.
    existing_required_cols = [
        col for col in YES_NO_BOOLEAN_COLUMNS
        if col in df.columns and col != "FTR_COLLISIONS"
    ]

    if existing_required_cols:
        df = df.dropna(subset=existing_required_cols)

    return df


# ============================================================
# MAIN CLEANING PIPELINE
# ------------------------------------------------------------
# clean_data() is the main dataset cleaning function used by
# the project. It acts as an orchestration pipeline:
#
# 1. Creates a defensive copy of the raw input
# 2. Applies general cleaning steps
# 3. Calls clean_analytical_fields() for US5 analytical cleaning
# 4. Drops critical missing rows needed for downstream analysis
# 5. Adds derived features such as severity category
# 6. Resets the index and returns the final cleaned dataframe
#
# This design keeps the code modular and reusable:
# - general cleaning stays here
# - analytical field cleaning stays in clean_analytical.py
# ============================================================

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean the Toronto Traffic Collisions dataset using a modular pipeline.

    Pipeline steps
    --------------
    1. Copy the original dataframe to avoid mutation.
    2. Convert OCC_DATE to datetime.
    3. Standardize YES/NO indicator columns to boolean values.
    4. Apply analytical cleaning from clean_analytical.py:
       - clean neighbourhood placeholders
       - clean coordinate values
       - add HAS_VALID_COORDINATES
    5. Drop rows with missing critical indicator fields.
    6. Add derived severity category.
    7. Reset index and return final cleaned dataframe.

    Parameters
    ----------
    df : pd.DataFrame
        Raw collision dataset.

    Returns
    -------
    pd.DataFrame
        Final cleaned dataframe ready for analysis and dashboard use.
    """
    # Work on a copy so the original raw dataframe remains unchanged.
    df_clean = df.copy()

    # --------------------------------------------------------
    # Step 1: General cleaning for date fields
    # --------------------------------------------------------
    df_clean = convert_occ_date(df_clean)

    # --------------------------------------------------------
    # Step 2: General cleaning for YES/NO indicator fields
    # --------------------------------------------------------
    df_clean = standardize_yes_no_columns(df_clean)

    # --------------------------------------------------------
    # Step 3: Analytical cleaning delegated to US5 module
    # --------------------------------------------------------
    # This keeps neighbourhood and coordinate cleaning logic
    # centralized in clean_analytical.py instead of duplicating it.
    df_clean = clean_analytical_fields(df_clean)

    # --------------------------------------------------------
    # Step 4: Remove rows missing critical fields needed for
    # downstream analysis
    # --------------------------------------------------------
    df_clean = drop_critical_missing_rows(df_clean)

    # --------------------------------------------------------
    # Step 5: Add derived analytical features
    # --------------------------------------------------------
    df_clean = add_severity_category(df_clean)

    # --------------------------------------------------------
    # Step 6: Reset index after filtering
    # --------------------------------------------------------
    df_clean = df_clean.reset_index(drop=True)

    return df_clean
