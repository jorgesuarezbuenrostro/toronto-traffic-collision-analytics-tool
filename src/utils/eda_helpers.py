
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
