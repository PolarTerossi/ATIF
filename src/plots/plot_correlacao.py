import os
import glob
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import pearsonr

# ==========================
# CONFIGURAÇÕES DE CAMINHOS
# ==========================
ARQUIVO_NAVEGACAO = "data/dados_artico_real2.csv"  # Caminho para o seu CSV recém gerado
PASTA_GELO = "data/dados_gelo"                             # Caminho para a pasta com os CSVs N_XX_extent
OUTPUT_DIR = "outputs/plots"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def gerar_grafico_correlacao():
    print("1. Carregando dados de Navegação...")
    df_nav = pd.read_csv(ARQUIVO_NAVEGACAO)

    print("2. Carregando e unificando dados de Gelo (NSIDC)...")
    # Pega todos os 12 arquivos CSV da pasta de gelo
    arquivos_gelo = glob.glob(os.path.join(PASTA_GELO, "N_*_extent_v4.0.csv"))
    
    lista_df_gelo = []
    for arquivo in arquivos_gelo:
        # skipinitialspace=True é crucial porque os CSVs do NSIDC têm espaços em branco chatos nas colunas
        df_temp = pd.read_csv(arquivo, skipinitialspace=True)
        lista_df_gelo.append(df_temp)
    
    # Junta os 12 meses num arquivo só
    df_gelo = pd.concat(lista_df_gelo, ignore_index=True)
    
    # Renomeia a coluna 'mo' do NSIDC para 'month' para bater com o nosso dado
    df_gelo = df_gelo.rename(columns={'mo': 'month'})

    print("3. Cruzando os dados (Merge)...")
    # Junta os dados de navios e gelo onde o Ano e o Mês batem exatamente
    df_merged = pd.merge(df_nav, df_gelo, on=['year', 'month'])
    
    # Filtra para o período do seu gráfico (2012 a 2024)
    df_merged = df_merged[(df_merged['year'] >= 2012) & (df_merged['year'] <= 2024)]

    print("4. Calculando Estatísticas...")
    x = df_merged['extent'] # Eixo X: Extensão do Gelo
    y = df_merged['real_volume'] # Eixo Y: Índice de Tráfego (Substitua por 'real_volume' se preferir)

    # Calcula as estatísticas que estão no título do seu gráfico
    r, p_value = pearsonr(x, y)
    r2 = r ** 2

    # Formata o p-value (se for muito pequeno, mostra p < 0.001)
    p_str = "< 0.001" if p_value < 0.001 else f"= {p_value:.3f}"

    print("5. Gerando o Gráfico...")
    plt.figure(figsize=(10, 6))
    sns.set_theme(style="whitegrid")

    # regplot gera exatamente a nuvem de pontos com a linha vermelha de regressão
    ax = sns.regplot(
        x=x, y=y, 
        scatter_kws={'alpha': 0.6, 'edgecolor': 'w', 's': 50, 'color': '#4c72b0'}, 
        line_kws={'color': 'red', 'linewidth': 2}
    )

    # Configurando Títulos e Eixos exatamente como no seu exemplo
    titulo = (f"Correlation: Sea Ice Retreat vs. Maritime Activity (2012–2024)\n"
              f"Pearson r = {r:.2f} | R² = {r2:.2f} | p {p_str}")
    
    plt.title(titulo, fontsize=12)
    plt.xlabel("Sea Ice Extent (Million km²)", fontsize=11)
    plt.ylabel("Traffic Index (monthly vessel density)", fontsize=11)

    # Salva o gráfico
    caminho_saida = os.path.join(OUTPUT_DIR, "correlacao_gelo_navios.png")
    plt.tight_layout()
    plt.savefig(caminho_saida, dpi=300)
    print(f"✅ SUCESSO! Gráfico salvo em: {caminho_saida}")

if __name__ == "__main__":
    gerar_grafico_correlacao()