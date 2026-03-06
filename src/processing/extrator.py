import cv2
import pandas as pd
import os
import re
import numpy as np
from processing.conversor import DensityConverter

class ArcticRouteAnalyzer:
    def __init__(self, input_folder):
        self.input_folder = input_folder
        self.results = []
        self.converter = DensityConverter() # Carrega a tabela de cores

    def _extract_date_from_filename(self, filename):
        # Tenta achar datas no formato YYYY_MM
        match = re.search(r'(\d{4})_(\d{2})', filename)
        if match:
            return int(match.group(1)), int(match.group(2))
        return None, None

    def analyze_image(self, image_path):
        # Carrega a imagem COLORIDA (importante para diferenciar as cores da legenda)
        img = cv2.imread(image_path)
        if img is None: return None

        # --- AQUI ESTÁ A MUDANÇA ---
        # Converte a imagem visual para Matriz de Dados Científicos
        density_matrix = self.converter.process_image(img)
        # ---------------------------

        # Soma total da densidade real (Navios x Densidade)
        real_volume = np.sum(density_matrix)

        # Conta quantos pixels têm alguma atividade (Área navegável)
        navigable_pixels = np.count_nonzero(density_matrix)

        # Densidade Média (Volume / Área)
        mean_density = real_volume / navigable_pixels if navigable_pixels > 0 else 0

        return {
            "real_volume": real_volume,
            "navigable_area": navigable_pixels,
            "mean_real_density": mean_density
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
                print(f"Volume Real: {metrics['real_volume']:.2f}")

    def save_results(self, output_csv):
        df = pd.DataFrame(self.results)
        df = df.sort_values(by=["year", "month"])
        df.to_csv(output_csv, index=False)
        print(f"\nSUCESSO! Novos dados salvos em '{output_csv}'.")

if __name__ == "__main__":
    # Certifique-se que o nome da pasta das imagens está correto aqui
    analyzer = ArcticRouteAnalyzer("../mapas_artico_historico")
    analyzer.process_folder()
    
    # Salva em um arquivo DIFERENTE para não estragar o anterior
    analyzer.save_results("dados_artico_real.csv")