"""Recorta a rede da BDGD nas janelas das ortoimagens, sem camadas arquivadas."""
import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import rasterio

from grade_256 import NOMES
from recortar_256 import ler_regiao

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rge"))
from bdgd import EDICAO, extrair
from rede_rge import gravar, ler_rge, selecionar


def preparar(acervo, destino):
    destino.mkdir(parents=True, exist_ok=False)
    with TemporaryDirectory() as tmp:
        fonte = extrair(acervo / "nativos" / (EDICAO + ".zip"), Path(tmp))
        for nome in NOMES:
            with rasterio.open(ler_regiao(acervo / "imagens", nome)[0]) as rgb:
                if rgb.crs.to_epsg() != 31982:
                    raise ValueError(f"Projeção inesperada em {nome}")
                linhas, postes = ler_rge(fonte, rgb.bounds)
            rede = selecionar(linhas)
            gravar(destino / (nome + ".gpkg"), rede, postes)
            print(nome, len(rede), "trechos aéreos e", len(postes), "postes na janela")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("acervo", type=Path)
    cli.add_argument("destino", type=Path)
    args = cli.parse_args()
    preparar(args.acervo, args.destino)
