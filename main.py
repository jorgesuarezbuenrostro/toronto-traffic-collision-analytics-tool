from pathlib import Path
import pandas as pd
import os
from data_pipeline.analytics_core import add_severity_category, clean_data, load_data, basic_eda
from data_pipeline.clean_analytical import clean_analytical_fields, validate_clean_analytical_fields
from data_pipeline.severity_analysis import fatal_hotspots_by_neighbourhood, severity_by_hour, severity_by_pedestrian, severity_distribution
from data_pipeline.time_processing import identify_time_columns, standardize_time_fields, validate_time_fields
from data_pipeline.collision_analysis import analyze_top_neighbourhoods_by_collision_count, analyze_collisions_by_hour
from data_pipeline.pedestrian_involvement_collisions import analyze_pedestrian_involvement
from data_pipeline.cyclist_involvement_collision import analyze_cyclist_involvement


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "Traffic_Collisions_Open_Data.csv")


def main():

    df = load_data(DATA_PATH)
    basic_eda(df)
    df = clean_data(df)
    # ==================================================
    # US5 - Clean Key Analytical Fields
    # ==================================================

    print("\n===== US5 CLEAN KEY ANALYTICAL FIELDS =====")

    df_before_us5 = df.copy()

    df = clean_analytical_fields(df)

    us5_validation = validate_clean_analytical_fields(df_before_us5, df)

    print("\n===== US5 VALIDATION SUMMARY =====")
    for key, value in us5_validation.items():
        print(f"{key}: {value}")

    print("\n===== US5 SAMPLE CHECK =====")
    print(
        df[
            [
                "NEIGHBOURHOOD_158",
                "HOOD_158",
                "LAT_WGS84",
                "LONG_WGS84",
                "HAS_VALID_COORDINATES",
            ]
        ].head()
    )

    time_cols = identify_time_columns(df)

    print("\n===== US6 STANDARDIZE TIME FIELDS FOR COLLISION =====")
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

    top_neighbourhoods = analyze_top_neighbourhoods_by_collision_count(
        df=df,
        neighbourhood_col="NEIGHBOURHOOD_158",
        collision_id_col="OBJECTID",
        top_n=10,
        exclude_placeholders=True
    )

    
    print("\n===== US7 - COLLISIONS BY HOUR =====")
    hourly_collisions = analyze_collisions_by_hour(df)
    print(hourly_collisions.to_string(index=False))


    print("\n===== US8 - TOP NEIGHBOURHOODS BY COLLISION COUNT =====")
    print(top_neighbourhoods.to_string(index=False))

    
    print("\n===== US9 - SEVERITY ANALYSIS =====")
    print(df["SEVERITY"].value_counts())
    #severity_distribution(df, plot=False)
    severity_by_hour(df, plot=False)
    severity_by_pedestrian(df, plot=False)
    fatal_hotspots_by_neighbourhood(df, plot=False)

    print("\n------ US10 - PEDESTRIAN INVOLVEMENT IN COLLISIONS ------")
    pedestrian_summary = analyze_pedestrian_involvement(df)
    print(pedestrian_summary.to_string(index=False))

    print("\n===== US11 - CYCLIST INVOLVEMENT IN COLLISIONS =====")
    cyclist_involvement_summary = analyze_cyclist_involvement(df)
    print(cyclist_involvement_summary.to_string(index=False))

if __name__ == "__main__":
    main()

