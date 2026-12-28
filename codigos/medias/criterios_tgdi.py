"""Controles e calibração de tgdi/base.py do acervo das 100 execuções.

Conserva somente o protocolo dos slides 41, 42 e 46, com os 365 segmentos
de treino originais. O teste de limiares usa todas as partições distintas.
"""
from reproduzir import ATRIBUTOS_QIAN as QIAN, DADOS, exigir, ler
import numpy as np
import pandas as pd

BANDAS = ["R", "G", "B", "N", "PAN"]


def validar_pan(f):
    """Valida as estatísticas por segmento. O logaritmo é aplicado à fração média."""
    faltam = {"id", "pixels", "tgdi", *QIAN} - set(f.columns)
    exigir(not faltam, "Atributos PAN + MSS ausentes: " + ", ".join(sorted(faltam)))
    exigir("canny_rgb" not in f, "Entrada ambígua com Canny calculado sobre RGB.")
    exigir(f.id.is_unique and len(f) > 0, "IDs ausentes ou duplicados.")
    exigir(
        np.isfinite(f[["id", "pixels", *QIAN]].to_numpy(dtype=float)).all(),
        "Valores ausentes ou não finitos entre os atributos PAN + MSS.",
    )
    exigir(
        f.id.mod(1).eq(0).all()
        and f.pixels.mod(1).eq(0).all()
        and f.pixels.between(1, 256 * 256).all(),
        "ID ou tamanho de segmento inválido.",
    )
    exigir(
        (f[BANDAS].to_numpy() >= 0).all() and (f.PAN > 0).all(),
        "DN negativo ou PAN nula.",
    )
    exigir(
        f.ndvi_q.between(-1, 1).all() and f.ndwi.between(-1, 1).all(),
        "Índice espectral inválido.",
    )
    exigir(
        f.canny_pan.between(0, 1).all(), "Canny deve ser uma fração entre zero e um."
    )
    b = f[BANDAS].to_numpy(dtype=float)
    np.testing.assert_allclose(f.brilho5, b.mean(axis=1), rtol=1e-10, atol=1e-9)
    np.testing.assert_allclose(f.amplitude, np.ptp(b, axis=1), rtol=1e-10, atol=1e-9)
    contagem = f.canny_pan * f.pixels
    np.testing.assert_allclose(contagem, np.rint(contagem), atol=1e-7, rtol=0)
    sem = f.canny_pan.eq(0)
    exigir(
        f.tgdi.isna().equals(sem),
        "TGDI ausente apenas quando a fração de bordas é zero.",
    )
    np.testing.assert_allclose(
        -np.log10(f.loc[~sem, "canny_pan"]) * f.loc[~sem, "brilho5"],
        f.loc[~sem, "tgdi"],
        rtol=1e-10,
        atol=1e-9,
    )


def macro(m):
    tn, fp, fn, tp = np.moveaxis(np.asarray(m), -1, 0)
    return tp / (2 * tp + fp + fn) + tn / (2 * tn + fp + fn)


def calibrar(treino):
    """Considera todas as partições distintas. Em um empate, fica com o menor corte."""
    if not (treino.uso.eq("T") & treino.reg.eq(0) & treino.passa).all():
        raise ValueError("A calibração só pode receber o treino filtrado da Área 1.")
    oficial = ler(DADOS / "referencias.csv")
    ids = oficial.loc[oficial.uso.eq("T") & oficial.passa, ["id", "tile", "y"]]
    exigir(
        treino[["id", "tile", "y"]]
        .reset_index(drop=True)
        .equals(ids.reset_index(drop=True)),
        "Use somente as 365 referências de treino da defesa, na ordem original.",
    )
    exigir(treino.tgdi.notna().all(), "TGDI indefinido no treino.")
    x = np.unique(treino.tgdi)
    cortes = np.r_[x[0], (x[1:] + x[:-1]) / 2, np.nextafter(x[-1], np.inf)]
    pred = treino.tgdi.to_numpy()[None, :] < cortes[:, None]
    y = treino.y.to_numpy().astype(bool)[None, :]
    cm = np.stack(
        [np.sum(z, axis=1) for z in [~y & ~pred, ~y & pred, y & ~pred, y & pred]],
        axis=1,
    )
    valores = macro(cm)
    tabela = pd.DataFrame({"corte": cortes, "f1_macro_treino": valores})
    return float(cortes[np.argmax(valores)]), tabela
