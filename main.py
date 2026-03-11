from pathlib import Path
import pandas as pd
import os
from data_pipeline.analytics_core import clean_data, load_data, basic_eda

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "Traffic_Collisions_Open_Data.csv")


def main():

    df = load_data(DATA_PATH)
    basic_eda(df) 
    df = clean_data(df)
    


if __name__ == "__main__":
    main()
