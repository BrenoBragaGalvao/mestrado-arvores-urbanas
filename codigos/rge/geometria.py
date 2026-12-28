"""Audita a BDGD, confronta o acervo histórico e refaz os resultados do TGDM."""

from pathlib import Path
import argparse
from collections import Counter
import hashlib
import json
from zipfile import ZipFile
import numpy as np
import pandas as pd
import shapely as sh
import geopandas as gp
from recalcular import medir_todos

AQUI = Path(__file__).resolve().parent
DADOS = AQUI.parents[1] / "dados/rge"
from rede_rge import ler_rge, selecionar, gravar

NOMES = ["Área 1", "Sagrada Família", "Lomba Grande", "Cristo Rei"]


def salvar(t, pasta, nome):
    t.to_csv(
        pasta / (nome + ".csv"),
        index=False,
        encoding="utf-8-sig",
        sep=";",
        decimal=",",
        float_format="%.9f",
        na_rep=">3",
    )


def integridade(entrada):
    for linha in (AQUI / "LOTES.sha256").read_text().splitlines():
        digest, nome = linha.split(maxsplit=1)
        with (entrada / nome).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"Lote divergente: {nome}")


def chaves(t, inverter=False):
    n = t.nivel
    if inverter:
        n = n.map({"BT": "MT", "MT": "BT", "AT": "AT"})
    return Counter(zip(t.TIP_INST, n, sh.to_wkb(sh.normalize(t.geometry.values))))


def contagens(t, nome):
    return {f"{n}_{nome}": int((t.nivel == n).sum()) for n in ("BT", "MT", "AT")}


def conferir_rede(entrada, fonte, saida, originais):
    with ZipFile(entrada / "Dados_espaciais_R256.zip") as z:
        ficha = json.loads(z.read("out/recorte/origens.json"))
        grade = pd.read_csv(z.open("out/mapa.csv"))
    redes = saida / "redes"
    telas, inventario, rel_postes, tipos = [], [], [], []
    for i, nome in enumerate(ficha["ordem"]):
        antigo = originais / (nome + ".gpkg")
        a = gp.read_file(antigo, layer="linhas")
        p = gp.read_file(antigo, layer="postes")
        bruto, q = ler_rge(fonte, ficha["imagens"][nome]["rgb"]["limites"])
        b, c = selecionar(bruto, False), selecionar(bruto)
        assert chaves(a, True) == chaves(b)
        gravar(redes / (nome + ".gpkg"), c, q)
        area = grade.loc[grade.regiao == nome].reset_index(drop=True)
        box = sh.box(area.x_min, area.y_min, area.x_max, area.y_max)
        mascara = sh.union_all(box)
        idx = sh.STRtree(box)
        janela = dict(regiao=NOMES[i], recortes=len(area))
        por_tile = area[["tile", "regiao"]].copy()
        for k, v in [("antes", a), ("rotulos", b), ("aerea", c)]:
            janela.update(contagens(v, k))
            linhas, tiles = idx.query(v.geometry, predicate="dwithin", distance=3.0)
            janela.update(contagens(v.iloc[np.unique(linhas)], k + "_ate3m"))
            for nivel in ("BT", "MT", "AT"):
                pares = idx.query(v.loc[v.nivel == nivel].geometry, predicate="intersects")
                por_tile[nivel + "_" + k] = np.bincount(pares[1], minlength=len(box))
        for k, v in [("antes", p), ("rge", q)]:
            postes, tiles = idx.query(v.geometry, predicate="intersects")
            por_tile["postes_" + k] = np.bincount(tiles, minlength=len(box))
            janela["postes_" + k] = len(v)
            janela["postes_" + k + "_recortes"] = len(np.unique(postes))
        for origem, base, outro in [("Só no anterior", p, q), ("Só na RGE", q, p)]:
            sem = base.loc[~base.geometry.isin(outro.geometry)]
            for g in sem.geometry:
                rel_postes.append(
                    dict(
                        regiao=NOMES[i],
                        grupo=origem,
                        x_utm=g.x,
                        y_utm=g.y,
                        recorte=",".join(
                            str(area.tile.iloc[j]) for j in idx.query(g, predicate="intersects")
                        ),
                    )
                )
        for (tipo, nivel), tmp in bruto.groupby(["TIP_INST", "nivel"]):
            ids, j = idx.query(tmp.geometry, predicate="dwithin", distance=3.0)
            tipos.append(
                dict(
                    regiao=NOMES[i],
                    tipo=tipo,
                    nivel=nivel,
                    janela=len(tmp),
                    trechos_ate3m=len(np.unique(ids)),
                    recortes_ate3m=len(np.unique(j)),
                    extensao_interna_m=sh.length(sh.intersection(tmp.geometry.values, mascara)).sum(),
                )
            )
        telas.append(por_tile)
        inventario.append(janela)
    salvar(pd.DataFrame(inventario), saida, "rede_regional")
    salvar(pd.DataFrame(tipos), saida, "tipos_de_instalacao")
    salvar(pd.DataFrame(rel_postes), saida, "postes_posicoes_divergentes")
    salvar(pd.concat(telas, ignore_index=True), saida, "rede_por_recorte")
    return redes


def resultados(saida):
    d = pd.read_parquet(saida / "medicoes.parquet")
    np.testing.assert_array_equal(d.d_antes.astype("float32"), d.dist_ate3)
    np.testing.assert_array_equal(d.p_antes, d.p_rotulos)
    cols = ["tile", "sid", "cl", "h5", "d_antes", "d_aerea"]
    novos = d.loc[d.d_antes != d.d_aerea, cols].reset_index(drop=True)
    pub = pd.read_csv(DADOS / "distancias.csv", float_precision="round_trip")
    pd.testing.assert_frame_equal(novos, pub, check_dtype=False, check_exact=True)
    antes = d.assign(inter=d.p_antes == 1, lat=d.p_antes == 2).groupby("tile")[["inter", "lat"]].sum()
    pub = pd.read_csv(DADOS / "anterior.csv").set_index("tile")
    antes.index = antes.index.astype("int64")
    pd.testing.assert_frame_equal(antes, pub, check_dtype=False)
    for nome in ("rede_regional.csv", "tipos_de_instalacao.csv"):
        tabela = pd.read_csv(saida / nome, sep=";", decimal=",")
        publicado = pd.read_csv(DADOS / nome)
        pd.testing.assert_frame_equal(tabela, publicado, check_dtype=False, atol=1e-5, rtol=0)
    print("As medições reproduzem as tabelas públicas de rede e triagem.")


def main():
    ag = argparse.ArgumentParser(description=__doc__)
    ag.add_argument("lotes", type=Path, help="Diretório com os oito ZIPs listados em LOTES.sha256")
    ag.add_argument("gdb", type=Path, help="Geodatabase da RGE de 31/12/2025")
    ag.add_argument("originais", type=Path, help="Pasta histórica prev/out/rede do acervo")
    ag.add_argument("saida", type=Path, help="Nova pasta para a auditoria")
    ag.add_argument("--processos", type=int, default=4)
    args = ag.parse_args()
    if not __debug__:
        raise RuntimeError("Não use a opção -O")
    integridade(args.lotes)
    args.saida.mkdir(parents=True, exist_ok=False)
    redes = conferir_rede(args.lotes, args.gdb, args.saida, args.originais)
    medir_todos(args.lotes, args.originais, redes, args.saida, args.processos)
    resultados(args.saida)


if __name__ == "__main__":
    main()
