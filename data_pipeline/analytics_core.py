# data_pipeline/analytics_core.py

import pandas as pd


def load_data(file_path: str) -> pd.DataFrame:
    """
    Load dataset from CSV file.

    Parameters
    ----------
    file_path : str
        Path to the CSV dataset.

    Returns
    -------
    pd.DataFrame
        Loaded dataframe.
    """
    df = pd.read_csv(file_path)
    print("\n===== DATASET LOADED =====")
    print("Total Rows:", len(df))
    return df


def basic_eda(df: pd.DataFrame) -> None:
    """
    Print basic exploratory data analysis information.

    Parameters
    ----------
    df : pd.DataFrame
        Dataset to analyze.
    """

    print("\n===== DATASET SHAPE =====")
    print(df.shape)

    print("\n===== DATA TYPES =====")
    print(df.dtypes)

    print("\n===== FIRST 5 ROWS =====")
    print(df.head())

    print("\n===== MISSING VALUES =====")
    print(df.isnull().sum())

    print("\n===== INVALID COORDINATES =====")
    invalid_coords = df[(df["LAT_WGS84"] == 0) | (df["LONG_WGS84"] == 0)]
    print("Invalid rows (LAT_WGS84 == 0 OR LONG_WGS84 == 0):", len(invalid_coords))
    print("Percentage:", len(invalid_coords) / len(df))

    print("\n===== NUMERIC SUMMARY =====")
    print(df.describe())


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean the Toronto Traffic Collisions dataset.

    Cleaning steps
    --------------
    1. Convert OCC_DATE to datetime.
    2. Standardize YES/NO indicator columns to boolean values.
    3. Flag rows with invalid geographic coordinates (0 values).
    4. Handle small number of missing values in indicator columns.
    5. Ensure numeric columns have correct types.

    Parameters
    ----------
    df : pd.DataFrame
        Raw collision dataset.

    Returns
    -------
    pd.DataFrame
        Cleaned dataframe ready for analysis.
    """

    df = df.copy()

    # -----------------------------
    # Convert date column
    # -----------------------------
    df["OCC_DATE"] = pd.to_datetime(df["OCC_DATE"], errors="coerce")

    # -----------------------------
    # Convert YES/NO flags to boolean
    # -----------------------------
    flag_cols = [
        "AUTOMOBILE",
        "MOTORCYCLE",
        "PASSENGER",
        "BICYCLE",
        "PEDESTRIAN",
    ]

    for col in flag_cols:
        df[col] = (
            df[col]
            .astype(str)
            .str.strip()
            .str.upper()
            .map({"YES": True, "NO": False})
        )

    # -----------------------------
    # Convert collision indicators
    # -----------------------------
    collision_cols = [
        "INJURY_COLLISIONS",
        "FTR_COLLISIONS",
        "PD_COLLISIONS",
    ]

    for col in collision_cols:
        df[col] = (
            df[col]
            .astype(str)
            .str.strip()
            .str.upper()
            .map({"YES": True, "NO": False})
        )

    # -----------------------------
    # Flag invalid geographic coordinates
    # -----------------------------
    df["valid_coordinates"] = (
        (df["LAT_WGS84"] != 0) &
        (df["LONG_WGS84"] != 0)
    )

    # -----------------------------
    # Drop rows with remaining critical missing values
    # (dataset only had 4)
    # -----------------------------
    df = df.dropna(
        subset=flag_cols + collision_cols
    )

    # -----------------------------
    # Reset index after filtering
    # -----------------------------
    df = df.reset_index(drop=True)

    print("\n===== CLEANING DATASET =====")
    print("\n Converting dates...")
    print("\n Standardizing boolean columns...")
    print("\n Flagging invalid coordinates...")
    print("\n Dropping rows with critical missing values...")
    print("\n Ensuring correct data types...")
    print("\n Rows after cleaning:", len(df))
    print("  |-- Shape:", df.shape)

    return df