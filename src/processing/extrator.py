import cv2
import pandas as pd
import os
import re
import numpy as np

# Mantive as importações apontando para a pasta 'processing' para evitar erros de módulo
from conversor import DensityConverter
from geo_utils import geo_to_xyz_vectorized, pixels_to_latlon_vectorized, xyz_to_geo, calculate_pixel_area_vectorized

class ArcticRouteAnalyzer:
    def __init__(self, input_folder):
        self.input_folder = input_folder
        self.results = []
        self.converter = DensityConverter()

    def _extract_date_from_filename(self, filename):
        match = re.search(r'(\d{4})_(\d{2})', filename)
        if match:
            return int(match.group(1)), int(match.group(2))
        return None, None

    def analyze_image(self, image_path):
        img = cv2.imread(image_path)
        if img is None: return None

        density_matrix = self.converter.process_image(img)
        navigable_pixels = np.count_nonzero(density_matrix)

        if navigable_pixels > 0:
            # 1. Identifica os pixéis com navegação (linhas=Y, colunas=X)
            rows, cols = np.where(density_matrix > 0)
            densities = density_matrix[rows, cols]

            # 2. CÁLCULO DE ÁREA REAL NO ELIPSOIDE
            pixel_areas_m2 = calculate_pixel_area_vectorized(cols, rows)
            pixel_areas_km2 = pixel_areas_m2 / 1_000_000
            
            total_area_km2 = np.sum(pixel_areas_km2)
            
            # =======================================================
            # NOVO: VOLUME REAL E CENTROIDE PONDERADOS PELA ÁREA
            # =======================================================
            # Multiplica a intensidade da cor (densidade) pela área real do pixel (km²)
            pesos = densities * pixel_areas_km2
            
            # O Volume Real agora é a soma dessa multiplicação (Tráfego Físico Real)
            real_volume = np.sum(pesos)
            
            # A densidade média é o Volume Real dividido pela Área Total Navegável
            mean_density = real_volume / total_area_km2

            # =======================================================
            # CÁLCULO DE CENTRÓIDE (Usando os novos 'pesos')
            # =======================================================
            lats, lons = pixels_to_latlon_vectorized(cols, rows)
            X, Y, Z = geo_to_xyz_vectorized(lats, lons)

            peso_total = np.sum(pesos)
            centroid_x_geo = np.sum(X * pesos) / peso_total
            centroid_y_geo = np.sum(Y * pesos) / peso_total
            centroid_z_geo = np.sum(Z * pesos) / peso_total

            c_lat, c_lon = xyz_to_geo(centroid_x_geo, centroid_y_geo, centroid_z_geo)
        else:
            real_volume = 0.0
            total_area_km2 = 0.0
            mean_density = 0.0
            c_lat, c_lon = 0.0, 0.0

        return {
            "real_volume": real_volume,
            "navigable_pixels": navigable_pixels,
            "total_area_km2": total_area_km2,
            "mean_real_density": mean_density,
            "centroid_lat": c_lat,
            "centroid_lon": c_lon
        }

    def process_folder(self):
        print(f"Iniciando processamento científico em: {self.input_folder}")
        files = sorted(os.listdir(self.input_folder))

        for filename in files:
            if not filename.endswith(".png"): continue
            
            year, month = self._extract_date_from_filename(filename)
            if year is None: continue

            print(f"Processando {year}-{month:02d}...", end=" ")
            
            filepath = os.path.join(self.input_folder, filename)
            metrics = self.analyze_image(filepath)

            if metrics:
                metrics["year"] = year
                metrics["month"] = month
                self.results.append(metrics)
                # O log agora reflete a grandeza física
                print(f"Volume Físico: {metrics['real_volume']:,.2f} | Área: {metrics['total_area_km2']:,.2f} km²")

    def save_results(self, output_csv):
        df = pd.DataFrame(self.results)
        df = df.sort_values(by=["year", "month"])
        df.to_csv(output_csv, index=False)
        print(f"\nSUCESSO! Novos dados salvos em '{output_csv}'.")

if __name__ == "__main__":
    analyzer = ArcticRouteAnalyzer("../mapas_artico_historico")
    analyzer.process_folder()
    analyzer.save_results("dados_artico_real_com_area.csv")