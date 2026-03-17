"""
analytics_core.py
=================

Core analytics utilities for the Toronto Traffic Collision Analytics Tool.

This module provides reusable data processing, filtering, and aggregation
functions used across multiple analysis stories in the project. The goal is to
centralize common operations so that analytics logic remains modular, reusable,
and easy to maintain.

The functions in this module operate on pandas DataFrames and return either
cleaned data or aggregated outputs that can be directly used for analysis,
visualization, or dashboard components.

Functions
---------

load_data(file_path)
    Loads the traffic collision dataset from a CSV file into a pandas DataFrame.

clean_data(df)
    Cleans the raw dataset by:
    - converting date fields to datetime
    - standardizing YES/NO indicator columns to boolean
    - handling missing values
    - preparing the dataset for analysis.

aggregate_metrics(df, group_cols, aggregations, sort_by=None, ascending=False)
    Generic aggregation utility used to compute grouped statistics such as
    collision counts, fatalities, or other metrics.

    Example use cases:
    - collisions by hour
    - collisions by neighbourhood
    - yearly collision trends
    - severity analysis

apply_filters(df, filters)
    Applies one or more column filters to the dataset.

    Example use cases:
    - pedestrian-involved collisions
    - cyclist collisions
    - filtering by neighbourhood
    - filtering by year

filter_by_range(df, column, min_value=None, max_value=None)
    Filters rows using a numeric or date range.

    Example use cases:
    - selecting collisions between two years
    - filtering hours of the day
    - selecting a time window for analysis

get_top_n(df, column, n=10)
    Returns the top N rows based on a specified column value.

    Example use cases:
    - neighbourhoods with the most collisions
    - hours with the highest collision counts
    - areas with the most fatalities


Design Principles
-----------------
This module follows several design principles aligned with the project
requirements:

1. Modularity
   Each function performs a single responsibility.

2. Reusability
   Generic helpers are used instead of building many specialized functions.

3. Composability
   Functions can be combined to build higher-level analytics.

4. Clean separation of concerns
   Data loading, cleaning, filtering, and aggregation are separated from
   visualization or dashboard logic.

Typical workflow
----------------

    df = load_data(path)
    df = clean_data(df)

    filtered = apply_filters(df, {"PEDESTRIAN": True})

    results = aggregate_metrics(
        filtered,
        group_cols=["OCC_HOUR"],
        aggregations={"collision_count": ("OBJECTID", "count")}
    )

The resulting dataframe can then be used for visualization or dashboard
components.
"""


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


def aggregate_metrics(
    df,
    group_cols,
    aggregations,
    sort_by=None,
    ascending=False
):
    """
    Generic aggregation helper.

    Parameters
    ----------
    df : pd.DataFrame
        Dataset to aggregate.

    group_cols : list[str]
        Columns used for grouping.

    aggregations : dict
        Dictionary defining output columns and aggregation rules.
        Example:
        {
            "collision_count": ("OBJECTID", "count"),
            "fatalities": ("FATALITIES", "sum")
        }

    sort_by : str, optional
        Column to sort results by.

    ascending : bool
        Sorting direction.

    Returns
    -------
    pd.DataFrame
        Aggregated dataframe.
    """

    result = (
        df.groupby(group_cols)
        .agg(**aggregations)
        .reset_index()
    )

    if sort_by:
        result = result.sort_values(sort_by, ascending=ascending)

    return result

def apply_filters(df, filters):
    """
    Apply multiple filters to a dataframe.

    Parameters
    ----------
    df : pd.DataFrame
        Dataset to filter.

    filters : dict
        Dictionary defining column filters.

        Example:
        {
            "PEDESTRIAN": True,
            "OCC_YEAR": 2023
        }

    Returns
    -------
    pd.DataFrame
        Filtered dataframe.
    """

    filtered_df = df.copy()

    for col, value in filters.items():
        filtered_df = filtered_df[filtered_df[col] == value]

    return filtered_df


