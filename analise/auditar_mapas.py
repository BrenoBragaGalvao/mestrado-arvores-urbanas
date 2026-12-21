"""Confere os quatro mapas da defesa e os cinco recortes da auditoria original.

A revisão visual sinaliza casos para conferência. Não atribui rótulos de
referência, não altera o treino e não estima uma taxa de erro populacional.
"""
import argparse
from pathlib import Path

if __package__:
    from . import verificar as v
else:
    import verificar as v

import numpy as np
import pandas as pd

# Pares da auditoria original, independentes dos destaques da defesa. Cada tupla contém sid, h0, h5 e distância em metros.
PARES_AUDITORIA = {
    107: ((75, 0, 7, 0), (145, 7, 8, 1.489310)),
    871: ((134, 0, 1, 1.231652), (21, 0, 9, 0)),
    2345: ((81, 10, 11, 0.468616), (26, 0, 8, 3.622861)),
    4252: ((87, 0, 11, 0), (72, 0, 3, 0)),
    4705: ((24, 0, 4, 0), (34, 9, 14, 2.329752)),
}
# SIDs da figura, separados por relação com a linha. As letras A/B são apenas exemplos.
SIDS_MAPAS = {
    99: ((74, 78, 87, 91, 94, 95, 96, 97, 98, 101, 103, 105), (84, 106)),
    871: ((21, 25, 32, 41, 44, 49, 57, 100, 119, 125), (34, 43, 55, 95, 99)),
    2345: ((6, 8, 132), (48, 81)),
    4252: ((48, 61, 67, 68, 74, 87, 90, 97, 98, 132), (10, 18, 70, 122, 133)),
}
REVISOES = ["via", "construcao", "sombra", "borda", "sem_alerta"]
CHAVE = ["tile", "sid"]
MEDIDAS = ["pixels", *v.ATRIBUTOS, "nir_g", "exg", "h0", "h5"]


def conferir_csv(d, tab, referencias):
    v.conferir(len(d) == 272 and not d.duplicated(CHAVE).any(), "Segmentos ausentes ou repetidos")
    v.conferir(set(d.tile) == set(PARES_AUDITORIA), "Conjunto de recortes divergente")
    v.conferir(not d.tile.isin(referencias.tile).any(), "Há recortes com rótulos de referência")
    v.conferir(d.revisao.isin(REVISOES).all(), "Código de revisão desconhecido")
    v.conferir(np.isfinite(d[MEDIDAS + ["d_m"]]).all().all(), "Medida ausente ou infinita")
    for campo in ["tile", "sid", "pixels", "classe_mapa"]:
        v.conferir(pd.api.types.is_integer_dtype(d[campo]), f"{campo} deve ser inteiro")
    v.conferir((d.sid.ge(0) & d.sid.lt(d.tile.map(tab.seg))).all(), "Identificador inválido")
    v.conferir(d.pixels.gt(0).all() and d.groupby("tile").pixels.sum().le(256**2).all(),
               "Área em pixels incompatível com os recortes")
    v.conferir((d.h0.ge(0) & d.h5.ge(d.h0) & d.d_m.ge(0)).all(), "Altura ou distância inválida")
    v.conferir(d[["brilho", "bordas", "ndvi", "nir_g", "exg"]].le(1).all().all()
               and d[["brilho", "bordas"]].ge(0).all().all(), "Atributos fora de faixa")

    casos = d[d.letra.notna()].set_index(["tile", "letra"])
    v.conferir(casos.index.is_unique and len(casos) == 10, "São esperados cinco pares A e B")
    for tile, par in PARES_AUDITORIA.items():
        for letra, esperado in zip("AB", par, strict=True):
            linha = casos.loc[(tile, letra), ["sid", "h0", "h5", "d_m"]]
            np.testing.assert_allclose(linha.to_numpy(float), esperado, rtol=0, atol=1e-6,
                                       err_msg=f"Exemplo {tile} {letra}")

    # A altura zero tem precedência sobre a distância. As classes 1 e 2 são prioritárias.
    classe = np.select([d.h5.eq(0), d.d_m.gt(3), d.h5.le(6), d.d_m.eq(0)], [5, 4, 3, 1], default=2)
    np.testing.assert_array_equal(classe, d.classe_mapa, err_msg="Classe de porte e proximidade")
    resumo = d.assign(a=1, nula=d.h5.eq(0), baixa=d.h5.gt(0) & d.h5.le(6), alta=d.h5.gt(6),
                      inter=classe == 1, lat=classe == 2)
    campos = ["a", "nula", "baixa", "alta", "inter", "lat"]
    pd.testing.assert_frame_equal(resumo.groupby("tile")[campos].sum(), tab[campos], check_dtype=False)


