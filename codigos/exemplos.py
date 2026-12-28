"""Confere os exemplos da Área 1 nos slides 10, 12, 15, 16, 18 e 32.

Os identificadores e resultados esperados vêm das figuras e do texto da
Defesa. O cálculo usa atributos, alturas e distâncias da matriz indicada,
sem ler as colunas de classes ou previsões arquivadas.
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

if __package__:
    from .tgdm.tgdm import COLUMNS, classify
else:
    from tgdm.tgdm import COLUMNS, classify

RECORTES = [84, 107, 285, 506, 529, 611]
COLUNAS = ["reg", "tile", "sid", "pixels", *COLUMNS, "h5", "dist_ate3"]


def exigir(condicao, mensagem):
    if not condicao:
        raise ValueError(mensagem)


def carregar(arquivo):
    d = pd.read_parquet(
        arquivo, columns=COLUNAS, filters=[("tile", "in", RECORTES)], engine="pyarrow"
    )
    exigir(d.reg.eq(0).all(), "Os exemplos devem pertencer à Área 1.")
    exigir(not d.isna().any().any(), "Medida ausente nos recortes de exemplo.")
    exigir(d.pixels.gt(0).all(), "Segmento sem pixels.")
    exigir(d.h5.ge(0).all() and d.dist_ate3.ge(0).all(), "Altura ou distância negativa.")
    exigir(set(d.tile) == set(RECORTES), "Faltam recortes de exemplo.")
    for tile, bloco in d.groupby("tile"):
        exigir(bloco.pixels.sum() == 256**2, f"Área divergente no recorte {tile}.")
        np.testing.assert_array_equal(
            np.sort(bloco.sid), np.arange(len(bloco)), err_msg=f"IDs do recorte {tile}"
        )
    d["tgdm"] = [classify(r)[1] for r in d.to_dict("records")]
    return d.set_index(["tile", "sid"], verify_integrity=True)


def pixels(d, recortes):
    """Confronta os exemplos com as bandas e os rótulos gerados das ortoimagens."""
    import rasterio

    grade = pd.read_csv(recortes / "grade.csv")
    nomes = grade.loc[grade.motivo == "aceito", "id_recorte"].reset_index(drop=True)
    exigir(len(nomes) == 5698 and nomes.is_unique, "Grade de recortes incompleta.")

    # Centros A/B da janela do slide 10 e de defesa/fig/mapa0.pdf para o slide 32.
    # Linha e coluna começam em zero. A altura de 7 m por si só não identifica A.
    centros = {
        611: [(193, 90, 125), (195, 133, 126)],
        107: [(116, 219, 75), (216, 31, 145)],
    }
    exemplos = {84: [117, 32, 40, 27, 57], 506: [16], 529: [7]}
    for tile in [*centros, *exemplos]:
        nome = nomes[tile] + ".tif"
        with rasterio.open(recortes / "rotulos_qs" / nome) as src:
            rotulos = src.read(1)
            trans = src.transform
        exigir(rotulos.shape == (256, 256), f"Grade divergente em {tile}.")
        for i, j, sid in centros.get(tile, []):
            exigir(rotulos[i, j] == sid, f"Centro de destaque divergente em {tile}/{sid}.")
        if tile not in exemplos:
            continue
        with rasterio.open(recortes / "imagens" / nome) as src:
            exigir(src.transform == trans and src.shape == rotulos.shape, "Bandas desalinhadas.")
            vermelho, verde, azul, nir = src.read().astype("float32")
        ndvi = (nir - vermelho) / (nir + vermelho + 1e-8)
        for sid in exemplos[tile]:
            mascara = rotulos == sid
            r = d.loc[tile, sid]
            exigir(mascara.sum() == r.pixels, f"Área divergente em {tile}/{sid}.")
            leituras = [ndvi[mascara].mean(dtype=np.float64),
                        (nir > verde)[mascara].mean(),
                        (2 * verde > vermelho + azul)[mascara].mean()]
            np.testing.assert_allclose(
                leituras, [r.ndvi, r.nir_g, r.exg], rtol=0, atol=1e-7,
                err_msg=f"Bandas e atributos divergentes em {tile}/{sid}.",
            )
    print("Conferidos os quatro centros A/B e os pixels dos sete exemplos do filtro.")


def selecao(d):
    # Os comentários e os contornos em defesa/main.tex identificam os segmentos.
    for sid, total, nir, ndvi, classe in (
        (117, 452, 452, 0.6016, "arvore"),
        (32, 904, 738, 0.0033, "excluido"),
    ):
        r = d.loc[84, sid]
        exigir(r.pixels == total and r.exg == 1, f"Slide 15, pixels do segmento {sid}.")
        np.testing.assert_allclose(r.nir_g, nir / total, rtol=0, atol=1e-7)
        exigir(
            round(float(r.ndvi), 4) == ndvi and r.tgdm == classe,
            f"Slide 15, NDVI ou classe do segmento {sid}.",
        )
    for sid, campo, pct in (
        (32, "nir_g", 81.6), (40, "nir_g", 70.6),
        (27, "exg", 57.9), (57, "exg", 43.8),
    ):
        valor = d.loc[(84, sid), campo]
        exigir(round(float(valor) * 100, 1) == pct, f"Slide 16, {campo} do segmento {sid}.")
    print("Slides 15 e 16 • Recorte 84. A passa pelo filtro e B fica abaixo do NDVI mínimo.")

    for tile, sid, campo, n, total, limite in (
        (529, 7, "nir_g", 417, 512, 0.90),
        (506, 16, "exg", 64, 125, 0.60),
    ):
        r = d.loc[tile, sid]
        exigir(
            r.pixels == total and r.tgdm != "excluido" and r[campo] < limite,
            f"Slide 18, segmento {sid} do recorte {tile}.",
        )
        np.testing.assert_allclose(r[campo], n / total, rtol=0, atol=1e-7)
    refs = pd.read_csv(Path(__file__).resolve().parents[1] / "dados/referencias.csv")
    validacao = refs.loc[refs.uso.eq("V") & refs.passa].set_index(["tile", "sid"])
    exigir((529, 7) not in validacao.index, "Slide 18, o candidato do recorte 529 não é referência.")
    exigir(validacao.loc[(506, 16), "y"] == 1, "Slide 18, referência de árvore do recorte 506.")
    print("Slide 18 • NIR acima do verde em 417/512 pixels e ExG positivo em 64/125.")


def rede(d):
    for slide, tile, a, b, ha, hb, metros in (
        (10, 611, 125, 126, 12, 12, 1.94),
        (32, 107, 75, 145, 7, 8, 1.49),
    ):
        for sid, altura, dist in ((a, ha, 0), (b, hb, metros)):
            r = d.loc[tile, sid]
            exigir(
                r.tgdm == "arvore" and r.h5 == altura
                and (r.dist_ate3 == 0 if dist == 0 else round(float(r.dist_ate3), 2) == dist),
                f"Slide {slide}, classe, altura ou distância de {tile}/{sid}.",
            )
        print(f"Slide {slide} • Recorte {tile}. A ({a}) em interseção e B ({b}) na faixa lateral.")

    p = d.loc[285]
    arv = p.tgdm.eq("arvore")
    altas = arv & p.h5.gt(6)
    inter = altas & p.dist_ate3.eq(0)
    laterais = altas & p.dist_ate3.gt(0) & p.dist_ate3.le(3)
    exigir(
        (arv.sum(), p.tgdm.eq("graminea").sum()) == (44, 45),
        "Slide 12, classes do recorte 285.",
    )
    exigir(
        set(p.index[inter]) == {80} and set(p.index[laterais]) == {76},
        "Slide 12, prioridades do recorte 285.",
    )
    print("Slide 12 • Recorte 285. 44 árvores, 45 gramíneas, uma interseção e um caso lateral.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--segmentos", type=Path, required=True, help="Matriz espacial em Parquet")
    cli.add_argument("--recortes", type=Path, help="Saída de recortar_256.py")
    args = cli.parse_args()
    d = carregar(args.segmentos)
    if args.recortes:
        pixels(d, args.recortes)
    selecao(d)
    rede(d)


if __name__ == "__main__":
    main()
