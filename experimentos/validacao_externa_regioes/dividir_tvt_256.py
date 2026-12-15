"""Divisão espacial dos recortes rotulados da Área 1: treino/validação/teste.

Execute após calcular_transferencia.py:
  python experimentos/validacao_externa_regioes/dividir_tvt_256.py resultados

Este módulo NÃO converte recortes sem rótulos em conjuntos supervisionados.
"""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from shapely.geometry import box
from shapely.strtree import STRtree

SEED = 20261215
AREA1 = "area1_caxias"
CONJUNTOS = ("treino", "validacao", "teste")
PROPORCOES = (0.70, 0.15, 0.15)
CLASSES = {"arvore", "graminea"}


def dividir(amostras, inventario, seed=SEED, bloco=4, embargo=25.0):
    if bloco < 2 or not (0 <= embargo < 128):
        raise ValueError("Bloco ou embargo inválido")
    obrigatorias = {"regiao", "id_recorte", "sid", "classe", "referencia"}
    if not obrigatorias.issubset(amostras.columns):
        raise ValueError("Colunas de amostras incompletas")
    if not {"regiao", "motivo", "id_recorte", "linha", "coluna"}.issubset(inventario.columns):
        raise ValueError("Inventário incompleto")
    inv = inventario[(inventario.regiao == AREA1) & (inventario.motivo == "aceito")]
    am = amostras[(amostras.regiao == AREA1) & amostras.classe.isin(CLASSES)].copy()
    if am.referencia.astype(str).str.lower().ne("true").any():
        raise ValueError("Amostras sem referência")
    if am.duplicated(["id_recorte", "sid"]).any():
        raise ValueError("Segmentos duplicados")
    am = am.merge(inv[["id_recorte", "linha", "coluna"]], on="id_recorte",
                  how="left", validate="many_to_one")
    if am[["linha", "coluna"]].isna().any().any():
        raise ValueError("Amostra fora dos recortes aceitos")
    am["grupo"] = (am.linha.astype(int) // bloco).astype(str) + ":" + (am.coluna.astype(int) // bloco).astype(str)
    counts = am.groupby("grupo").size().sort_index()
    if len(counts) < 3:
        raise ValueError("Grupos espaciais insuficientes")
    grupos = counts.index.to_numpy().copy()
    np.random.default_rng(seed).shuffle(grupos)
    metas = dict(zip(CONJUNTOS, [p * len(am) for p in PROPORCOES]))
    totais = dict.fromkeys(CONJUNTOS, 0)
    alocacao = {}
    for grupo in grupos:
        conjunto = min(CONJUNTOS, key=lambda c: ((totais[c] + counts[grupo]) / max(metas[c], 1), -metas[c]))
        alocacao[grupo] = conjunto
        totais[conjunto] += int(counts[grupo])
    am["conjunto_inicial"] = am.grupo.map(alocacao)
    recortes = am[["id_recorte", "linha", "coluna", "conjunto_inicial"]].drop_duplicates().reset_index(drop=True)
    geometrias = [box(float(t.coluna)*128, float(t.linha)*128,
                      (float(t.coluna)+1)*128, (float(t.linha)+1)*128)
                  for t in recortes.itertuples()]
    pares = STRtree(geometrias).query([g.buffer(embargo) for g in geometrias], predicate="intersects")
    prioridade = {"treino": 0, "validacao": 1, "teste": 2}
    excluir = set()
    for i, j in zip(*pares):
        if i == j:
            continue
        ci, cj = recortes.conjunto_inicial.iat[i], recortes.conjunto_inicial.iat[j]
        if ci != cj and geometrias[i].distance(geometrias[j]) <= embargo + 1e-8:
            excluir.add(int(i if prioridade[ci] < prioridade[cj] else j))
    recortes["conjunto"] = recortes.conjunto_inicial
    if excluir:
        recortes.loc[list(excluir), "conjunto"] = "excluido_embargo"
    am = am.merge(recortes[["id_recorte", "conjunto"]], on="id_recorte", validate="many_to_one")
    for conjunto in CONJUNTOS:
        if set(am.loc[am.conjunto == conjunto, "classe"]) != CLASSES:
            raise ValueError(f"Conjunto sem as duas classes: {conjunto}")
    # Assegura de modo independente que não sobraram tiles vizinhos entre conjuntos.
    ativos = recortes[recortes.conjunto.isin(CONJUNTOS)].reset_index(drop=True)
    for i, x in ativos.iterrows():
        proximos = ativos[(abs(ativos.linha-x.linha) <= 1) &
                          (abs(ativos.coluna-x.coluna) <= 1) &
                          (ativos.conjunto != x.conjunto)]
        for _, y in proximos.iterrows():
            a = box(x.coluna*128, x.linha*128, (x.coluna+1)*128, (x.linha+1)*128)
            b = box(y.coluna*128, y.linha*128, (y.coluna+1)*128, (y.linha+1)*128)
            if a.distance(b) <= embargo:
                raise AssertionError("Vazamento espacial entre os conjuntos")
    resumo = []
    for conjunto in (*CONJUNTOS, "excluido_embargo"):
        d = am[am.conjunto == conjunto]
        resumo.append(dict(conjunto=conjunto, recortes=int(d.id_recorte.nunique()),
                           segmentos=len(d), arvores=int((d.classe == "arvore").sum()),
                           gramineas=int((d.classe == "graminea").sum()),
                           percentual_original=round(100*len(d)/len(am), 2)))
    meta = dict(semente=seed, bloco_recortes=bloco, embargo_m=embargo,
                pixels=[256,256], resolucao_m=0.5, proporcoes_alvo=list(PROPORCOES),
                observacao="Apenas recortes aceitos e rotulados. Proporções reais variam após embargo.",
                avaliacao_externa="Separada: referências externas são pseudo-rótulos CHMv2")
    return am, pd.DataFrame(resumo), meta


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("resultados", type=Path)
    p.add_argument("--semente", type=int, default=SEED)
    p.add_argument("--bloco", type=int, default=4)
    p.add_argument("--embargo", type=float, default=25)
    args = p.parse_args()
    a, resumo, meta = dividir(pd.read_csv(args.resultados/"amostras.csv"),
                             pd.read_csv(args.resultados/"inventario.csv"),
                             args.semente, args.bloco, args.embargo)
    destino = args.resultados/"tvt_256"
    destino.mkdir(parents=True, exist_ok=True)
    a.to_csv(destino/"amostras_tvt.csv", index=False)
    resumo.to_csv(destino/"resumo_tvt.csv", index=False)
    (destino/"protocolo_tvt.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    print(resumo.to_string(index=False))