def conferir_parquet(arquivo, d, tab, modelo, corte):
    """Reclassifica todos os segmentos dos recortes, sem usar as previsões arquivadas."""
    bruto = pd.read_parquet(arquivo, engine="pyarrow", filters=[("tile", "in", list(PARES_AUDITORIA))],
                            columns=CHAVE + MEDIDAS + ["dist_ate3"])
    v.conferir(not bruto.duplicated(CHAVE).any(), "Segmento repetido no Parquet")
    np.testing.assert_array_equal(bruto.groupby("tile").size(), tab.seg)
    candidatos = bruto[v.filtro(bruto, corte)]
    np.testing.assert_array_equal(candidatos.groupby("tile").size(), tab.cand)
    arvore = modelo.predict(candidatos[v.ATRIBUTOS].to_numpy()) == 1
    previsto = candidatos[arvore].set_index(CHAVE).sort_index()
    auditado = d.set_index(CHAVE).sort_index()
    pd.testing.assert_index_equal(previsto.index, auditado.index, exact=False)
    np.testing.assert_allclose(previsto[MEDIDAS], auditado[MEDIDAS], rtol=0, atol=1e-12)
    # O acervo codifica distâncias superiores a 3 m como infinito.
    truncada = np.where(auditado.d_m > 3, np.inf, auditado.d_m)
    np.testing.assert_allclose(previsto.dist_ate3, truncada, rtol=0, atol=1e-6)
    print(f"Parquet conferido em {len(bruto)} segmentos. Distâncias verificadas até 3 m.")


def conferir_exemplos(arquivo, modelo, corte, auditoria):
    """Verifica os oito segmentos realçados nos slides 29 a 32."""
    e = v.ler("exemplos_integracao")
    pares = [(99, 87, 84), (871, 100, 43), (2345, 132, 81), (4252, 48, 70)]
    esperado = [(29 + i, i, t, sid, letra, classe)
                for i, (t, a, b) in enumerate(pares)
                for sid, letra, classe in [(a, "A", 1), (b, "B", 2)]]
    colunas = ["slide", "reg", "tile", "sid", "letra", "classe_mapa"]
    pd.testing.assert_frame_equal(e[colunas], pd.DataFrame(esperado, columns=colunas))
    v.conferir(v.filtro(e, corte).all(), "Exemplo rejeitado pelo filtro")
    v.conferir((modelo.predict(e[v.ATRIBUTOS].to_numpy()) == 1).all(), "Classe divergente")
    v.conferir(e.h5.gt(6).all() and e.d_m.between(0, 3).all(), "Exemplo fora da triagem")
    np.testing.assert_array_equal(e.letra.eq("A"), e.d_m.eq(0))
    np.testing.assert_array_equal(e.h5, [7, 18, 8, 7, 10, 11, 12, 10])
    np.testing.assert_allclose(e.d_m.round(2), [0, 2.22, 0, 1.71, 0, .47, 0, 1.60])
    conferir_prioridades(arquivo, modelo, corte, auditoria, e)
    print("Slides 29 a 32 conferidos nos oito segmentos A e B.")


