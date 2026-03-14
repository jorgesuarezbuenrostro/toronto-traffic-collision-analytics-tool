import pandas as pd


def analyze_top_neighbourhoods_by_collision_count(
    df: pd.DataFrame,
    neighbourhood_col: str = "NEIGHBOURHOOD_158",
    collision_id_col: str = "OBJECTID",
    top_n: int = 10,
    exclude_placeholders: bool = True
) -> pd.DataFrame:
    if neighbourhood_col not in df.columns:
        raise KeyError(
            f"Required column '{neighbourhood_col}' not found in dataframe."
        )

    if top_n <= 0:
        raise ValueError("top_n must be greater than 0.")

    working_df = df.copy()

    working_df[neighbourhood_col] = (
        working_df[neighbourhood_col]
        .astype("string")
        .str.strip()
    )

    if exclude_placeholders:
        working_df = working_df[
            working_df[neighbourhood_col].notna()
            & (working_df[neighbourhood_col] != "")
            & (working_df[neighbourhood_col].str.upper() != "NSA")
        ].copy()
    else:
        working_df[neighbourhood_col] = working_df[neighbourhood_col].fillna("Unknown")
        working_df.loc[
            (working_df[neighbourhood_col] == "")
            | (working_df[neighbourhood_col].str.upper() == "NSA"),
            neighbourhood_col
        ] = "Unknown"

    if collision_id_col in working_df.columns:
        result = (
            working_df.groupby(neighbourhood_col)[collision_id_col]
            .count()
            .reset_index(name="Collision_Count")
        )
    else:
        result = (
            working_df.groupby(neighbourhood_col)
            .size()
            .reset_index(name="Collision_Count")
        )

    result = (
        result
        .sort_values("Collision_Count", ascending=False)
        .head(top_n)
        .rename(columns={neighbourhood_col: "Neighbourhood"})
        .reset_index(drop=True)
    )

    return result