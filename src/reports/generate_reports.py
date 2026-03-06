from data.data_loader import load_arctic_data
from analysis import find_peak_month, filter_peak_month
from processing.geo_utils import pixels_to_latlon
from plots.heatmap import plot_heatmap
from plots.polar_map import plot_polar_map

df = load_arctic_data("data/processed/dados_artico_real.csv")

plot_heatmap(df)

peak = find_peak_month(df)
df_peak = filter_peak_month(df, peak)

df_peak["lon"], df_peak["lat"] = pixels_to_latlon(df_peak)

plot_polar_map(df_peak)
