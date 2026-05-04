import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from plots.heatmap import plot_navigation_heatmap
from plots.polar_map import plot_polar_map  

# ==========================
# CONFIGURAÇÕES
# ==========================
# Use o nome do arquivo que você salvou na extração anterior
DATA_FILE = "data/dados_artico_real.csv" 
OUTPUT_DIR = "outputs/plots"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ==========================
# LOAD DATA
# ==========================
print("Carregando dados validados...")
df = pd.read_csv(DATA_FILE)

# ==========================
# PLOT 1 — HEATMAP (Densidade de Navegação)
# ==========================
print("Gerando Heatmap...")
plot_navigation_heatmap(
    df=df,
    output_path=os.path.join(OUTPUT_DIR, "heatmap_navegacao_artico.png")
)

# ==========================
# PREPARAÇÃO PARA MAPAS POLARES
# ==========================
print("Preparando dados geográficos...")
# Identifica o mês de pico (setembro geralmente) para ver o degelo máximo
peak_month = df.groupby("month")["real_volume"].mean().idxmax()
df_peak = df[df["month"] == peak_month].sort_values("year").copy()

# Mapeamento para os scripts de plotagem existentes
df_peak["lon_final"] = df_peak["centroid_lon"]
df_peak["lat_final"] = df_peak["centroid_lat"]

# ==========================
# PLOT 2 — MAPA POLAR (Deslocamento do Centro de Gravidade)
# ==========================
print(f"Gerando Mapa Polar (Mês {peak_month:02d})...")
plot_polar_map(
    df=df_peak,
    title=f"Displacement of Navigable Center of Gravity ({df_peak.year.min()}–{df_peak.year.max()})",
    output_path=os.path.join(OUTPUT_DIR, "mapa_polar_historico.png")
)

# ==========================
# PLOT 3 — COMPARATIVO 2012 vs 2024
# ==========================
print("Gerando Comparativo 2012 vs 2024...")
df_compare = df_peak[df_peak["year"].isin([2012, 2024])]
plot_polar_map(
    df=df_compare,
    title="Comparison: 2012 vs 2024 (Peak Navigation)",
    output_path=os.path.join(OUTPUT_DIR, "mapa_polar_comparativo.png")
)

# ==========================
# PLOT 4 — NOVO: EVOLUÇÃO DA ÁREA REAL (Série Temporal)
# ==========================
print("Gerando Gráfico de Evolução da Área Real...")
plt.figure(figsize=(12, 6))
sns.set_style("whitegrid")

# Criamos um gráfico de linha mostrando a área navegável no mês de pico
sns.lineplot(data=df_peak, x="year", y="total_area_km2", marker='o', color='royalblue', linewidth=2.5)

plt.title(f"Growth of Navigable Arctic Area - Month {peak_month:02d} (Real Geodesic Area)", fontsize=14)
plt.ylabel("Total Area (km²)", fontsize=12)
plt.xlabel("Year", fontsize=12)
plt.tight_layout()

plt.savefig(os.path.join(OUTPUT_DIR, "evolucao_area_real.png"), dpi=300)
plt.close()

print("\n✅ PROCESSAMENTO COMPLETO!")
print(f"Arquivos salvos em: {os.path.abspath(OUTPUT_DIR)}")