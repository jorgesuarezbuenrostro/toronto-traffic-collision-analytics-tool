from pathlib import Path
import pandas as pd
import os
from data_pipeline.analytics_core import clean_data, load_data, basic_eda
from data_pipeline.time_processing import identify_time_columns, standardize_time_fields, validate_time_fields

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "Traffic_Collisions_Open_Data.csv")


def main():

    df = load_data(DATA_PATH)
    basic_eda(df) 
    df = clean_data(df)

    time_cols = identify_time_columns(df)
    print("\n===== TIME COLUMNS DETECTED =====")
    print(time_cols)

    df = standardize_time_fields(df)

    validation = validate_time_fields(df)

    print("\n===== TIME VALIDATION SUMMARY =====")
    print(validation)

    print("\n===== TIME FIELDS SAMPLE =====")
    print(
        df[
            [
                "OCC_DATE",
                "OCC_MONTH",
                "OCC_DOW",
                "OCC_YEAR",
                "OCC_HOUR",
                "OCC_HOUR_STD",
                "IS_WEEKEND",
            ]
        ].head()
    )


if __name__ == "__main__":
    main()
