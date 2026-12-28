"""Compara os produtos de recortar_256.py com o acervo e repete a classificação."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio as rio

from grade_256 import EPSG, Grade, NOMES, PIXELS

AQUI = Path(__file__).resolve().parent
ATRIBUTOS = ["brilho", "bordas", "ndvi", "nir_g", "exg"]


def conferir_grade(pasta, pacote, tmp):
    meta = json.loads((pasta / "origens.json").read_text(encoding="utf-8"))
    if meta != json.loads(pacote.read("out/recorte/origens.json")):
        raise ValueError("As imagens, bandas ou parâmetros diferem dos originais")

    def comparar(nome):
        controle = tmp / nome
        controle.write_bytes(pacote.read("out/recorte/" + nome))
        esperado = gpd.read_file(controle)
        atual = gpd.read_file(pasta / nome)
        if atual.crs != esperado.crs or atual.crs.to_epsg() != EPSG:
            raise ValueError(f"Projeção incorreta em {nome}")
        pd.testing.assert_frame_equal(
            atual.drop(columns="geometry"), esperado.drop(columns="geometry"), check_exact=True
        )
        if not atual.geom_equals(esperado).all():
            raise ValueError(f"Geometria diferente em {nome}")
        return atual

    comparar("zona_treino.gpkg")
    grade = comparar("grade.gpkg")
    aceitos = grade[grade.motivo == "aceito"].reset_index(drop=True)
    with pacote.open("out/mapa.csv") as f:
        mapa = pd.read_csv(f, float_precision="round_trip").sort_values("tile", ignore_index=True)
    publico = pd.read_csv(AQUI.parents[1] / "dados/recortes.csv").sort_values("tile", ignore_index=True)
    if len(grade) != 8867 or len(aceitos) != 5698:
        raise ValueError("A grade não corresponde à da defesa")
    np.testing.assert_array_equal(mapa.tile, np.arange(len(aceitos)))
    for campo in ("id_recorte", "regiao", "linha", "coluna", "hash_pixels", "segmentos"):
        np.testing.assert_array_equal(aceitos[campo], mapa[campo], err_msg=campo)
    np.testing.assert_array_equal(publico.tile, mapa.tile)
    np.testing.assert_array_equal(publico.reg, mapa.reg)
    np.testing.assert_array_equal(publico.reg, aceitos.regiao.map(list(NOMES).index))
    np.testing.assert_array_equal(publico.seg, aceitos.segmentos)
    for eixo in ("linha", "coluna"):
        np.testing.assert_array_equal(publico[eixo], aceitos[eixo] - aceitos[eixo].min())
    print(len(grade), "posições,", len(aceitos), "recortes aceitos. Geometria e inventário conferidos.",
          flush=True)
    return Grade(*meta["origem"]), mapa


@lru_cache(maxsize=7)
def abrir_lote(caminho):
    return ZipFile(caminho)


def conferir_recorte(tarefa):
    pasta, lote, chave, trans, assinatura = tarefa

    def ler(subpasta, bandas):
        with rio.open(pasta / subpasta / (chave + ".tif")) as ds:
            if (ds.crs.to_epsg() != EPSG or ds.transform != trans
                    or ds.shape != (PIXELS, PIXELS) or ds.count != bandas):
                raise ValueError(f"Grade inválida em {subpasta}/{chave}")
            return ds.read()

    rgb, ms, rotulos = ler("rgb", 3), ler("imagens", 4), ler("rotulos_qs", 1)
    if hashlib.sha256(rgb.tobytes() + ms.tobytes()).hexdigest() != assinatura:
        raise ValueError(f"Pixels divergentes em {chave}")
    dados = abrir_lote(lote).read(f"rotulos_qs/{chave}.tif")
    with rio.MemoryFile(dados) as arquivo, arquivo.open() as controle:
        if controle.transform != trans or controle.crs.to_epsg() != EPSG:
            raise ValueError(f"Referência espacial divergente em {chave}")
        np.testing.assert_array_equal(rotulos, controle.read(), err_msg=chave)
    ids = rotulos.ravel()
    n = np.bincount(ids)
    with np.load(pasta / "atributos" / (chave + ".npz"), allow_pickle=False) as f:
        np.testing.assert_array_equal(n, f["n"], err_msg=chave)
        atributos = f["X"]
    r, g, b, nir = ms.astype("float32")
    fracoes = [np.bincount(ids, weights=cond.ravel()) / n for cond in (nir > g, 2 * g > r + b)]
    return n, np.column_stack([atributos, *fracoes])


def reconstruir(pasta, lotes, tmp, processos):
    with ZipFile(lotes / "Dados_espaciais_R256.zip") as pacote:
        grade, mapa = conferir_grade(pasta, pacote, tmp)
        campos = ["reg", "tile", "sid", "pixels", "h5", "dist_ate3", *ATRIBUTOS]
        with pacote.open("out/segmentos.parquet") as f:
            tab = pd.read_parquet(f, columns=campos).sort_values(["tile", "sid"], ignore_index=True)

    tarefas = (
        (pasta, lotes / Path(t.arquivo).name, t.id_recorte,
         grade.transform(t.linha, t.coluna), t.hash_pixels)
        for t in mapa.itertuples()
    )
    esperado = tab[ATRIBUTOS].to_numpy()
    valores = np.empty_like(esperado)
    inicio = 0
    with ProcessPoolExecutor(processos) as pool:
        for tile, (n, x) in enumerate(pool.map(conferir_recorte, tarefas, chunksize=4)):
            fim = inicio + len(n)
            trecho = slice(inicio, fim)
            np.testing.assert_array_equal(tab.tile.values[trecho], tile)
            np.testing.assert_array_equal(tab.sid.values[trecho], np.arange(len(n)))
            np.testing.assert_array_equal(tab.pixels.values[trecho], n)
            np.testing.assert_array_equal(x, esperado[trecho], err_msg=f"Recorte {tile}")
            valores[trecho] = x
            inicio = fim
            if (tile + 1) % 500 == 0:
                print(tile + 1, "recortes e", fim, "segmentos conferidos.", flush=True)
    if inicio != len(tab) or inicio != 1179357:
        raise ValueError("Número de segmentos divergente")
    print(len(mapa), "recortes com pixels e rótulos iguais. Cinco atributos idênticos em",
          inicio, "segmentos.", flush=True)
    # As etapas altura e rede verificam à parte os controles espaciais usados aqui.
    tab[ATRIBUTOS] = valores
    tab.to_parquet(tmp / "recalculado.parquet", index=False)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pasta", type=Path, help="Saída completa de recortar_256.py")
    cli.add_argument("lotes", type=Path, help="Pasta com os oito ZIPs de LOTES.sha256")
    cli.add_argument("--processos", type=int, choices=range(1, 5), default=2)
    args = cli.parse_args()
    if not __debug__:
        cli.error("Execute sem -O.")
    with TemporaryDirectory() as d:
        tmp = Path(d)
        reconstruir(args.pasta, args.lotes, tmp, args.processos)
        subprocess.run([sys.executable, AQUI.parent / "verificar.py", "--segmentos",
                        tmp / "recalculado.parquet"], check=True)


if __name__ == "__main__":
    main()
