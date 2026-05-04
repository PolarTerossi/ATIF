import matplotlib.pyplot as plt
import seaborn as sns

def plot_navigation_heatmap(df, output_path, show=False):
    """
    Gera um heatmap temporal da navegação no Ártico,
    excluindo o ano de 2011 e usando colormap vermelho-amarelo.
    """

    # -------------------------
    # 1. Remove o ano de 2011
    # -------------------------
    df_filtered = df[df["year"] != 2011]

    # -------------------------
    # 2. Pivot table (Year x Month)
    # -------------------------
    pivot = df_filtered.pivot_table(
        index="year",
        columns="month",
        values="real_volume",
        aggfunc="mean"
    )

    # -------------------------
    # 3. Plot
    # -------------------------
    plt.figure(figsize=(10, 6))

    # Salvamos o retorno do heatmap na variável 'ax' para acessar a barra de cores depois
    ax = sns.heatmap(
        pivot,
        cmap="YlOrRd",       
        linewidths=0.3,
        linecolor="black",
        # Parâmetro adicionado para a legenda da barra de cores
        cbar_kws={'label': 'Traffic Index (monthly vessel density, hrs per km²)'} 
    )

    # Deixa a fonte da legenda da barra de cores em negrito (igual à sua imagem)
    ax.figure.axes[-1].yaxis.label.set_weight('bold')

    plt.title("Arctic Navigation Intensity Heatmap (2012–2024)")
    plt.xlabel("Month")
    plt.ylabel("Year")

    plt.tight_layout()
    plt.savefig(output_path, dpi=300)

    if show:
        plt.show()

    plt.close()