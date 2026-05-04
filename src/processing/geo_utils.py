import sys
import os
import math
import numpy as np
from pyproj import CRS, Transformer

# TRUQUE: Faz o Python enxergar a pasta 'config' que está um nível acima
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config.config import BBOX_LIMIT, METERS_PER_PIXEL_X, METERS_PER_PIXEL_Y, PROJECTION_CODE

# Parâmetros WGS84
DATUM = {"a": 6378137.0, "f": 1/298.257223563}

# Transformer global para otimizar velocidade
transformer_to_geo = Transformer.from_crs(
    CRS.from_epsg(PROJECTION_CODE),
    CRS.from_epsg(4326),
    always_xy=True
)

def pixels_to_latlon_vectorized(x_pixels, y_pixels):
    """Converte vetores (arrays) de pixéis para Lat/Lon de uma só vez."""
    x_m = -BBOX_LIMIT + (x_pixels * METERS_PER_PIXEL_X)
    y_m = BBOX_LIMIT - (y_pixels * METERS_PER_PIXEL_Y)
    lon, lat = transformer_to_geo.transform(x_m, y_m)
    return lat, lon

def geo_to_xyz_vectorized(lat_deg, lon_deg):
    """Converte vetores de Lat/Lon para coordenadas Cartesianas (X, Y, Z) no WGS84."""
    a = DATUM["a"]
    f = DATUM["f"]
    e2 = 1 - (1 - f)**2

    lat = np.radians(lat_deg)
    lon = np.radians(lon_deg)

    N = a / np.sqrt(1 - e2 * np.sin(lat)**2)

    X = N * np.cos(lat) * np.cos(lon)
    Y = N * np.cos(lat) * np.sin(lon)
    Z = N * (1 - e2) * np.sin(lat)

    return X, Y, Z

def xyz_to_geo(X, Y, Z):
    """Converte o ponto central tridimensional de volta para Lat/Lon."""
    a = DATUM["a"]
    f = DATUM["f"]
    e2 = 1 - (1 - f)**2
    b = a * (1 - f)
    
    ep2 = (a**2 - b**2) / (b**2)

    p = math.sqrt(X**2 + Y**2)
    lon = math.atan2(Y, X)
    theta = math.atan2(Z * a, p * b)

    lat = math.atan2(
        Z + ep2 * b * math.sin(theta)**3,
        p - e2 * a * math.cos(theta)**3
    )

    return math.degrees(lat), math.degrees(lon)

def calculate_pixel_area_vectorized(x_pixels, y_pixels):
    """Calcula a área real do pixel no elipsoide corrigindo a rotação polar."""
    # 1. Coordenadas centrais do pixel atual
    lat, lon = pixels_to_latlon_vectorized(x_pixels, y_pixels)
    
    # 2. Coordenadas movendo 1 pixel para a direita (Eixo X)
    lat_x, lon_x = pixels_to_latlon_vectorized(x_pixels + 1, y_pixels)
    
    # 3. Coordenadas movendo 1 pixel para baixo (Eixo Y)
    lat_y, lon_y = pixels_to_latlon_vectorized(x_pixels, y_pixels + 1)
    
    lat_rad = np.radians(lat)
    
    # 4. Vetores de variação em radianos
    dphi_x = np.radians(lat_x) - lat_rad
    dlam_x = np.radians(lon_x) - np.radians(lon)
    dlam_x = (dlam_x + np.pi) % (2 * np.pi) - np.pi # Corrige o cruzamento do meridiano 180
    
    dphi_y = np.radians(lat_y) - lat_rad
    dlam_y = np.radians(lon_y) - np.radians(lon)
    dlam_y = (dlam_y + np.pi) % (2 * np.pi) - np.pi
    
    # 5. O Produto ΔφΔλ verdadeiro (Determinante da matriz de rotação)
    # Isso resolve o problema de os pixels estarem "tortos" em relação ao Norte!
    delta_phi_lambda = np.abs(dphi_x * dlam_y - dphi_y * dlam_x)

    # 6. Aplica a fórmula do professor
    a = DATUM["a"]
    f = DATUM["f"]
    e2 = 1 - (1 - f)**2

    sin2_lat = np.sin(lat_rad)**2
    N = a / np.sqrt(1 - e2 * sin2_lat)
    M = (a * (1 - e2)) / (1 - e2 * sin2_lat)**(1.5)

    area_m2 = M * N * np.cos(lat_rad) * delta_phi_lambda
    
    return area_m2