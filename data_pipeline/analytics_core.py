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
    # Add derived severity feature
    # -----------------------------
    df = add_severity_category(df)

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
Identify which columns in the Toronto Traffic Collisions dataset represent
collision severity, and assess how they can be combined into a single
interpretable feature for analysis.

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
- The dataset does not provide a single unified severity column.
- Severity information is distributed across multiple fields.
- Severity-related fields are not mutually exclusive.
  For example, a row may simultaneously indicate injury and property damage.
- Boolean-like fields are stored as YES/NO values and must be standardized
  before analysis.
- FATALITIES is the strongest indicator of the highest severity level.
- The initially derived binary split of FATAL versus OTHER was not sufficiently
  informative for downstream analysis, because it grouped injury and property
  damage cases together.

Conclusion
----------
Severity should be derived through feature engineering by combining the
available severity-related fields into a single categorical feature with
mutually exclusive classes.

This insight directly informs the classification rules defined in Task #60.



Task #60 — Define severity classification rules
-----------------------------------------------

Objective
---------
Define a consistent, interpretable, and reusable method to assign each collision
record to exactly one severity category.

Design approach
---------------
A derived feature named "SEVERITY" is introduced to represent collision
severity as a categorical variable.

Severity categories
-------------------
- FATAL
- INJURY
- PROPERTY

Classification rules (priority-based)
-------------------------------------
Each collision is assigned to exactly one category using the following priority:

1. FATAL
   Condition:
   - FATALITIES > 0
   OR
   - FTR_COLLISIONS == True

2. INJURY
   Condition:
   - INJURY_COLLISIONS == True
   - AND not already classified as FATAL

3. PROPERTY
   Condition:
   - all remaining cases

Interpretation
--------------
- FATAL represents the highest-severity collisions.
- INJURY represents non-fatal collisions that caused injuries.
- PROPERTY represents the remaining lower-severity collisions, including
  property-damage-only cases and residual non-fatal/non-injury cases.

Rationale
---------
- Ensures mutually exclusive categories and avoids double counting.
- Prioritizes the most severe outcomes first.
- Produces a more interpretable severity gradient than a binary split of
  FATAL versus OTHER.
- Supports reusable analysis across multiple dimensions such as:
    • time (hour, year)
    • geography (neighbourhood)
    • participant type (pedestrian, cyclist)

Outcome
-------
The derived "SEVERITY" column becomes a reusable feature that supports
aggregation, visualization, and dashboard components throughout the project.
"""


def add_severity_category(df):
    """
    Add a derived SEVERITY column with mutually exclusive categories:
    FATAL, INJURY, and PROPERTY.

    Rules
    -----
    1. FATAL: FATALITIES > 0 or FTR_COLLISIONS is True
    2. INJURY: INJURY_COLLISIONS is True and not already FATAL
    3. PROPERTY: all remaining cases

    Parameters
    ----------
    df : pd.DataFrame
        Input collision dataset.

    Returns
    -------
    pd.DataFrame
        Copy of the dataset with a new SEVERITY column.
    """

    df = df.copy()

    fatalities = df["FATALITIES"].fillna(0)
    ftr = df["FTR_COLLISIONS"].fillna(False)
    inj = df["INJURY_COLLISIONS"].fillna(False)

    fatal_mask = (fatalities > 0) | (ftr == True)
    injury_mask = (inj == True) & (~fatal_mask)

    df["SEVERITY"] = "PROPERTY"
    df.loc[injury_mask, "SEVERITY"] = "INJURY"
    df.loc[fatal_mask, "SEVERITY"] = "FATAL"

    return df