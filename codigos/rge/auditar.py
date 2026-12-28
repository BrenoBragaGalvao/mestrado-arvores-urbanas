"""Reproduz o impacto da rede aérea rural com as tabelas públicas do TGDM."""

from pathlib import Path

import numpy as np
import pandas as pd

DADOS = Path(__file__).resolve().parents[2] / "dados"


def distancias():
    d = pd.read_csv(DADOS / "rge/distancias.csv", float_precision="round_trip")
    if (
        len(d) != 3859
        or d.duplicated(["tile", "sid"]).any()
        or not d.cl.isin([0, 1, 2]).all()
        or not d.h5.ge(0).all()
        or not d.d_aerea.between(0, 3).all()
        or not d.d_antes.gt(d.d_aerea).all()
    ):
        raise ValueError("Os segmentos alterados ou suas distâncias são inconsistentes.")
    return d


def atualizar_distancias(tab, arvore):
    """Corrige a matriz histórica em memória, preservando a ordem dos segmentos."""
    d = distancias()
    base = pd.MultiIndex.from_frame(tab[["tile", "sid"]])
    pos = base.get_indexer(pd.MultiIndex.from_frame(d[["tile", "sid"]]))
    if (pos < 0).any():
        raise ValueError("A matriz não contém todos os segmentos auditados.")
    np.testing.assert_array_equal(arvore[pos], d.cl.eq(2))
    np.testing.assert_array_equal(tab.h5.iloc[pos], d.h5)
    origem = tab.dist_ate3.to_numpy(dtype=float, copy=True)
    comparado = origem[pos]
    if np.allclose(comparado, d.d_aerea, rtol=0, atol=1e-6):
        return origem
    np.testing.assert_allclose(
        comparado,
        d.d_antes,
        rtol=0,
        atol=1e-6,
        err_msg="Matriz incompatível com a edição auditada da RGE",
    )
    origem[pos] = d.d_aerea
    return origem


def contar(d, distancia):
    elegivel = d.cl.eq(2) & d.h5.gt(6)
    return pd.DataFrame(
        {"inter": elegivel & distancia.eq(0), "lat": elegivel & distancia.gt(0) & distancia.le(3)}
    )


def auditar():
    atual = pd.read_csv(DADOS / "recortes.csv").set_index("tile", verify_integrity=True)
    anterior = pd.read_csv(DADOS / "rge/anterior.csv").set_index("tile", verify_integrity=True)
    d = distancias()
    np.testing.assert_array_equal(atual.index, np.arange(5698))
    np.testing.assert_array_equal(atual.index, anterior.index)
    if not (d.sid.ge(0) & d.sid.lt(d.tile.map(atual.seg))).all():
        raise ValueError("Segmento fora da grade.")
    np.testing.assert_array_equal(d.tile.map(atual.reg).unique(), [2])
    antes = contar(d, d.d_antes)
    depois = contar(d, d.d_aerea)
    delta = depois.astype(int) - antes.astype(int)
    por_recorte = delta.groupby(d.tile).sum().reindex(atual.index, fill_value=0)
    comparado = anterior + por_recorte
    pd.testing.assert_frame_equal(comparado, atual[["inter", "lat"]])
    regional = comparado.groupby(atual.reg).sum()
    regional.index = regional.index.astype(str)
    regional.loc["total"] = regional.sum()
    regional["pri"] = regional.inter + regional.lat
    publicado = pd.read_csv(DADOS / "triagem.csv").set_index("reg")
    pd.testing.assert_frame_equal(regional, publicado[regional.columns])
    mudancas = (
        int((depois.inter & ~antes.any(axis=1)).sum()),
        int((depois.lat & ~antes.any(axis=1)).sum()),
        int((depois.inter & antes.lat).sum()),
        int((~depois.any(axis=1) & antes.any(axis=1)).sum()),
        d.tile[delta.ne(0).any(axis=1)].nunique(),
    )
    np.testing.assert_array_equal(mudancas, [487, 292, 1, 0, 107])
    np.testing.assert_array_equal(regional.loc["total"], [7374, 4290, 11664])
    rede = pd.read_csv(DADOS / "rge/rede_regional.csv").set_index("regiao")
    tipo = pd.read_csv(DADOS / "rge/tipos_de_instalacao.csv")
    rural = tipo[tipo.tipo.eq("RD_AER_RUR")]
    for nivel, antes in [("BT", "MT"), ("MT", "BT"), ("AT", "AT")]:
        for sufixo, chave in [("", "janela"), ("_ate3m", "trechos_ate3m")]:
            original = rede[antes + "_antes" + sufixo]
            np.testing.assert_array_equal(original, rede[nivel + "_rotulos" + sufixo])
            acrescimo = rural.loc[rural.nivel.eq(nivel)].groupby("regiao")[chave].sum()
            corrigida = original + acrescimo.reindex(rede.index, fill_value=0)
            np.testing.assert_array_equal(corrigida, rede[nivel + "_aerea" + sufixo])
    np.testing.assert_array_equal(rede.postes_rge, [7826, 12238, 3304, 9176])
    print(regional.to_string())
    print(
        f"{len(d)} distâncias alteradas. {mudancas[0] + mudancas[1]} novas prioridades, "
        f"{mudancas[2]} passagem de lateral para interseção e {mudancas[3]} exclusões."
    )


if __name__ == "__main__":
    auditar()
