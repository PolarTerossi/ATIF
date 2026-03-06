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

    sns.heatmap(
        pivot,
        cmap="YlOrRd",       
        linewidths=0.3,
        linecolor="black"
    )

    plt.title("Arctic Navigation Intensity Heatmap (2012–2024)")
    plt.xlabel("Month")
    plt.ylabel("Year")

    plt.tight_layout()
    plt.savefig(output_path, dpi=300)

    if show:
        plt.show()

    plt.close()