def filter_by_range(df, column, min_value=None, max_value=None):
    """
    Filter dataframe by numeric range.
    """

    filtered = df.copy()

    if min_value is not None:
        filtered = filtered[filtered[column] >= min_value]

    if max_value is not None:
        filtered = filtered[filtered[column] <= max_value]

    return filtered


def get_top_n(df, column, n=10):
    """
    Return top N rows based on a column.
    """

    return df.sort_values(column, ascending=False).head(n)


"""
Task #59 — Inspect severity-related dataset fields
--------------------------------------------------

Objective
---------
Identify and understand which columns in the Toronto Traffic Collisions dataset
represent collision severity, and assess their structure, consistency, and
suitability for analysis.

Fields analyzed
---------------
- FATALITIES (int)
    Number of fatalities recorded in the collision.

- FTR_COLLISIONS (boolean-like: YES/NO)
    Indicates whether the collision is classified as fatal.

- INJURY_COLLISIONS (boolean-like: YES/NO)
    Indicates whether the collision involved injuries.

- PD_COLLISIONS (boolean-like: YES/NO)
    Indicates whether the collision resulted in property damage only.

Key observations
----------------
- There is no single unified "severity" column in the dataset.
- Severity information is distributed across multiple columns.
- Columns are not mutually exclusive (e.g., a collision may be marked as both
  injury and property damage).
- Boolean-like fields are stored as strings ("YES"/"NO") and must be standardized.
- The FATALITIES column provides a numeric measure and is the most reliable
  indicator of fatal severity.

Conclusion
----------
Severity must be derived through feature engineering by combining these fields
into a single, consistent categorical variable.

This insight directly informs the design of the severity classification logic
implemented in Task #60.



Task #60 — Define severity analysis rules
----------------------------------------

Objective
---------
Define a consistent and interpretable method to classify each collision into a
single severity category, enabling reliable aggregation and comparison.

Design approach
---------------
A derived feature named "SEVERITY" is introduced to represent the severity of
each collision as a categorical variable.

Severity categories
-------------------
- FATAL
- INJURY
- PROPERTY
- OTHER

Classification rules (priority-based)
-------------------------------------
Each collision is assigned to exactly one category using the following priority:

1. FATAL
   Condition:
   - FATALITIES > 0 OR
   - FTR_COLLISIONS == True

2. INJURY
   Condition:
   - INJURY_COLLISIONS == True
   - AND not already classified as FATAL

3. PROPERTY
   Condition:
   - PD_COLLISIONS == True
   - AND not classified as FATAL or INJURY

4. OTHER
   Condition:
   - All remaining cases

Rationale
---------
- Ensures mutually exclusive categories (no double counting).
- Prioritizes the most severe outcomes (fatalities first).
- Aligns with common traffic safety analysis practices.
- Enables consistent aggregation and comparison across dimensions such as:
    • time (hour, year)
    • geography (neighbourhood)
    • participant type (pedestrian, cyclist)

Outcome
-------
The derived "SEVERITY" column becomes a reusable feature that supports multiple
analytics functions and dashboard visualizations, improving modularity and
composability of the codebase.
"""

def add_severity_category(df):
    """
    Add severity classification column to dataset.
    """

    df = df.copy()

    # Handle nulls safely
    ftr = df["FTR_COLLISIONS"].fillna(False)
    inj = df["INJURY_COLLISIONS"].fillna(False)
    pd_col = df["PD_COLLISIONS"].fillna(False)
    fatalities = df["FATALITIES"].fillna(0)

    fatal_mask = (fatalities > 0) | (ftr == True)
    injury_mask = (inj == True) & (~fatal_mask)
    property_mask = (pd_col == True) & (~fatal_mask) & (~injury_mask)

    df["SEVERITY"] = "OTHER"
    df.loc[property_mask, "SEVERITY"] = "PROPERTY"
    df.loc[injury_mask, "SEVERITY"] = "INJURY"
    df.loc[fatal_mask, "SEVERITY"] = "FATAL"

    return df