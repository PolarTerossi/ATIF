import pandas as pd
import os
import glob


def load_arctic_data(folder_path):
    """
    Load and merge NSIDC monthly sea ice extent CSV files.
    Expected files: N_01_extent_v4.csv ... N_12_extent_v4.csv
    """

    csv_files = glob.glob(os.path.join(folder_path, "*.csv"))

    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {folder_path}")

    df_list = []

    for file in csv_files:
        df = pd.read_csv(file)

        # Normaliza nomes de colunas
        df.columns = df.columns.str.strip().str.lower()

        # Padroniza coluna de mês
        if "mo" in df.columns:
            df.rename(columns={"mo": "month"}, inplace=True)

        required = {"year", "month", "extent"}
        if not required.issubset(df.columns):
            raise ValueError(f"Missing required columns in {file}")

        df_list.append(df[["year", "month", "extent"]])

    df_final = pd.concat(df_list, ignore_index=True)
    df_final = df_final.sort_values(["year", "month"])

    return df_final
