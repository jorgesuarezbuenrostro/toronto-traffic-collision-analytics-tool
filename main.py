from pathlib import Path
import pandas as pd
import os
from src.analytics_core import load_data
from src.cleaning.general_cleaning import clean_data
from src.severity_analysis import severity_distribution
from src.pedestrian_analysis import analyze_pedestrian_involvement
from src.cyclist_analysis import analyze_cyclist_involvement


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "Traffic_Collisions_Open_Data.csv")


def main():

    df_raw = load_data(DATA_PATH)
    df_clean = clean_data(df_raw)

    print("Dataset loaded and cleaned successfully.")
    print(f"Rows: {len(df_clean)}")

    print("\nSeverity distribution:")
    print(severity_distribution(df_clean).head())

    print("\nPedestrian involvement:")
    print(analyze_pedestrian_involvement(df_clean).head())

    print("\nCyclist involvement:")
    print(analyze_cyclist_involvement(df_clean).head())


    print("\n===== PIPELINE SMOKE TEST COMPLETED SUCCESSFULLY =====")
    print("\n To launch the dashboard, run: streamlit run dashboard.py \n")

if __name__ == "__main__":
    main()

