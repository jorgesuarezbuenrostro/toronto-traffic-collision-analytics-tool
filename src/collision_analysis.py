"""Collision analysis utilities.

This module contains helper functions used by analytics workflows.

The functions here are intentionally lightweight and designed to be
unit-tested as part of a Test-Driven Development workflow.
"""

from __future__ import annotations

import pandas as pd


def count_collisions_by_hour(df: pd.DataFrame, hour_column: str = "OCC_HOUR") -> pd.Series:
    """Count collisions grouped by hour.

    Parameters
    ----------
    df:
        DataFrame containing collision records.
    hour_column:
        Name of the column with the hour of collision.

    Returns
    -------
    pd.Series
        Series indexed by hour with collision counts.
    """

    if hour_column not in df.columns:
        raise ValueError(f"Column '{hour_column}' is not present in the DataFrame")

    return df[hour_column].value_counts().sort_index()
