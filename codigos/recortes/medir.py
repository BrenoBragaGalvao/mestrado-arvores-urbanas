"""Transforma recortes novos, rasters CHMv2 e rede aérea em uma única matriz."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import hashlib
from multiprocessing import get_context
from pathlib import Path
import sys

import geopandas as gpd
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from pyproj import Transformer
import rasterio
import shapely

from grade_256 import EPSG, NOMES, PIXELS

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "segmentacao"))
from medir_r256 import alturas, distancia_ate_rede, fonte_chm, poligonos


def inventario(recortes):
    # A numeração nasce da ordem de aceitação na grade, antes de ler referências.
    grade = pd.read_csv(recortes / "grade.csv", float_precision="round_trip")
    tab = grade.loc[grade.motivo.eq("aceito")].reset_index(drop=True)
    if len(grade) != 8867 or len(tab) != 5698 or not tab.id_recorte.is_unique:
        raise ValueError("Grade incompleta ou recortes repetidos")
    tab["reg"] = tab.regiao.map({nome: i for i, nome in enumerate(NOMES)})
    if tab.reg.isna().any() or not tab.epsg.eq(EPSG).all():
        raise ValueError("Região ou projeção inválida")
    tab["tile"] = tab.index
    return tab


@lru_cache(maxsize=4)
def indice(arquivo):
    rede = gpd.read_file(arquivo, layer="linhas")
    if rede.crs.to_epsg() != EPSG or rede.empty:
        raise ValueError(f"Rede inválida em {arquivo.name}")
    return shapely.STRtree(rede.geometry.to_numpy())


def medir(pasta, row, chm, ida, volta, rede):
    nome = row["id_recorte"]
    rec = pasta / "recortes"

    def ler(sub):
        with rasterio.open(rec / sub / (nome + ".tif")) as ds:
            if ds.crs.to_epsg() != EPSG or ds.shape != (PIXELS, PIXELS):
                raise ValueError(f"Grade incompatível em {nome}")
            np.testing.assert_allclose(tuple(ds.bounds), [row[k] for k in
                ("x_min", "y_min", "x_max", "y_max")], rtol=0, atol=1e-7)
            return ds.read(), ds.transform

    rgb, tr = ler("rgb")
    ms, tr_ms = ler("imagens")
    rotulos, tr_qs = ler("rotulos_qs")
    if tr != tr_ms or tr != tr_qs or rotulos.shape[0] != 1:
        raise ValueError(f"Grades desalinhadas em {nome}")
    if hashlib.sha256(rgb.tobytes() + ms.tobytes()).hexdigest() != row["hash_pixels"]:
        raise ValueError(f"Pixels divergentes em {nome}")
    seg = rotulos[0]
    ids = seg.ravel()
    n = np.bincount(ids)
    if len(n) != row["segmentos"] or not n.min() or len(n) >= 10000:
        raise ValueError(f"Rótulos inconsistentes em {nome}")
    with np.load(rec / "atributos" / (nome + ".npz"), allow_pickle=False) as f:
        np.testing.assert_array_equal(n, f["n"])
        brilho, bordas, ndvi = f["X"].T

    def media(a):
        return np.bincount(ids, weights=a.ravel()) / n

    r, g, b, nir = ms.astype("float32")
    objetos = poligonos(seg, tr)
    xy = shapely.get_coordinates(shapely.point_on_surface(objetos))
    h = alturas(chm, xy, ida, volta, seg, tr)
    dist = distancia_ate_rede(objetos, rede)
    sid = np.arange(len(n), dtype="int16")
    tile = row["tile"]
    # dist_ate3 descreve a rede aérea completa. Infinito significa fora da faixa.
    return dict(tile=np.full(len(n), tile, dtype="int32"), sid=sid,
                id=tile * 10000 + sid.astype("int64"),
                reg=np.full(len(n), row["reg"], dtype="int64"), pixels=n.astype("int32"),
                brilho=brilho, bordas=bordas, ndvi=ndvi, nir_g=media(nir > g),
                exg=media(2 * g > r + b), x=xy[:, 0], y=xy[:, 1],
                **{k: media(a).astype("float32") for k, a in zip("RGBN", ms, strict=True)},
                **{f"h{i}": a.astype("float32") for i, a in enumerate(h["alt"].T)},
                max_interno=h["interno"], dist_ate3=dist.astype("float32"),
                rede=np.select([dist == 0, dist <= 3], [1, 2], 0).astype("uint8"))


def lote(tarefa):
    pasta, nativos, linhas = tarefa
    reg = linhas[0]["regiao"]
    rede = indice(pasta / "redes" / (reg + ".gpkg"))
    with rasterio.open(nativos / (fonte_chm(reg) + ".tif")) as chm:
        ida = Transformer.from_crs(EPSG, chm.crs, always_xy=True)
        volta = Transformer.from_crs(chm.crs, EPSG, always_xy=True)
        partes = [medir(pasta, r, chm, ida, volta, rede) for r in linhas]
    return pa.table({k: np.concatenate([p[k] for p in partes]) for k in partes[0]})


def executar(pasta, nativos, processos):
    tab = inventario(pasta / "recortes")
    out = pasta / "out"
    out.mkdir(exist_ok=False)
    tarefas = []
    for _, grupo in tab.groupby("reg", sort=False):
        for i in range(0, len(grupo), 64):
            tarefas.append((pasta, nativos, grupo.iloc[i:i+64].to_dict("records")))
    tmp = out / "parcial.parquet"
    with ProcessPoolExecutor(processos, mp_context=get_context("spawn")) as pool:
        resultados = pool.map(lote, tarefas)
        primeiro = next(resultados)
        total = len(primeiro)
        with pq.ParquetWriter(tmp, primeiro.schema, compression="zstd") as w:
            w.write_table(primeiro)
            for i, parte in enumerate(resultados, start=2):
                total += len(parte)
                w.write_table(parte)
                if i % 10 == 0:
                    print(i, "de", len(tarefas), "lotes medidos", flush=True)
    if total != tab.segmentos.sum() or total != 1179357:
        raise ValueError("Matriz de segmentos incompleta")
    tab.to_csv(out / "mapa.csv", index=False)
    tmp.rename(out / "segmentos.parquet")
    print(total, "segmentos com atributos, alturas e distâncias calculados dos originais.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pasta", type=Path)
    cli.add_argument("nativos", type=Path)
    cli.add_argument("--processos", type=int, choices=range(1, 5), default=2)
    args = cli.parse_args()
    executar(args.pasta, args.nativos, args.processos)
