# plots/polar_map.py

import matplotlib.pyplot as plt

# Tentativa segura de import do Cartopy
try:
    import cartopy.crs as ccrs
    import cartopy.feature as cfeature
    CARTOPY_AVAILABLE = True
except ImportError:
    CARTOPY_AVAILABLE = False


def plot_polar_map(
    df,
    title,
    output_path,
    central_longitude=-45
):
    """
    Gera um mapa polar do Ártico com pontos e trajetória temporal.

    Parâmetros:
    - df: DataFrame contendo colunas ['lon_final', 'lat_final', 'year']
    - title: Título do gráfico
    - output_path: Caminho do arquivo de saída (.png)
    - central_longitude: Centralização da projeção polar
    """

    if not CARTOPY_AVAILABLE:
        print("[ERRO] Cartopy não está instalado. Mapa polar não gerado.")
        return

    if df.empty:
        print("[AVISO] DataFrame vazio. Nenhum mapa gerado.")
        return

    # ========================
    # CONFIGURAÇÃO DO MAPA
    # ========================
    fig = plt.figure(figsize=(12, 12))

    projection = ccrs.NorthPolarStereo(central_longitude=central_longitude)
    ax = plt.axes(projection=projection)

    # Extensão: Ártico
    ax.set_extent([-180, 180, 60, 90], ccrs.PlateCarree())

    # ========================
    # ELEMENTOS GEOGRÁFICOS
    # ========================
    ax.add_feature(cfeature.LAND, facecolor="#e0e0e0", edgecolor="black", zorder=1)
    ax.add_feature(cfeature.OCEAN, facecolor="#cceeff", zorder=0)
    ax.add_feature(cfeature.COASTLINE, linewidth=0.8, zorder=2)
    ax.add_feature(cfeature.BORDERS, linestyle=":", linewidth=0.6, alpha=0.6)

    gl = ax.gridlines(
        draw_labels=True,
        dms=True,
        x_inline=False,
        y_inline=False,
        linewidth=0.4,
        color="gray",
        alpha=0.6,
        linestyle="--"
    )

    # ========================
    # TRAJETÓRIA TEMPORAL
    # ========================
    if len(df) > 1:
        ax.plot(
            df["lon_final"],
            df["lat_final"],
            linestyle="--",
            linewidth=1.2,
            color="black",
            alpha=0.7,
            transform=ccrs.PlateCarree(),
            zorder=4,
            label="Trajectory"
        )

    # ========================
    # PONTOS (SCATTER)
    # ========================
    sc = ax.scatter(
        df["lon_final"],
        df["lat_final"],
        c=df["year"],
        cmap="viridis",
        s=160,
        edgecolors="black",
        linewidths=0.7,
        transform=ccrs.PlateCarree(),
        zorder=5
    )

    # ========================
    # LABEL DE ANOS
    # ========================
    for _, row in df.iterrows():
        try:
            ax.text(
                row["lon_final"],
                row["lat_final"] - 0.5,
                str(int(row["year"])),
                transform=ccrs.PlateCarree(),
                fontsize=10,
                fontweight="bold",
                ha="center",
                va="top",
                zorder=6
            )
        except Exception:
            pass

    # ========================
    # COLORBAR E TÍTULO
    # ========================
    cbar = plt.colorbar(sc, ax=ax, shrink=0.7, pad=0.08)
    cbar.set_label("Year", fontsize=12)

    plt.title(title, fontsize=16, fontweight="bold", pad=20)

    # ========================
    # SALVAR
    # ========================
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"[OK] Mapa polar salvo em: {output_path}")
