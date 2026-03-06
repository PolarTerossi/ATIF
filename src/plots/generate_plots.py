import os
import pandas as pd

from plots.heatmap import plot_navigation_heatmap
from plots.polar_map import plot_polar_map  
from processing.geo_utils import pixels_to_latlon

# ==========================
# CONFIGURAÇÕES
# ==========================
DATA_FILE = "dados_artico_real.csv"
OUTPUT_DIR = "outputs/plots"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ==========================
# LOAD DATA
# ==========================
print("Carregando dados...")
df = pd.read_csv(DATA_FILE)

# ==========================
# PLOT 1 — HEATMAP
# ==========================
print("Gerando Heatmap...")
plot_navigation_heatmap(
    df=df,
    output_path=os.path.join(OUTPUT_DIR, "heatmap_navegacao_artico.png")
)

# ==========================
# PREPARAÇÃO GEOGRÁFICA
# ==========================
print("Preparando dados geográficos...")

peak_month = df.groupby("month")["real_volume"].mean().idxmax()
df_peak = df[df["month"] == peak_month].sort_values("year")

lon, lat = pixels_to_latlon(df_peak)
df_peak["lon_final"] = lon
df_peak["lat_final"] = lat

# ==========================
# PLOT 2 — MAPA POLAR (TODOS OS ANOS)
# ==========================
print("Gerando Mapa Polar (todos os anos)...")

plot_polar_map(
    df=df_peak,
    title=f"Center of Gravity Displacement ({df_peak.year.min()}–{df_peak.year.max()})",
    output_path=os.path.join(OUTPUT_DIR, "mapa_polar_todos_anos.png")
)

# ==========================
# PLOT 3 — COMPARAÇÃO TEMPORAL
# ==========================
print("Gerando Mapa Comparativo (2012 vs 2024)...")

df_compare = df_peak[df_peak["year"].isin([2012, 2024])]

plot_polar_map(
    df=df_compare,
    title="Displacement Comparison: 2012 vs 2024",
    output_path=os.path.join(OUTPUT_DIR, "mapa_polar_2012_vs_2024.png")
)

print("\n✅ TODOS OS PLOTS GERADOS COM SUCESSO")
