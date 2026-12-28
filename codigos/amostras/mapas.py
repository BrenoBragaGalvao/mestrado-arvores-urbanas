"""Gera o mapa da divisão espacial e os quatro mapas das referências elegíveis."""

from argparse import ArgumentParser
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from reconstruir import CHAVE, DADOS, conferir_grade, exigir, grade_espacial, ler

CORES = {"T": "#087553", "V": "#315884", "B": "#d4dde3", "E": "#ba4b06"}
AREAS = ["Área 1", "Sagrada Família", "Lomba Grande", "Cristo Rei"]


def salvar(fig, destino, **opcoes):
    with destino.open("xb") as f:
        fig.savefig(f, format="pdf", metadata={"CreationDate": None}, **opcoes)
    plt.close(fig)


def divisao(grade, ativos, destino):
    """Um marcador por recorte da Área 1 com pelo menos uma referência."""
    area = grade[grade.reg == 0].copy()
    area["linha"] -= area.linha.min()
    area["coluna"] -= area.coluna.min()
    pontos = area[area.tile.isin(ativos.tile)]
    exigir(len(pontos) == 265, "Recortes de referência divergentes na Área 1")
    h, w = area.linha.max() + 1, area.coluna.max() + 1
    pixels = np.ones((h, w, 3))
    for uso, cor in CORES.items():
        selecao = area[area.uso == uso]
        pixels[selecao.linha, selecao.coluna] = matplotlib.colors.to_rgb(cor)
    fig, ax = plt.subplots(figsize=(4.5, 4.4))
    ax.imshow(pixels, interpolation="none")
    ax.scatter(pontos.coluna, pontos.linha, color="white", s=8)
    ax.vlines(np.arange(w + 1) - .5, -.5, h - .5, colors="white", linewidths=.26)
    ax.hlines(np.arange(h + 1) - .5, -.5, w - .5, colors="white", linewidths=.26)
    ax.set_axis_off()
    texto = dict(color="#213c58", fontsize=11.2, transform=ax.transAxes, va="center")
    ax.plot([.03, .03 + 4/w], [-.07, -.07], lw=3, color="#243950",
            transform=ax.transAxes, clip_on=False)
    ax.text(.07 + 4/w, -.07, "512 m", **texto)
    ax.text(.99, -.07, "N ↑", ha="right", weight="bold", **texto)
    salvar(fig, destino, bbox_inches="tight", pad_inches=.045)
    print("Divisão espacial • 265 recortes com referência na Área 1.")


def localizacoes(ativos, segmentos):
    from pyarrow.parquet import ParquetFile

    ids = set(ativos.id)
    blocos = []
    for lote in ParquetFile(segmentos).iter_batches(columns=[*CHAVE, "x", "y"], use_threads=False):
        d = lote.to_pandas().rename(columns={"y": "norte"})
        marcado = (10000 * d.tile + d.sid).isin(ids)
        if marcado.any():
            blocos.append(d.loc[marcado].copy())
    dados = ativos.merge(pd.concat(blocos), on=CHAVE, validate="1:1")
    exigir(len(dados) == 1082 and dados.y.sum() == 741, "Faltam referências no mapa")
    return dados


def referencias(grade, ativos, segmentos, destino):
    """Usa o ponto interno de cada polígono, na projeção métrica da grade."""
    import geopandas as gpd
    import shapely

    pts = localizacoes(ativos, segmentos)
    fig, axes = plt.subplots(1, 4, figsize=(13.6, 3.2))
    for reg, ax in enumerate(axes):
        a = grade[grade.reg == reg]
        b = pts[pts.reg == reg].merge(a[["tile", "x_min", "x_max", "y_min", "y_max"]],
                                     on="tile", validate="m:1")
        exigir(len(b) == len(pts[pts.reg == reg]) and
               b.x.between(b.x_min, b.x_max).all() and b.norte.between(b.y_min, b.y_max).all(),
               "Referência fora do recorte")
        contorno = shapely.union_all(shapely.box(a.x_min, a.y_min, a.x_max, a.y_max))
        gpd.GeoSeries([contorno], crs=31982).plot(ax=ax, facecolor="#e1eaf0",
                                                   edgecolor="#a3b6c2", linewidth=.65)
        for y, cor in [(0, "#d17b02"), (1, "#027453")]:
            p = b[b.y == y]
            ax.scatter(p.x, p.norte, color=cor, s=8 if reg == 0 else 14, alpha=.94,
                       edgecolors="white", linewidths=.28, zorder=3)
        x, y = a.x_min.min(), a.y_min.min() - 150
        ax.plot([x, x + 1000], [y, y], color="#183859", lw=2)
        ax.set_aspect("equal")
        ax.set_axis_off()
        ax.set_title(AREAS[reg], fontsize=15, fontweight="bold", color="#183859", pad=0 if reg in (0, 3) else 12)
    salvar(fig, destino, bbox_inches="tight", pad_inches=.04)
    print("Mapas de referência • 741 árvores e 341 gramíneas nas quatro áreas.")


def executar(saida, amostras=None, recortes=None, segmentos=None):
    matplotlib.rcParams["pdf.fonttype"] = 42
    publicos = ler(DADOS / "recortes.csv")
    r = ler((amostras or DADOS) / "referencias.csv")
    pd.testing.assert_frame_equal(r, ler(DADOS / "referencias.csv"), check_exact=True)
    _, grade = grade_espacial(recortes, publicos)
    conferir_grade(grade, publicos)
    saida.mkdir(exist_ok=True, parents=True)
    if segmentos:
        exigir(not (saida / "referencias.pdf").exists(), "Mapa de referências já existe")
    divisao(grade, r[r.passa], saida / "part.pdf")
    if segmentos:
        referencias(grade, r[r.passa], segmentos, saida / "referencias.pdf")


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--saida", type=Path, required=True)
    cli.add_argument("--amostras", type=Path, help="Saída de reconstruir.py")
    cli.add_argument("--recortes", type=Path, help="Saída de recortar_256.py")
    cli.add_argument("--segmentos", type=Path, help="Matriz com tile, sid e ponto interno x, y")
    args = cli.parse_args()
    if bool(args.recortes) != bool(args.segmentos):
        cli.error("Forneça --recortes e --segmentos juntos para incluir os quatro mapas.")
    executar(**vars(args))
