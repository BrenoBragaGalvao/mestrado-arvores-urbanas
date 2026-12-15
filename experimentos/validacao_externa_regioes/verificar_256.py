"""Validação independente dos produtos no disco e das métricas do teste externo."""
from pathlib import Path
import argparse
import hashlib

import numpy as np
import pandas as pd
import rasterio as rio
from sklearn.metrics import f1_score, roc_auc_score

from calcular_transferencia import grade_validada, validar_amostras, PRINCIPAL
from grade_256 import (EPSG, EXTERNAS, N_REAMOSTRAGENS, PIXELS, RES, TREINO,
                       salvar_json, validar_grade)


def exigir(cond, item):
    if not cond:
        raise ValueError(f"Falha de conferência em {item}")


def conferir(pasta):
    inv, grade, zona = grade_validada(pasta)
    rel = validar_grade(inv,grade,zona)
    ac = inv[inv.motivo=="aceito"]
    am = pd.read_csv(pasta/"amostras.csv")
    validar_amostras(am, ac)
    refs = am[am.referencia]
    exigir(set(refs[refs.regiao==TREINO].id_recorte).isdisjoint(
            refs[refs.regiao!=TREINO].id_recorte),"vazamento")
    ids = set(ac.id_recorte)
    for sub in ["rgb","imagens","rotulos_qs","atributos","medidas","previsao"]:
        exigir({p.stem for p in (pasta/sub).iterdir()}==ids,sub)
    print("Conferindo arquivos",flush=True)
    for j,a in enumerate(ac.itertuples()):
        nome = a.id_recorte
        h = hashlib.sha256()
        for sub,n in [("rgb",3),("imagens",4),("rotulos_qs",1)]:
            with rio.open(pasta/sub/(nome+".tif")) as ds:
                exigir(ds.shape==(PIXELS,PIXELS) and ds.count==n and ds.crs.to_epsg()==EPSG and
                       ds.res==(RES,RES) and ds.transform==grade.transform(a.linha,a.coluna)
                       and ds.tags()["id_recorte"]==nome and ds.tags()["regiao"]==a.regiao,
                       (nome,sub,a.geometry.bounds))
                dados = ds.read()
                if n==1:
                    with np.load(pasta/"atributos"/(nome+".npz")) as atr:
                        exigir(np.array_equal(np.bincount(dados.ravel()),atr["n"]) and
                               len(atr["n"])==a.segmentos, nome)
                else:
                    h.update(dados.tobytes())
        exigir(h.hexdigest()==a.hash_pixels,nome)
        if j%1000==0:
            print(j,flush=True)
    scores = pd.read_csv(pasta/"previsoes.csv",float_precision="round_trip")
    met = pd.read_csv(pasta/"rodadas.csv")
    validas = {}
    for reg in EXTERNAS:
        df = refs[refs.regiao==reg]
        if df.classe.nunique()<2:
            continue
        r = met[(met.regiao==reg)&(met.ndvi=="com")&(met.modelo==PRINCIPAL)].set_index("rodada")
        pr = scores[(scores.regiao==reg)&(scores.ndvi=="com")&(scores.modelo==PRINCIPAL)]
        pr = pr.set_index("id_segmento").loc[df.id_segmento]
        y = (df.classe=="arvore").to_numpy()
        with np.load(pasta/(reg+"_sorteios.npz")) as s:
            grupos = pd.Index(s["id_recorte"])
            w = s["multiplicidade"]
        exigir(set(grupos)==set(df.id_recorte) and len(w)==N_REAMOSTRAGENS and
               np.all(w.sum(axis=1)==len(grupos)),reg)
        for k in range(len(w)+1):
            pesos = w[k-1][grupos.get_indexer(df.id_recorte)] if k else np.ones(len(y))
            if np.unique(y[pesos>0]).size<2:
                exigir(not r.loc[k,"valida"],(reg,k))
                continue
            f = f1_score(y,pr.arvore,average="macro",sample_weight=pesos)
            a = roc_auc_score(y,pr.score,sample_weight=pesos)
            exigir(abs(f-r.loc[k,"f1"])<1e-10 and abs(a-r.loc[k,"auc"])<1e-10,(reg,k))
        validas[reg] = int(r.loc[1:,"valida"].sum())
    rel.update(geotiffs_verificados=3*len(ac),referencias=len(refs),rodadas_conferidas=validas)
    salvar_json(pasta/"verificacao.json",rel)
    print(rel)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("saida",type=Path)
    conferir(parser.parse_args().saida)
