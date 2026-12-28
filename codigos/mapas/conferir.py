"""Confere as prioridades dos mapas dos slides 33 a 36 e a triagem do slide 37."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import verificar as v

# SIDs da figura, separados por relação com a linha. As letras A/B são apenas exemplos.
SIDS_MAPAS = {
    99: ((74, 78, 87, 91, 94, 95, 96, 97, 98, 101, 103, 105), (84, 106)),
    871: ((21, 25, 32, 41, 44, 49, 57, 100, 119, 125), (34, 43, 55, 95, 99)),
    2345: ((6, 8, 132), (48, 81)),
    4252: ((48, 61, 67, 68, 74, 87, 90, 97, 98, 132), (10, 18, 70, 122, 133)),
}
CHAVE = ["tile", "sid"]
MEDIDAS = ["pixels", *v.ATRIBUTOS, "nir_g", "exg", "h0", "h5"]


def conferir_exemplos(arquivo, modelo, corte):
    """Verifica os oito segmentos realçados nos slides 33 a 36."""
    e = v.ler("exemplos_integracao")
    pares = [(99, 87, 84), (871, 100, 43), (2345, 132, 81), (4252, 48, 70)]
    esperado = [
        (33 + i, i, t, sid, letra, classe)
        for i, (t, a, b) in enumerate(pares)
        for sid, letra, classe in [(a, "A", 1), (b, "B", 2)]
    ]
    colunas = ["slide", "reg", "tile", "sid", "letra", "classe_mapa"]
    pd.testing.assert_frame_equal(e[colunas], pd.DataFrame(esperado, columns=colunas))
    v.conferir(v.filtro(e, corte).all(), "Exemplo rejeitado pelo filtro")
    v.conferir(
        (modelo.predict(e[v.ATRIBUTOS].to_numpy()) == 1).all(), "Classe divergente"
    )
    v.conferir(
        e.h5.gt(6).all() and e.d_m.between(0, 3).all(), "Exemplo fora da triagem"
    )
    np.testing.assert_array_equal(e.letra.eq("A"), e.d_m.eq(0))
    np.testing.assert_array_equal(e.h5, [7, 18, 8, 7, 10, 11, 12, 10])
    np.testing.assert_allclose(e.d_m.round(2), [0, 2.22, 0, 1.71, 0, 0.47, 0, 1.60])
    conferir_prioridades(arquivo, modelo, corte, e)
    print("Slides 33 a 36 conferidos nos oito segmentos A e B.")


def conferir_prioridades(arquivo, modelo, corte, exemplos):
    """Confere todos os destaques dos quatro mapas, com ou sem a matriz privada."""
    p = v.ler("prioridades_integracao")
    tab = v.ler("recortes").set_index("tile").loc[list(SIDS_MAPAS)]
    for campo in ["slide", "reg", "tile", "sid", "classe_mapa", "pixels", "partes"]:
        v.conferir(pd.api.types.is_integer_dtype(p[campo]), f"{campo} deve ser inteiro")
    v.conferir(not p.duplicated(CHAVE).any(), "Prioridade repetida no mesmo recorte")
    col = ["slide", "reg", "tile", "sid", "classe_mapa"]
    sids = [
        (33 + i, i, tile, sid, classe)
        for i, (tile, grupos) in enumerate(SIDS_MAPAS.items())
        for classe, grupo in enumerate(grupos, 1)
        for sid in grupo
    ]
    base = p.sort_values(CHAVE).reset_index(drop=True)
    pd.testing.assert_frame_equal(base[col], pd.DataFrame(sorted(sids), columns=col))
    np.testing.assert_array_equal(p.reg, p.tile.map(tab.reg))
    v.conferir(
        (p.sid.ge(0) & p.sid.lt(p.tile.map(tab.seg))).all(), "SID fora do recorte"
    )
    medidas = MEDIDAS + ["d_m"]
    v.conferir(
        np.isfinite(p[medidas]).all().all(), "Medida de prioridade ausente ou infinita"
    )
    atributos = p[[*v.ATRIBUTOS, "nir_g", "exg"]]
    v.conferir(
        atributos.ge(0).all().all() and atributos.le(1).all().all(),
        "Atributos de prioridade fora de faixa",
    )
    v.conferir(
        p.pixels.gt(0).all() and p.groupby("tile").pixels.sum().le(256**2).all(),
        "Área incompatível com o recorte",
    )
    v.conferir(
        p[["x_m", "y_m"]].apply(lambda a: a.between(0, 128)).all().all(),
        "Ponto de consulta fora do recorte",
    )
    duas = (p.tile.eq(99) & p.sid.eq(87)) | (p.tile.eq(4252) & p.sid.eq(98))
    np.testing.assert_array_equal(p.partes, np.where(duas, 2, 1))
    v.conferir(
        p.h0.ge(0).all()
        and p.h5.ge(p.h0).all()
        and p.h5.gt(6).all()
        and p.d_m.between(0, 3).all(),
        "Porte ou distância incompatível com a triagem",
    )
    np.testing.assert_array_equal(p.classe_mapa, np.where(p.d_m.eq(0), 1, 2))
    v.conferir(v.filtro(p, corte).all(), "O filtro rejeitou uma prioridade do mapa")
    v.conferir(
        (modelo.predict(p[v.ATRIBUTOS].to_numpy()) == 1).all(),
        "O Extra Trees não confirmou a classe árvore",
    )
    totais = (
        p.assign(inter=p.d_m.eq(0), lat=p.d_m.gt(0))
        .groupby("tile")[["inter", "lat"]]
        .sum()
    )
    pd.testing.assert_frame_equal(totais, tab[["inter", "lat"]], check_dtype=False)
    # Compara os dois destaques de cada slide com todos os campos do CSV de exemplos.
    pares = p[p.letra.notna()].sort_values(["slide", "letra"]).reset_index(drop=True)
    pd.testing.assert_frame_equal(pares[exemplos.columns], exemplos, check_exact=True)
    area1 = base[base.tile.eq(99)]
    np.testing.assert_array_equal(
        area1.h5, [10, 15, 18, 7, 10, 14, 14, 7, 17, 17, 17, 8, 13, 8]
    )
    np.testing.assert_allclose(
        area1.loc[area1.d_m.gt(0), "d_m"], [2.222736, 1.100068], atol=1e-6, rtol=0
    )
    if arquivo is not None:
        conferir_selecao(arquivo, modelo, corte, tab, p)
    print(
        f"Mapas da defesa com {len(p)} segmentos em {p.partes.sum()} partes, "
        f"{totais.inter.sum()} interseções e {totais.lat.sum()} laterais."
    )
    print(totais.assign(total=totais.inter + totais.lat).to_string())


def conferir_selecao(arquivo, modelo, corte, tab, p):
    """Refaz a seleção a partir de todos os segmentos, inclusive os não destacados."""
    bruto = pd.read_parquet(
        arquivo,
        engine="pyarrow",
        use_threads=False,
        filters=[("tile", "in", list(SIDS_MAPAS))],
        columns=CHAVE + MEDIDAS + ["dist_ate3", "x", "y"],
    )
    esperado = pd.MultiIndex.from_tuples(
        [(t, sid) for t, n in tab.seg.items() for sid in range(n)], names=CHAVE
    )
    pd.testing.assert_index_equal(
        bruto.set_index(CHAVE).sort_index().index, esperado, exact=False
    )
    cand = bruto[v.filtro(bruto, corte)]
    np.testing.assert_array_equal(cand.groupby("tile").size(), tab.cand)
    arv = cand[modelo.predict(cand[v.ATRIBUTOS].to_numpy()) == 1]
    np.testing.assert_array_equal(arv.groupby("tile").size(), tab.a)
    selecionado = (
        arv[arv.h5.gt(6) & arv.dist_ate3.between(0, 3)].set_index(CHAVE).sort_index()
    )
    publicado = p.set_index(CHAVE).sort_index()
    pd.testing.assert_index_equal(selecionado.index, publicado.index, exact=False)
    np.testing.assert_allclose(
        publicado[MEDIDAS], selecionado[MEDIDAS], rtol=0, atol=1e-12
    )
    np.testing.assert_allclose(publicado.d_m, selecionado.dist_ate3, rtol=0, atol=1e-6)
    np.testing.assert_array_equal(publicado.d_m.eq(0), selecionado.dist_ate3.eq(0))
    # A origem métrica inferida dos pontos deve coincidir em toda a grade.
    tiles = publicado.index.get_level_values("tile")
    x0 = selecionado.x - publicado.x_m - tiles.map(tab.coluna) * 128
    y0 = selecionado.y + publicado.y_m + tiles.map(tab.linha) * 128
    np.testing.assert_allclose(x0, x0.iloc[0], atol=1e-6, rtol=0)
    np.testing.assert_allclose(y0, y0.iloc[0], atol=1e-6, rtol=0)
    print(f"Parquet conferido em todos os {len(bruto)} segmentos dos quatro mapas.")


def auditar(arquivo=None):
    r = v.ler("referencias")
    corte = v.ler("percentis").loc[lambda x: x.regra.eq(0.015), "corte"].item()
    np.testing.assert_array_equal(v.filtro(r, corte), r.passa)
    treino = r[r.passa & r.uso.eq("T")]
    params = v.ler("parametros").query("k == 'ET' and ndvi == 1").params.item()
    modelo = v.ajustar("ET", params, treino, v.ATRIBUTOS)
    conferir_exemplos(arquivo, modelo, corte)
    v.triagem(v.ler("recortes"))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--segmentos", type=Path, help="Parquet privado com os atributos dos segmentos"
    )
    auditar(cli.parse_args().segmentos)
