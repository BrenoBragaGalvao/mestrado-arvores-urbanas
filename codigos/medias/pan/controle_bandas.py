"""Controle das bandas originais Jilin-1 em relação à grade da defesa.

Os valores de correlação avaliam a coerência do registro entre imagens.
Não representam precisão geodésica e não avaliam a classe do segmento.
"""

import argparse
from contextlib import ExitStack
from itertools import permutations
from pathlib import Path
import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import cv2 as cv
import numpy as np
import pandas as pd
from extrair import BASE, REGIOES, Cena, fonte_recorte, ler, mapa, produtos, registrar, validar_saida

ORDENS = list(permutations(range(4)))
BANDAS = "RGBN"


def correlacao(x):
    x = x[:, 1::2, 1::2].reshape(4, -1).astype("f8")
    x -= x.mean(axis=1, keepdims=True)
    norma = np.linalg.norm(x, axis=1, keepdims=True)
    if np.min(norma) <= 0:
        raise ValueError("Banda sem variabilidade no recorte")
    return x / norma


def residual(fonte, alvo, lo, hi, lim=9):
    """Estima o deslocamento residual relativo, em pixels de 0,5 m."""

    def filtrar(img):
        w = img.astype("f4")
        return cv.GaussianBlur(w, (0, 0), lo) - cv.GaussianBlur(w, (0, 0), hi)

    a = filtrar(fonte)
    b = filtrar(alvo)
    s = cv.matchTemplate(a, b[lim:-lim, lim:-lim], cv.TM_CCOEFF_NORMED)
    _, _, _, (x, y) = cv.minMaxLoc(s)

    def ajustar(l, p, r):
        return float(0.5 * (r - l) / (2 * p - l - r + 1e-10))

    u = x - lim
    v = y - lim
    if 0 < x < s.shape[1] - 1:
        u += ajustar(*s[y, x - 1 : x + 2])
    if 0 < y < s.shape[0] - 1:
        v += ajustar(*s[y - 1 : y + 2, x])
    return float(s[lim, lim]), np.hypot(u, v)


def avaliar(pan, mss, ref):
    def suavizar(x):
        return np.array([cv.GaussianBlur(a.astype("f4"), (0, 0), 2) for a in x])

    info = {}
    for nome, a, b in [("DN", mss, ref), ("PSF", suavizar(mss), suavizar(ref))]:
        c = correlacao(a) @ correlacao(b).T
        scores = [c[np.arange(4), p].mean() for p in ORDENS]
        # Valor positivo indica preferência pela ordem indicada nos XML.
        info[nome + "_dif"] = scores[0] - max(scores[1:])
        for j, banda in enumerate(BANDAS):
            info[f"{nome}_{banda}_{banda}"] = c[j, j]
    for j, banda in enumerate(BANDAS):
        for tag, vals in [
            ("MSS", residual(mss[j], ref[j], 2, 7)),
            ("PAN", residual(pan, ref[j], 1, 4)),
        ]:
            info[tag + "_" + banda + "_ncc0"], info[tag + "_" + banda + "_d"] = vals
    return info


def controle(lotes, fontes, destino, sensores, novos=False):
    refs = pd.read_csv(BASE / "dados/referencias.csv")
    tab = mapa(lotes, novos)
    tab = tab[tab.tile.isin(refs.tile)]
    if len(tab) != 413:
        raise ValueError("Cobertura das referências inesperada")
    casos = []
    validar_saida(destino)
    arquivos = produtos(fontes, sensores)
    for sensor, regs in REGIOES.items():
        if sensor not in arquivos:
            continue
        cenas = [Cena(f) for f in arquivos[sensor]]
        with ExitStack() as pilha:
            for cena in cenas:
                pilha.callback(cena.fechar)
            lotes_abertos = {}
            for row in tab[tab.reg.isin(regs)].itertuples():
                origem = fonte_recorte(lotes, row, novos, pilha, lotes_abertos)
                ref = ler(origem, "imagens", row)
                pan, mss, diag = registrar(row, ref, cenas)
                linha = {k: diag[k] for k in ["ncc_pan", "erro_med_px", "erro_p95_px"]}
                casos.append(
                    dict(tile=row.tile, reg=row.reg, **linha, **avaliar(pan, mss, ref))
                )
        del cenas, cena
    d = pd.DataFrame(casos).sort_values("tile")
    colunas = [
        "tile",
        "reg",
        "ncc_pan",
        "erro_med_px",
        "erro_p95_px",
        "DN_dif",
        "PSF_dif",
    ]
    colunas += [k + "_" + b + "_" + b for k in ["DN", "PSF"] for b in BANDAS]
    colunas += [
        k + "_" + b + "_" + a
        for k in ["PAN", "MSS"]
        for a in ["ncc0", "d"]
        for b in BANDAS
    ]
    destino.parent.mkdir(exist_ok=True, parents=True)
    d[colunas].to_csv(destino, index=False, mode="x")
    print(
        "Ordem do XML com a melhor correlação média", (d.DN_dif > 0).sum(), "de", len(d)
    )
    print(d[colunas[2:]].describe().T.round(4))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lotes", type=Path)
    parser.add_argument("fontes", type=Path)
    parser.add_argument(
        "--saida", type=Path, required=True, help="Novo CSV fora do projeto"
    )
    parser.add_argument(
        "--sensores",
        nargs="+",
        choices=["PMSR2", "PMSR3", "PMSL3"],
        default=["PMSR2", "PMSR3", "PMSL3"],
    )
    parser.add_argument("--novos", action="store_true", help="Usar a saída de desde_imagens.py")
    a = parser.parse_args()
    controle(a.lotes, a.fontes, a.saida, a.sensores, a.novos)
