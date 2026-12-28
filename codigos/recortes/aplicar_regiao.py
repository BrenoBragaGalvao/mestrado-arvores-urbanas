"""Funções de atributos do programa histórico chamadas por recortar_256.py.

Apenas a leitura das bandas em memória e as médias por segmento são usadas
nesta etapa. Consulte o README para a origem do arquivo completo.
"""

import numpy as np
from skimage.color import rgb2hsv
from skimage.feature import canny


def feature_means(seg: np.ndarray, values: np.ndarray, valid: np.ndarray):
    ids = seg.ravel().astype(np.int32)
    mask = valid.ravel()
    n = int(ids.max()) + 1
    cnt = np.bincount(ids[mask], minlength=n)
    means = []
    for k in range(values.shape[0]):
        sums = np.bincount(ids[mask], weights=values[k].ravel()[mask].astype("float64"), minlength=n)
        means.append(np.divide(sums, cnt,
                               out=np.full(n, np.nan, dtype=np.float64), where=cnt > 0))
    return cnt, np.column_stack(means)


def features_originales(multis, seg, valid):
    # A sequência reproduz o cálculo de atributos dos 812 quadrantes no V2.
    nir = multis[3].astype("float32")
    red = multis[0].astype("float32")
    ndvi = (nir - red) / (nir + red + 1e-8)
    hsv_brilho = rgb2hsv(np.moveaxis(multis[:3], 0, -1))[..., 2].astype("float32")
    canny_nir = canny(nir / 10000.0, sigma=1).astype("float32")
    channels = np.stack([hsv_brilho, canny_nir, ndvi], axis=0)
    return feature_means(seg, channels, valid)
