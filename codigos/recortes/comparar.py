"""Confronta os produtos novos com os controles históricos, após as medições."""
import argparse
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from conferir import ATRIBUTOS


def comparar(pasta, lotes):
    base = pasta / "out"
    chaves = ["tile", "sid", "id", "reg"]
    campos = [*chaves, "pixels", *ATRIBUTOS, "x", "y", "R", "G", "B", "N",
              *[f"h{i}" for i in range(7)], "max_interno"]
    with ZipFile(lotes / "Dados_espaciais_R256.zip") as z:
        anterior = pd.read_parquet(z.open("out/segmentos.parquet"), columns=campos)
    atual = pd.read_parquet(base / "segmentos.parquet", columns=campos)
    anterior.sort_values(["tile", "sid"], ignore_index=True, inplace=True)
    pd.testing.assert_frame_equal(atual, anterior, check_exact=True)
    print(len(atual), "segmentos iguais nos", len(campos), "campos, inclusive h0–h6.")
    del anterior, atual
    # A primeira matriz antecede a inclusão da rede aérea rural. O controle
    # correto das distâncias é a revisão da RGE, com os trechos rurais.
    with ZipFile(lotes / "Experimentos_R256.zip") as z:
        ref = pd.read_parquet(z.open("auditoria_rge/resultados/medicoes.parquet"),
                              columns=chaves + ["cl", "h5", "d_aerea", "p_aerea"])
    d = pd.read_parquet(pasta / "triagem/decisoes.parquet")
    for k in [*chaves, "h5"]:
        np.testing.assert_array_equal(d[k], ref[k], err_msg=k)
    np.testing.assert_array_equal(d.dist_ate3, ref.d_aerea.astype("float32"))
    np.testing.assert_array_equal(d.classe, ref.cl)
    np.testing.assert_array_equal(d.prioridade, ref.p_aerea)
    print("Classes, distâncias da rede final e prioridades conferidas por segmento.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pasta", type=Path)
    cli.add_argument("lotes", type=Path)
    args = cli.parse_args()
    comparar(args.pasta, args.lotes)
