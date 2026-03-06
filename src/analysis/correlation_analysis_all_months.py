import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from scipy.stats import linregress
import os

from data.data_loader import load_arctic_data
from config.config import DATA_REAL_FILE, OUTPUT_PLOTS_DIR, DATA_ICE_FOLDER


def run_correlation_all_months():
    print("\n=== CORRELATION ANALYSIS (ALL MONTHS, EXCEPT 2011) ===")

    # ===============================
    # Load datasets
    # ===============================
    df_traffic = pd.read_csv(DATA_REAL_FILE)
    df_ice = load_arctic_data(DATA_ICE_FOLDER)

    # ===============================
    # Ensure correct dtypes
    # ===============================
    df_traffic["year"] = df_traffic["year"].astype(int)
    df_traffic["month"] = df_traffic["month"].astype(int)

    df_ice["year"] = df_ice["year"].astype(int)
    df_ice["month"] = df_ice["month"].astype(int)

    # ===============================
    # Filter out 2011
    # ===============================
    df_traffic = df_traffic[df_traffic["year"] != 2011]
    df_ice = df_ice[df_ice["year"] != 2011]

    # ===============================
    # Merge datasets
    # ===============================
    df = pd.merge(
        df_traffic,
        df_ice,
        on=["year", "month"],
        how="inner"
    )

    print(f"Records used: {len(df)}")

    # ===============================
    # Statistics
    # ===============================
    x = df["extent"]
    y = df["real_volume"]

    slope, intercept, r, p, _ = linregress(x, y)
    r2 = r ** 2

    p_text = "p < 0.001" if p < 0.001 else f"p = {p:.3f}"

    # ===============================
    # Plot
    # ===============================
    sns.set_theme(style="whitegrid")
    plt.figure(figsize=(10, 6))

    sns.regplot(
        x=x,
        y=y,
        scatter_kws={"alpha": 0.6},
        line_kws={"color": "red", "linewidth": 2},
    )

    title = "Correlation: Sea Ice Retreat vs. Maritime Activity (2012–2024)"
    subtitle = f"Pearson r = {r:.2f} | R² = {r2:.2f} | {p_text}"
    plt.title(f"{title}\n{subtitle}", fontsize=14)
    plt.xlabel("Sea Ice Extent (Million km²)")
    plt.ylabel("Real Traffic Index")

    os.makedirs(OUTPUT_PLOTS_DIR, exist_ok=True)
    output = os.path.join(OUTPUT_PLOTS_DIR, "correlation_all_months.png")

    plt.tight_layout()
    plt.savefig(output, dpi=300)
    plt.show()

    print(f"✔ Plot saved: {output}")


if __name__ == "__main__":
    run_correlation_all_months()
