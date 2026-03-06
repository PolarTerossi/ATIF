import os
import glob
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image

from config.config import AIS_MAPS_DIR, OUTPUT_PLOTS_DIR

# ==========================================
# CONFIGURAÇÕES GERAIS
# ==========================================
ANO_INICIO = 2012
ANO_FIM = 2024
MES_LIMITE_2024 = 9  # até setembro

# Configuração para o mapa Relativo (Percentual)
V_LIMITE_REL = 25  # % ao ano
V_MIN_REL = -V_LIMITE_REL
V_MAX_REL = V_LIMITE_REL

# Configuração para o mapa Absoluto (Intensidade Bruta)
# Deixaremos automático ou você pode ajustar depois se ficar muito saturado
# Como é ship-hours/km², valores pequenos como 0.5 já são significativos.


# ==========================================
# FUNÇÕES AUXILIARES
# ==========================================
def carregar_imagem_como_array(caminho):
    with Image.open(caminho) as img:
        return np.array(img.convert("L"), dtype=np.float32)


def calcular_taxa_crescimento_relativa(arrays_temporais, anos):
    """
    [MÉTODO 1 - JÁ EXISTENTE]
    Calcula a taxa percentual anual (APC) usando regressão log-linear.
    Taxa (%) = (exp(beta) - 1) * 100
    """
    cubo = np.stack(arrays_temporais, axis=0)
    t = np.array(anos)

    # Adiciona +1 para evitar log(0)
    log_y = np.log(cubo + 1)

    # Ajuste linear nos dados logaritimizados
    beta = np.polyfit(t, log_y.reshape(len(t), -1), 1)[0]
    beta_map = beta.reshape(cubo.shape[1], cubo.shape[2])

    # Converte de volta para porcentagem
    taxa_percentual = (np.exp(beta_map) - 1) * 100
    return taxa_percentual


def calcular_tendencia_absoluta(arrays_temporais, anos):
    """
    [NOVO MÉTODO - ADICIONADO AGORA]
    Calcula a tendência linear absoluta (Slope).
    Fórmula: y = alpha + beta * t
    Unidade: Aumento de intensidade (pixel value) por ano.
    """
    cubo = np.stack(arrays_temporais, axis=0)
    t = np.array(anos)

    # Ajuste linear direto nos dados brutos (sem log)
    slope = np.polyfit(t, cubo.reshape(len(t), -1), 1)[0]
    slope_map = slope.reshape(cubo.shape[1], cubo.shape[2])

    return slope_map


