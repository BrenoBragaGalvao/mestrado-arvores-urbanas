"""Treina o TGDM fixo e produz escores, classes e prioridades da nova extração."""
import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import verificar as v


def decidir(escore, h, d):
    """Classes 0 excluído, 1 gramínea, 2 árvore. Prioridades 1 interseção, 2 lateral."""
    cl = np.select([np.isnan(escore), escore > .50], [0, 2], 1).astype("uint8")
    aptos = (cl == 2) & (h > 6)
    prioridade = np.select([aptos & (d == 0), aptos & (d > 0) & (d <= 3)],
                           [1, 2], 0).astype("uint8")
    return cl, prioridade


def prever(t, modelo, corte):
    ok = v.filtro(t, corte).to_numpy()
    escores = np.full(len(t), np.nan)
    if ok.any():
        escores[ok] = modelo.predict_proba(t.loc[ok, v.ATRIBUTOS].to_numpy())[:, 1]
    if not np.isfinite(escores[ok]).all() or not t.h5.ge(0).all() or not t.dist_ate3.ge(0).all():
        raise ValueError("Escore, altura ou distância inválidos")
    cl, pri = decidir(escores, t.h5.to_numpy(), t.dist_ate3.to_numpy())
    arv = cl == 2
    contagens = pd.DataFrame(dict(tile=t.tile, seg=1, cand=ok, g=cl == 1, a=arv,
        nula=arv & t.h5.eq(0), baixa=arv & t.h5.gt(0) & t.h5.le(6),
        alta=arv & t.h5.gt(6), inter=pri == 1, lat=pri == 2))
    saida = t[["id", "tile", "sid", "reg", "x", "y", "h5", "dist_ate3"]].copy()
    saida["tgdm"], saida["classe"], saida["prioridade"] = escores, cl, pri
    return pa.Table.from_pandas(saida, preserve_index=False), contagens.groupby("tile").sum()


def executar(pasta):
    part = pd.read_csv(pasta / "amostras/particoes.csv").set_index("tile")
    refs = pd.read_csv(pasta / "amostras/referencias.csv", float_precision="round_trip")
    params = v.ler("parametros")
    corte = v.comparar(refs, params)
    config = params.query("k == 'ET' and ndvi == 1").params.item()
    modelo = v.ajustar("ET", config, refs[refs.passa & (refs.uso == "T")], v.ATRIBUTOS)
    matriz = pq.ParquetFile(pasta / "out/segmentos.parquet")
    destino = pasta / "triagem"
    destino.mkdir(exist_ok=False)
    resumo = []
    writer = None
    try:
        for lote in matriz.iter_batches(65536):
            previsoes, contagens = prever(lote.to_pandas(), modelo, corte)
            if writer is None:
                writer = pq.ParquetWriter(destino / "decisoes.parquet", previsoes.schema,
                                          compression="zstd")
            writer.write_table(previsoes)
            resumo.append(contagens)
    finally:
        if writer is not None:
            writer.close()

    por_recorte = pd.concat(resumo).groupby(level=0).sum()
    por_recorte.index = por_recorte.index.astype("int64")
    publico = v.ler("recortes").sort_values("tile").set_index("tile")
    pd.testing.assert_frame_equal(por_recorte, publico[por_recorte.columns],
                                  check_dtype=False, check_exact=True)
    reg = por_recorte.groupby(part.reg).sum()
    reg.index = reg.index.astype(str)
    reg.loc["total"] = reg.sum()
    reg["pri"] = reg.inter + reg.lat
    pd.testing.assert_frame_equal(reg, v.ler("triagem").set_index("reg"), check_exact=True)
    part.join(por_recorte).to_csv(destino / "recortes.csv")
    reg.to_csv(destino / "triagem.csv")
    print(reg.to_string())
    print("Contagens conferidas por recorte, região e total.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pasta", type=Path)
    executar(cli.parse_args().pasta)