def conferir_prioridades(arquivo, modelo, corte, auditoria, exemplos):
    """Confere todos os destaques dos quatro mapas, com ou sem a matriz privada."""
    p = v.ler("prioridades_integracao")
    tab = v.ler("recortes").set_index("tile").loc[list(SIDS_MAPAS)]
    for campo in ["slide", "reg", "tile", "sid", "classe_mapa", "pixels", "partes"]:
        v.conferir(pd.api.types.is_integer_dtype(p[campo]), f"{campo} deve ser inteiro")
    v.conferir(not p.duplicated(CHAVE).any(), "Prioridade repetida no mesmo recorte")
    col = ["slide", "reg", "tile", "sid", "classe_mapa"]
    sids = [(29 + i, i, tile, sid, classe)
            for i, (tile, grupos) in enumerate(SIDS_MAPAS.items())
            for classe, grupo in enumerate(grupos, 1) for sid in grupo]
    base = p.sort_values(CHAVE).reset_index(drop=True)
    pd.testing.assert_frame_equal(base[col], pd.DataFrame(sorted(sids), columns=col))
    np.testing.assert_array_equal(p.reg, p.tile.map(tab.reg))
    v.conferir((p.sid.ge(0) & p.sid.lt(p.tile.map(tab.seg))).all(), "SID fora do recorte")
    medidas = MEDIDAS + ["d_m"]
    v.conferir(np.isfinite(p[medidas]).all().all(), "Medida de prioridade ausente ou infinita")
    atributos = p[[*v.ATRIBUTOS, "nir_g", "exg"]]
    v.conferir(atributos.ge(0).all().all() and atributos.le(1).all().all(),
               "Atributos de prioridade fora de faixa")
    v.conferir(p.pixels.gt(0).all() and p.groupby("tile").pixels.sum().le(256**2).all(),
               "Área incompatível com o recorte")
    v.conferir(p[["x_m", "y_m"]].apply(lambda a: a.between(0, 128)).all().all(),
               "Ponto de consulta fora do recorte")
    duas = (p.tile.eq(99) & p.sid.eq(87)) | (p.tile.eq(4252) & p.sid.eq(98))
    np.testing.assert_array_equal(p.partes, np.where(duas, 2, 1))
    v.conferir(p.h0.ge(0).all() and p.h5.ge(p.h0).all() and p.h5.gt(6).all()
               and p.d_m.between(0, 3).all(), "Porte ou distância incompatível com a triagem")
    np.testing.assert_array_equal(p.classe_mapa, np.where(p.d_m.eq(0), 1, 2))
    v.conferir(v.filtro(p, corte).all(), "O filtro rejeitou uma prioridade do mapa")
    v.conferir((modelo.predict(p[v.ATRIBUTOS].to_numpy()) == 1).all(),
               "O Extra Trees não confirmou a classe árvore")
    totais = p.assign(inter=p.d_m.eq(0), lat=p.d_m.gt(0)).groupby("tile")[["inter", "lat"]].sum()
    pd.testing.assert_frame_equal(totais, tab[["inter", "lat"]], check_dtype=False)
    # Compara os dois destaques de cada slide com todos os campos do CSV de exemplos.
    pares = p[p.letra.notna()].sort_values(["slide", "letra"]).reset_index(drop=True)
    pd.testing.assert_frame_equal(pares[exemplos.columns], exemplos, check_exact=True)
    # Os pares da auditoria têm letras próprias. Relacionam-se pelo recorte e pelo SID.
    antiga = auditoria[auditoria.tile.isin(SIDS_MAPAS) & auditoria.classe_mapa.isin([1, 2])]
    comum = p[p.tile.isin(PARES_AUDITORIA)]
    cols = medidas + ["classe_mapa"]
    pd.testing.assert_frame_equal(comum.set_index(CHAVE)[cols].sort_index(),
                                  antiga.set_index(CHAVE)[cols].sort_index(), check_exact=True)
    # O recorte 99 substituiu o 107 e não faz parte da auditoria original.
    area1 = base[base.tile.eq(99)]
    np.testing.assert_array_equal(area1.h5, [10, 15, 18, 7, 10, 14, 14, 7, 17, 17, 17, 8, 13, 8])
    np.testing.assert_allclose(area1.loc[area1.d_m.gt(0), "d_m"], [2.222736, 1.100068],
                               atol=1e-6, rtol=0)
    if arquivo is not None:
        conferir_selecao(arquivo, modelo, corte, tab, p)
    print(f"Mapas da defesa com {len(p)} segmentos em {p.partes.sum()} partes, "
          f"{totais.inter.sum()} interseções e {totais.lat.sum()} laterais.")
    print(totais.assign(total=totais.inter + totais.lat).to_string())


