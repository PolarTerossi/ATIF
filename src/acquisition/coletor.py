import requests
import os
import time
from datetime import date
# 'dateutil' facilita muito pular de mês em mês.
# Se não tiver, instale: pip install python-dateutil
from dateutil.relativedelta import relativedelta

# ======================
# CONFIGURAÇÃO GERAL
# ======================
BASE_URL = "https://gmtds.maplarge.com/ogc/ais:density/wms?"
LAYER = "ais:density"
CRS = "EPSG:3995"     # Projeção polar estereográfica do Ártico

# BBOX mantido (raio de 3000km do polo)
BBOX = (-3000000, -3000000, 3000000, 3000000)

# --- CORREÇÃO DE PARÂMETROS CRÍTICOS (Para evitar erro 400) ---
# Reduzido de 6000 para 2048. Servidores WMS raramente aceitam 6000px.
WIDTH, HEIGHT = 2048, 2048
# Alterado de "greyscale" para vazio (padrão). Estilos errados quebram o WMS.
STYLE = ""

# Configuração de Pastas e Datas
OUTPUT_DIR = "mapas_artico_historico"
os.makedirs(OUTPUT_DIR, exist_ok=True) # Cria a pasta se não existir

START_DATE = date(2010, 1, 1) # Começo da coleta
# Define o fim como o primeiro dia do mês atual
END_DATE = date.today().replace(day=1)

# ======================
# FUNÇÃO DE DOWNLOAD
# ======================
def baixar_mapa_mensal(ano, mes, pasta_destino):
    # Formata a data para o padrão WMS (YYYY-MM-DDTHH:MM:SSZ)
    time_str = f"{ano}-{mes:02d}-01T00:00:00Z"
    filename = f"ais_artico_{ano}_{mes:02d}.png"
    filepath = os.path.join(pasta_destino, filename)

    # Verifica se já baixou para não repetir
    if os.path.exists(filepath):
        print(f"Aviso: {filename} já existe. Pulando.")
        return True

    print(f"Processando: {time_str}...")

    params = {
        "SERVICE": "WMS",
        "VERSION": "1.3.0",
        "REQUEST": "GetMap",
        "LAYERS": LAYER,
        "STYLES": STYLE,
        "CRS": CRS,
        "BBOX": ",".join(map(str, BBOX)),
        "WIDTH": str(WIDTH),
        "HEIGHT": str(HEIGHT),
        "FORMAT": "image/png",
        "TIME": time_str,
        "TRANSPARENT": "TRUE", # Útil para sobrepor mapas depois
        "BGCOLOR": "0x000000" # Força fundo preto se não houver dados
    }

    try:
        # Timeout maior para garantir
        resp = requests.get(BASE_URL, params=params, timeout=60)

        # Verifica se o servidor retornou um erro HTTP (400, 404, 500)
        resp.raise_for_status()

        # VERIFICAÇÃO CRÍTICA: Garante que o que voltou é uma imagem e não um erro em texto XML
        content_type = resp.headers.get('Content-Type', '')
        if 'image' not in content_type:
             # Se não for imagem, o servidor mandou uma mensagem de erro no corpo
             raise Exception(f"Servidor não retornou imagem. Tipo: {content_type}. Msg: {resp.text[:200]}")

        # Salva a imagem
        with open(filepath, "wb") as f:
            f.write(resp.content)
        print(f"  -> Sucesso! Salvo em {filename} ({len(resp.content)/1024:.1f} KB)")
        return True

    except requests.exceptions.HTTPError as e:
        # Se der Erro 400, tenta mostrar a mensagem do servidor para debug
        print(f"  -> ERRO HTTP: {e}")
        if e.response is not None and 'text' in e.response.headers.get('Content-Type', ''):
             print(f"     Detalhe do servidor: {e.response.text[:300]}")
        return False
    except Exception as e:
        print(f"  -> ERRO GERAL: {e}")
        return False

# ======================
# LOOP PRINCIPAL
# ======================
print(f"Iniciando coleta de {START_DATE.strftime('%Y-%m')} até {END_DATE.strftime('%Y-%m')}")
print(f"Resolução: {WIDTH}x{HEIGHT}px. Pasta de saída: {OUTPUT_DIR}/")
print("-" * 50)

current_date = START_DATE
sucessos = 0
falhas = 0

while current_date <= END_DATE:
    year = current_date.year
    month = current_date.month

    if baixar_mapa_mensal(year, month, OUTPUT_DIR):
        sucessos += 1
        # IMPORTANTE: Pausa para ser educado com o servidor e evitar bloqueio
        time.sleep(2)
    else:
        falhas += 1
        print(f"Aviso: Falha ao obter dados para {year}-{month:02d}. Pode não haver dados disponíveis nesta data.")
        time.sleep(1) # Pausa menor em caso de erro

    # Avança um mês usando relativedelta
    current_date += relativedelta(months=1)

print("-" * 50)
print(f"Concluído. Sucessos: {sucessos}, Falhas/Pulados: {falhas}")
print(f"Imagens salvas em: {os.path.abspath(OUTPUT_DIR)}")