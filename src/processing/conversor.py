import numpy as np

class DensityConverter:
    def __init__(self):
        # TABELA DE REFERÊNCIA DE ALTA PRECISÃO (CALIBRADA COM A LEGENDA)
        # Formato: (Valor de Densidade, (Blue, Green, Red))
        # O OpenCV lê como BGR, então a ordem das cores abaixo já está invertida para funcionar.
        self.reference = [
            (100.0, (20, 0, 80)),    # Vinho Escuro (Topo da escala - Máximo tráfego)
            (50.0,  (10, 0, 130)),   # Roxo
            (20.0,  (10, 0, 190)),   # Vermelho Escuro
            (10.0,  (20, 30, 230)),  # Vermelho Vivo
            (5.0,   (40, 80, 255)),  # Laranja
            (2.0,   (80, 150, 255)), # Amarelo Alaranjado
            (1.0,   (120, 200, 255)),# Amarelo Ouro
            (0.5,   (160, 230, 250)),# Amarelo Pálido
            (0.2,   (190, 240, 230)),# Verde Água
            (0.1,   (205, 230, 210)),# Cinza Esverdeado
            (0.0,   (0, 0, 0))       # Preto ou Fundo (Sem tráfego)
        ]
        self.cache = {}

    def _color_distance(self, c1, c2):
        # Calcula a diferença matemática entre duas cores
        return (c1[0]-c2[0])**2 + (c1[1]-c2[1])**2 + (c1[2]-c2[2])**2

    def get_density_from_color(self, bgr_tuple):
        """Traduz uma cor BGR para um valor numérico real."""
        # 1. Verifica se já calculamos essa cor antes (Cache para velocidade)
        if bgr_tuple in self.cache:
            return self.cache[bgr_tuple]

        # 2. Se for quase preto, é zero.
        if sum(bgr_tuple) < 30: 
            return 0.0

        # 3. Matemática: Acha os 2 pontos da legenda mais próximos dessa cor
        distances = []
        for val, ref_bgr in self.reference:
            dist = self._color_distance(bgr_tuple, ref_bgr)
            distances.append((dist, val))
        
        distances.sort(key=lambda x: x[0])
        
        d1, val1 = distances[0] # O vizinho mais próximo
        d2, val2 = distances[1] # O segundo mais próximo

        # 4. Interpolação (Regra de três ponderada)
        if d1 == 0:
            res = val1
        else:
            weight_total = d1 + d2
            if weight_total == 0: res = val1
            else:
                # Quanto menor a distância, maior o peso
                res = (val1 * d2 + val2 * d1) / weight_total

        self.cache[bgr_tuple] = res
        return res

    def process_image(self, img_bgr):
        """Transforma a imagem inteira em uma matriz de números reais."""
        # Pega todas as cores únicas da imagem para não processar pixel por pixel repetido
        flat_img = img_bgr.reshape(-1, 3)
        unique_colors = np.unique(flat_img, axis=0)
        
        color_map = {}
        
        # Cria o dicionário de tradução
        for color in unique_colors:
            # Converte para int nativo do Python para evitar erros de soma
            color_tuple = tuple(map(int, color)) 
            density = self.get_density_from_color(color_tuple)
            color_map[color_tuple] = density

        # Cria a matriz final
        density_matrix = np.zeros((img_bgr.shape[0], img_bgr.shape[1]), dtype=np.float32)

        # Preenche a matriz rapidamente
        for color_arr in unique_colors:
            color_tuple = tuple(map(int, color_arr))
            val = color_map[color_tuple]
            
            if val > 0:
                mask = np.all(img_bgr == color_arr, axis=-1)
                density_matrix[mask] = val
                
        return density_matrix