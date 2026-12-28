"""Recalcula as alturas do RS nos dois GeoTIFFs do CHMv2 e confere o slide 31."""

import argparse
import hashlib
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pyproj
import rasterio
import shapely

CODIGOS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(CODIGOS / "segmentacao"), str(CODIGOS / "rge")]
from geometria import integridade
from medir_r256 import CHM, EPSG, alturas, fonte_chm, poligonos
from recalcular import CAMPOS, classificar

ALTURAS = [f"h{i}" for i in range(7)]


def medir_lote(tarefa):
    """O processo abre seus próprios arquivos e devolve as medidas na ordem dos IDs."""
    arquivo, grade, linhas = tarefa
    resultados = []
    with ZipFile(arquivo) as lote, rasterio.open(grade) as chm:
        ida = pyproj.Transformer.from_crs(EPSG, chm.crs, always_xy=True)
        volta = pyproj.Transformer.from_crs(chm.crs, EPSG, always_xy=True)
        for r in linhas:
            dados = lote.read(f"rotulos_qs/{r['id_recorte']}.tif")
            with rasterio.MemoryFile(dados) as mem, mem.open() as src:
                if src.shape != (256, 256) or src.crs.to_epsg() != EPSG:
                    raise ValueError(f"Grade incompatível no recorte {r['tile']}")
                seg, tr = src.read(1), src.transform
            geometrias = poligonos(seg.astype("uint16"), tr)
            if len(geometrias) != r["segmentos"]:
                raise ValueError(f"Contagem divergente no recorte {r['tile']}")
            xy = shapely.get_coordinates(shapely.point_on_surface(geometrias))
            res = alturas(chm, xy, ida, volta, seg, tr)
            resultados.append((r["tile"], xy, res["alt"], res["interno"]))
    return resultados


def conferir_totais(tab, h5):
    # A coluna histórica "classe" antecede a revisão do TGDM.
    arvore = classificar(tab) == 2
    contagens = pd.DataFrame(
        dict(
            reg=tab.reg, seg=1, a=arvore, nula=arvore & (h5 == 0),
            baixa=arvore & (h5 > 0) & (h5 <= 6), alta=arvore & (h5 > 6),
        )
    ).groupby("reg").sum()
    contagens.index = contagens.index.astype(str)
    contagens.loc["total"] = contagens.sum()
    ref = pd.read_csv(CODIGOS.parent / "dados/triagem.csv", index_col="reg")
    pd.testing.assert_frame_equal(contagens, ref[contagens.columns], check_exact=True)
    print(contagens.to_string())


def conferir(entrada, chm, processos):
    for nome, esperado in CHM.items():
        with (chm / f"{nome}.tif").open("rb") as fp:
            if hashlib.file_digest(fp, "sha256").hexdigest() != esperado:
                raise ValueError(f"SHA-256 divergente em {nome}.tif")
    integridade(entrada)
    print("Assinaturas dos dois GeoTIFFs e dos oito ZIPs conferidas.", flush=True)
    with ZipFile(entrada / "Dados_espaciais_R256.zip") as z:
        colunas = ["tile", "sid", "reg", "x", "y", "max_interno", *ALTURAS, *CAMPOS]
        mapa = pd.read_csv(z.open("out/mapa.csv")).sort_values("tile")
        tab = pd.read_parquet(z.open("out/segmentos.parquet"), columns=colunas)
    tab.sort_values(["tile", "sid"], inplace=True, ignore_index=True)
    np.testing.assert_array_equal(mapa.tile, np.arange(5698))
    limites = np.r_[0, mapa.segmentos.cumsum()]
    if limites[-1] != len(tab) or len(tab) != 1179357:
        raise ValueError("Total de segmentos divergente")
    tarefas = []
    for (arquivo, regiao), grupo in mapa.groupby(["arquivo", "regiao"], sort=False):
        caminho = entrada / Path(arquivo).name
        grade = chm / f"{fonte_chm(regiao)}.tif"
        linhas = grupo[["tile", "segmentos", "id_recorte"]].to_dict("records")
        for i in range(0, len(linhas), 100):
            tarefas.append((caminho, grade, linhas[i:i + 100]))

    coords = tab[["x", "y"]].to_numpy()
    controle = tab[ALTURAS].to_numpy()
    h5 = np.empty(len(tab), dtype=controle.dtype)
    vistos = set()
    with ProcessPoolExecutor(processos, mp_context=multiprocessing.get_context("spawn")) as pool:
        for i, lote in enumerate(pool.map(medir_lote, tarefas), 1):
            for tile, xy, alt, interno in lote:
                if tile in vistos:
                    raise ValueError(f"Recorte repetido {tile}")
                vistos.add(tile)
                s = slice(limites[tile], limites[tile + 1])
                msg = f"Recorte {tile}"
                np.testing.assert_array_equal(tab.tile.values[s], tile, err_msg=msg)
                np.testing.assert_array_equal(tab.sid.values[s], np.arange(len(xy)), err_msg=msg)
                np.testing.assert_allclose(xy, coords[s], rtol=0, atol=1e-5, err_msg=msg)
                np.testing.assert_array_equal(alt, controle[s], err_msg=msg)
                np.testing.assert_array_equal(interno, tab.max_interno.values[s], err_msg=msg)
                h5[s] = alt[:, 5]
            if i % 5 == 0 or i == len(tarefas):
                print(len(vistos), "recortes conferidos", flush=True)
    if vistos != set(mapa.tile):
        raise ValueError("Cobertura de recortes incompleta")
    conferir_totais(tab, h5)
    print("Pontos, h0 a h6, max_interno e totais do slide 31 conferidos.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("entrada", type=Path, help="Pasta com os oito ZIPs de LOTES.sha256")
    cli.add_argument("--chm", type=Path, help="Pasta dos dois GeoTIFFs, por padrão a de entrada")
    cli.add_argument("--processos", type=int, choices=range(1, 5), default=1)
    args = cli.parse_args()
    if not __debug__:
        cli.error("Execute sem -O.")
    conferir(args.entrada, args.chm or args.entrada, args.processos)
