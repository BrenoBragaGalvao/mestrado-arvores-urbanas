"""Exemplos dos slides 4–6 e 12. Verifica as matrizes RGB incorporadas à Defesa."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import geopandas as gpd
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
import numpy as np
from PIL import Image
from pyproj import Transformer
import rasterio as rio
import shapely

from medir_r256 import alturas, distancia_ate_rede, fonte_chm, poligonos

DEFESA = Path(__file__).resolve().parents[2] / "defesa"
NOMES = ["Área 1", "Sagrada Família", "Lomba Grande", "Cristo Rei"]
COR = "#193950"


def conferir(pdf, imagens, inverter=True):
    """Os PDFs do Matplotlib incorporam os rasters de baixo para cima."""
    with TemporaryDirectory() as tmp:
        base = Path(tmp) / "referencia"
        subprocess.run(["pdfimages", "-png", DEFESA / pdf, base], check=True)
        for i, rgb in enumerate(imagens):
            with Image.open(base.with_name(f"referencia-{i:03}.png")) as ref:
                alvo = np.asarray(ref.convert("RGB"))
                np.testing.assert_array_equal(rgb, alvo[::-1] if inverter else alvo, err_msg=pdf)


def prancha(destino, nome, titulos, imagens):
    fig = Figure(figsize=(2.6 * len(imagens), 3.0), layout="constrained")
    for ax, titulo, rgb in zip(fig.subplots(1, len(imagens)), titulos, imagens):
        h, w = rgb.shape[:2]
        ax.imshow(rgb, interpolation="none", extent=[0, w, h, 0])
        ax.set_title(titulo, color=COR, fontweight="bold", fontsize=12)
        ax.set_axis_off()
        metros = 32 if w == 256 else 128
        if w == 768:
            for x in [256, 512]:
                ax.axhline(x, c="white", lw=.85)
                ax.axvline(x, c="white", lw=.85)
            ax.add_patch(Rectangle((256, 256), 256, 256, fill=False, ec="#f8bd29", lw=2))
        ax.plot([.03, .03 + metros*2/w], [-.06, -.06], transform=ax.transAxes,
                color=COR, clip_on=False, lw=2)
        ax.text(.06 + metros*2/w, -.06, f"{metros} m", transform=ax.transAxes, va="center", color=COR)
        ax.text(.98, -.06, "N ↑", transform=ax.transAxes, va="center", ha="right", color=COR)
    fig.savefig(destino / f"{nome}.pdf", metadata={"CreationDate": None})
    fig.clear()


def exemplos(ler, destino):
    def rgb(tile):
        return ler(tile)[0].transpose(1, 2, 0)

    areas = [rgb(t) for t in [240, 708, 2197, 4575]]
    conferir("r256/areas.pdf", areas)
    prancha(destino, "areas", NOMES, areas)

    vizinhos = [rgb(t) for t in [213, 214, 215, 239, 240, 241, 263, 264, 265]]
    conferir("r256/grade.pdf", [*vizinhos, vizinhos[4]])
    linhas = [np.concatenate(vizinhos[i:i+3], axis=1) for i in (0, 3, 6)]
    prancha(destino, "grade", ["Área 1 • nove recortes", "Linha 10 • coluna 16"],
            [np.concatenate(linhas), vizinhos[4]])

    exemplos = [rgb(t) for t in [107, 871, 2345, 4252]]
    for i, imagem in enumerate(exemplos):
        conferir(f"fig/mapa{i}.pdf", [imagem], inverter=False)
    prancha(destino, "transferencia", NOMES, exemplos)
    print("Slides 4–6 • Conferidos os pixels dos três conjuntos de exemplos Jilin-1.")


def fluxo285(acervo, linha, rgb, seg, classes, destino, redes):
    """Calcula as classes por segmento e só depois lê o PDF para conferência."""
    tr = rio.transform.from_origin(float(linha["x_min"]), float(linha["y_max"]), .5, .5)
    objetos = poligonos(seg, tr)
    xy = shapely.get_coordinates(shapely.point_on_surface(objetos))
    produto = fonte_chm(linha["regiao"])
    with rio.open(acervo / "nativos" / (produto + ".tif")) as chm:
        ida = Transformer.from_crs(31982, chm.crs, always_xy=True)
        volta = Transformer.from_crs(chm.crs, 31982, always_xy=True)
        h = alturas(chm, xy, ida, volta, seg, tr)["alt"][:, 5]

    arv = classes == "arvore"
    vegetacao = np.select([arv, classes == "graminea"], [1, 2], 0)
    porte = np.select([arv & (h == 0), arv & (h > 0) & (h <= 6), arv & (h > 6)], [1, 2, 3], 0)
    paleta1 = np.uint8([[237, 241, 246], [0, 102, 75], [177, 215, 88]])
    paleta2 = np.uint8([[234, 226, 245], [36, 92, 158], [255, 203, 105], [183, 73, 10]])
    etapas = [rgb.transpose(1, 2, 0), paleta1[vegetacao[seg]], paleta2[porte[seg]]]
    conferir("fig/pipeline.pdf", etapas)
    print("Slide 12 • RGB, classes do TGDM e classes do CHMv2 conferidas pixel a pixel.")
    titulos = ["Imagem Jilin-1", "Vegetação", "Altura"]
    if redes:
        vetor = redes / (linha["regiao"] + ".gpkg")
        x0, y0, x1, y1 = rio.transform.array_bounds(256, 256, tr)
        bbox = (x0-3, y0-3, x1+3, y1+3)
        linhas, postes = [gpd.read_file(vetor, layer=k, bbox=bbox) for k in ["linhas", "postes"]]
        if any(g.crs.to_epsg() != 31982 for g in [linhas, postes]):
            raise ValueError("A rede deve estar em SIRGAS 2000 / UTM 22S.")
        dist = distancia_ate_rede(objetos, shapely.STRtree(linhas.geometry.to_numpy()))
        inter = (porte == 3) & (dist == 0)
        lat = (porte == 3) & (dist > 0) & (dist <= 3)
        np.testing.assert_array_equal([inter.sum(), lat.sum()], [1, 1])
        selecao = etapas[0].copy()
        selecao[inter[seg]] = [240, 35, 56]
        selecao[lat[seg]] = [255, 174, 0]
        etapas.extend([etapas[0], selecao])
        titulos.extend(["Rede elétrica", "Vistoria"])
        print("Slide 12 • Rede consultada. Uma interseção e um segmento na faixa lateral.")

    fig = Figure(figsize=(2.7 * len(etapas), 3.1), layout="constrained")
    for i, (ax, img, titulo) in enumerate(zip(fig.subplots(1, len(etapas)), etapas, titulos)):
        ax.set_title(titulo, color=COR, weight="bold")
        ax.set_axis_off()
        if i < 3:
            ax.imshow(img, interpolation="none")
        else:
            ax.imshow(img, interpolation="none", extent=[x0, x1, y0, y1], alpha=.66 if i==3 else 1)
            linhas.plot(ax=ax, color="white", linewidth=2.8)
            linhas.plot(ax=ax, color=COR, linewidth=1)
            postes.plot(ax=ax, color=COR, edgecolor="white", markersize=16)
            ax.set(xlim=(x0, x1), ylim=(y0, y1))
    fig.savefig(destino / "fluxo285.pdf", metadata={"CreationDate": None})
    fig.clear()