# ==========================================
# FUNÇÃO PRINCIPAL DO MÓDULO
# ==========================================
def run_traffic_growth_analysis():
    print("\n=== TRAFFIC GROWTH ANALYSIS (2012–2024) ===")

    os.makedirs(OUTPUT_PLOTS_DIR, exist_ok=True)

    dados_mensais = {m: {} for m in range(1, 13)}
    dados_anuais = {}

    padrao = os.path.join(AIS_MAPS_DIR, "ais_artico_*.png")
    arquivos = sorted(glob.glob(padrao))

    if not arquivos:
        raise FileNotFoundError(f"Nenhuma imagem encontrada em {AIS_MAPS_DIR}")

    print(f"Total de imagens encontradas: {len(arquivos)}")

    # ===============================
    # LEITURA DAS IMAGENS
    # ===============================
    for arquivo in arquivos:
        nome = os.path.basename(arquivo).replace(".png", "")
        partes = nome.split("_")

        try:
            ano = int(partes[2])
            mes = int(partes[3])
        except (IndexError, ValueError):
            continue

        if ano < ANO_INICIO or ano > ANO_FIM:
            continue
        if ano == ANO_FIM and mes > MES_LIMITE_2024:
            continue

        img_array = carregar_imagem_como_array(arquivo)

        dados_mensais[mes][ano] = img_array
        dados_anuais.setdefault(ano, []).append(img_array)

    # ===============================
    # 1. MAPAS MENSAIS (Relativo/APC)
    # ===============================
    print("Gerando painéis mensais (APC Relativo)...")
    fig, axes = plt.subplots(3, 4, figsize=(20, 15))
    fig.suptitle(
        f"Relative Growth Rate (APC) of Arctic Traffic (%/year)\n({ANO_INICIO}–{ANO_FIM})",
        fontsize=16,
    )

    for mes, ax in enumerate(axes.flatten(), start=1):
        anos_disp = sorted(dados_mensais[mes].keys())

        if len(anos_disp) < 2:
            ax.set_title(f"Month {mes:02d}")
            ax.axis("off")
            continue

        arrays = [dados_mensais[mes][a] for a in anos_disp]
        # Usa a função Relativa
        taxa = calcular_taxa_crescimento_relativa(arrays, anos_disp)

        im = ax.imshow(taxa, cmap="RdBu_r", vmin=V_MIN_REL, vmax=V_MAX_REL)
        ax.set_title(f"Month {mes:02d}")
        ax.axis("off")

    cbar = fig.colorbar(im, ax=axes.ravel().tolist(), shrink=0.5)
    cbar.set_label("Annual Growth Rate (%)", rotation=270, labelpad=15)

    output_monthly = os.path.join(
        OUTPUT_PLOTS_DIR, "traffic_growth_monthly_panels_APC.png"
    )
    plt.savefig(output_monthly, dpi=300)
    print(f"✔ Saved: {output_monthly}")

    # ===============================
    # PREPARAR DADOS PARA SÍNTESE
    # ===============================
    medias_anuais = []
    anos_validos = []

    for ano in sorted(dados_anuais.keys()):
        pilha = np.stack(dados_anuais[ano], axis=0)
        medias_anuais.append(np.mean(pilha, axis=0))
        anos_validos.append(ano)

    # ===============================
    # 2. MAPA SÍNTESE (RELATIVO / APC)
    # ===============================
    print("Gerando mapa síntese (Relativo)...")
    taxa_sintese_rel = calcular_taxa_crescimento_relativa(medias_anuais, anos_validos)

    plt.figure(figsize=(10, 8))
    plt.imshow(taxa_sintese_rel, cmap="RdBu_r", vmin=V_MIN_REL, vmax=V_MAX_REL)
    plt.colorbar(label="Annual Growth Rate (%)")
    plt.title(
        f"Synthesis Map: Relative Growth (APC) ({ANO_INICIO}–{ANO_FIM})"
    )
    plt.axis("off")

    output_synthesis_rel = os.path.join(
        OUTPUT_PLOTS_DIR, "traffic_growth_synthesis_RELATIVE.png"
    )
    plt.savefig(output_synthesis_rel, dpi=300)
    print(f"✔ Saved: {output_synthesis_rel}")

    # ===============================
    # 3. MAPA SÍNTESE (ABSOLUTO / LINEAR)
    # ===============================
    print("Gerando mapa síntese (Absoluto)...")
    
    # Chama a NOVA função de tendência absoluta
    taxa_sintese_abs = calcular_tendencia_absoluta(medias_anuais, anos_validos)

    # Definindo limites visuais automáticos baseados nos percentis para não saturar com outliers
    # (Ou você pode fixar valores se souber a escala dos seus pixels)
    v_abs_max = np.percentile(np.abs(taxa_sintese_abs), 99) 
    v_abs_min = -v_abs_max

    plt.figure(figsize=(10, 8))
    # Usamos o mesmo colormap RdBu_r (Vermelho cresce, Azul diminui)
    plt.imshow(taxa_sintese_abs, cmap="RdBu_r", vmin=v_abs_min, vmax=v_abs_max)
    plt.colorbar(label="Absolute Change (Intensity Units / Year)")
    plt.title(
        f"Synthesis Map: Absolute Linear Trend ({ANO_INICIO}–{ANO_FIM})"
    )
    plt.axis("off")

    output_synthesis_abs = os.path.join(
        OUTPUT_PLOTS_DIR, "traffic_growth_synthesis_ABSOLUTE.png"
    )
    plt.savefig(output_synthesis_abs, dpi=300)
    print(f"✔ Saved: {output_synthesis_abs}")

    plt.show()


# ==========================================
# ENTRY POINT
# ==========================================
if __name__ == "__main__":
    run_traffic_growth_analysis()