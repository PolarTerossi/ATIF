BBOX_LIMIT = 3_000_000
IMG_WIDTH = 2048
IMG_HEIGHT = 2048
PROJECTION_CODE = 3995

METERS_PER_PIXEL_X = (BBOX_LIMIT * 2) / IMG_WIDTH
METERS_PER_PIXEL_Y = (BBOX_LIMIT * 2) / IMG_HEIGHT

from pathlib import Path

# Caminho base do projeto (src/)
BASE_DIR = Path(__file__).resolve().parents[1]

# Arquivo de dados reais
DATA_REAL_FILE = BASE_DIR / "data" / "dados_artico_real.csv"

# Diretório de saída dos plots
OUTPUT_PLOTS_DIR = BASE_DIR / "outputs" / "plots"
OUTPUT_PLOTS_DIR.mkdir(parents=True, exist_ok=True)

# Dados de gelo (NSIDC processado)
DATA_ICE_FILE = BASE_DIR / "data" / "dados_artico_real.csv"
DATA_ICE_FOLDER = "data/dados_gelo"

# Diretório dos mapas AIS históricos
AIS_MAPS_DIR = "../mapas_artico_historico"