def conferir_selecao(arquivo, modelo, corte, tab, p):
    """Refaz a seleção a partir de todos os segmentos, inclusive os não destacados."""
    bruto = pd.read_parquet(arquivo, engine="pyarrow", filters=[("tile", "in", list(SIDS_MAPAS))],
                            columns=CHAVE + MEDIDAS + ["dist_ate3", "x", "y"])
    esperado = pd.MultiIndex.from_tuples([(t, sid) for t, n in tab.seg.items() for sid in range(n)],
                                         names=CHAVE)
    pd.testing.assert_index_equal(bruto.set_index(CHAVE).sort_index().index, esperado, exact=False)
    cand = bruto[v.filtro(bruto, corte)]
    np.testing.assert_array_equal(cand.groupby("tile").size(), tab.cand)
    arv = cand[modelo.predict(cand[v.ATRIBUTOS].to_numpy()) == 1]
    np.testing.assert_array_equal(arv.groupby("tile").size(), tab.a)
    selecionado = arv[arv.h5.gt(6) & arv.dist_ate3.between(0, 3)].set_index(CHAVE).sort_index()
    publicado = p.set_index(CHAVE).sort_index()
    pd.testing.assert_index_equal(selecionado.index, publicado.index, exact=False)
    np.testing.assert_allclose(publicado[MEDIDAS], selecionado[MEDIDAS], rtol=0, atol=1e-12)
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
    d = v.ler("auditoria_mapas")
    tab = v.ler("recortes").set_index("tile").loc[list(PARES_AUDITORIA)]
    r = v.ler("referencias")
    conferir_csv(d, tab, r)
    corte = v.ler("percentis").loc[lambda x: x.regra.eq(0.015), "corte"].item()
    np.testing.assert_array_equal(v.filtro(r, corte), r.passa)
    treino = r[r.passa & r.uso.eq("T")]
    params = v.ler("parametros").query("k == 'ET' and ndvi == 1").params.item()
    modelo = v.ajustar("ET", params, treino, v.ATRIBUTOS)
    conferir_exemplos(arquivo, modelo, corte, d)
    v.conferir(v.filtro(d, corte).all(), "O filtro espectral rejeitou segmentos auditados")
    v.conferir((modelo.predict(d[v.ATRIBUTOS].to_numpy()) == 1).all(),
               "O Extra Trees classificou segmentos auditados como gramínea")
    if arquivo is not None:
        conferir_parquet(arquivo, d, tab, modelo, corte)
    prioridade = d.classe_mapa.isin([1, 2])
    duvida = d.revisao.ne("sem_alerta")
    resumo = d.assign(arvore=1, duvida=duvida, prioridade=prioridade,
                      prioridade_em_duvida=prioridade & duvida)
    campos = ["arvore", "duvida", "prioridade", "prioridade_em_duvida"]
    tabela = resumo.groupby("tile")[campos].sum()
    tabela.loc["Total"] = tabela.sum()
    print(tabela.to_string())
    print(resumo.groupby("revisao")[["arvore", "prioridade"]].sum().reindex(REVISOES, fill_value=0))
    print("As dúvidas visuais não constituem erros confirmados. Nenhum dos cinco recortes tem referência.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--segmentos", type=Path, help="Parquet privado com os atributos dos segmentos")
    auditar(cli.parse_args().segmentos)
