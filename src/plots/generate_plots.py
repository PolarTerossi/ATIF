import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import linregress

# ==========================
# IMPORTAÇÕES CUSTOMIZADAS
# ==========================
from plots.heatmap import plot_navigation_heatmap
from plots.polar_map import plot_polar_map  
from data.data_loader import load_arctic_data
from config.config import DATA_ICE_FOLDER # Necessário para carregar os dados de gelo

# ==========================
# CONFIGURAÇÕES
# ==========================
# Use o nome do arquivo que você salvou na extração anterior
DATA_FILE = "data/dados_artico_real.csv" 
OUTPUT_DIR = "outputs/plots"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ==========================
# LOAD DATA (TRÁFEGO)
# ==========================
print("Carregando dados de tráfego validados...")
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
# PLOT 4 — EVOLUÇÃO DA ÁREA REAL (Série Temporal)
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

# ==========================
# PLOT 5 — CORRELAÇÃO: DEGELO VS ATIVIDADE (TODOS OS MESES)
# ==========================
print("Gerando Gráfico de Correlação (Sea Ice vs Traffic)...")

# Carrega os dados de gelo usando o caminho do config
df_ice = load_arctic_data(DATA_ICE_FOLDER)

# Cria uma cópia do dataframe de tráfego para não alterar os dados originais
df_traffic_corr = df.copy()

# Garante os tipos de dados corretos
df_traffic_corr["year"] = df_traffic_corr["year"].astype(int)
df_traffic_corr["month"] = df_traffic_corr["month"].astype(int)

df_ice["year"] = df_ice["year"].astype(int)
df_ice["month"] = df_ice["month"].astype(int)

# Filtra o ano de 2011 em ambos
df_traffic_corr = df_traffic_corr[df_traffic_corr["year"] != 2011]
df_ice = df_ice[df_ice["year"] != 2011]

# Realiza o Merge
df_merged = pd.merge(
    df_traffic_corr,
    df_ice,
    on=["year", "month"],
    how="inner"
)

print(f"Registros usados na correlação: {len(df_merged)}")

# Estatísticas
x = df_merged["extent"]
y = df_merged["real_volume"]

slope, intercept, r, p, _ = linregress(x, y)
r2 = r ** 2

p_text = "p < 0.001" if p < 0.001 else f"p = {p:.3f}"

# Plotagem da Correlação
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

plt.tight_layout()
corr_output_path = os.path.join(OUTPUT_DIR, "correlation_all_months.png")
plt.savefig(corr_output_path, dpi=300)
plt.close()

print(f"✔ Correlação salva: {corr_output_path}")

# ==========================
# FINALIZAÇÃO
# ==========================
print("\n✅ PROCESSAMENTO COMPLETO!")
print(f"Arquivos salvos em: {os.path.abspath(OUTPUT_DIR)}")