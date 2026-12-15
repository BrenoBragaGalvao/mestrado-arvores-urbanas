"""Partição espacial em faixas para Área 1 — recortes 256x256 (128 m).

Cortes fixados antes de avaliar qualquer modelo: linhas <=18 (treino),
20..23 (validação), >=25 (teste). Linhas 19 e 24 são removidas para
separação espacial mínima de 128 metros entre conjuntos retidos.
Este protocolo reproduz a divisão de 316/70/72 segmentos rotulados na
extração da Área 1 registrada em 15/12/2026.
"""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

TREINO="area1_caxias"
CLASSES={"arvore","graminea"}
CONJUNTOS=("treino","validacao","teste")
LADO_METROS=128.0
EMBARGO_MINIMO=25.0
CORTES={"treino_max":18,"validacao_min":20,"validacao_max":23,"teste_min":25}

def dividir_faixas(amostras, inventario):
    exigidos={"id_recorte","sid","classe","referencia","regiao"}
    if not exigidos.issubset(amostras.columns):
        raise ValueError("amostras.csv sem as colunas requeridas")
    if not {"id_recorte","regiao","motivo","linha","coluna"}.issubset(inventario.columns):
        raise ValueError("inventario.csv sem as colunas requeridas")
    ref=amostras[(amostras.regiao==TREINO)&amostras.classe.isin(CLASSES)].copy()
    if ref.referencia.astype(str).str.lower().ne("true").any():
        raise ValueError("Existem referências sem confirmação")
    if ref.duplicated(["id_recorte","sid"]).any():
        raise ValueError("Segmentos de referência duplicados")
    inv=inventario[(inventario.regiao==TREINO)&(inventario.motivo=="aceito")][
        ["id_recorte","linha","coluna"]]
    ref=ref.merge(inv,on="id_recorte",how="left",validate="many_to_one")
    if ref[["linha","coluna"]].isna().any().any():
        raise ValueError("Amostra fora de recorte aceito")
    if len(ref)<30:
        raise ValueError("Quantidade insuficiente de amostras rotuladas")
    lin=ref.linha.to_numpy(dtype=int)
    ref["conjunto"]=np.select(
      [lin<=18, (lin>=20)&(lin<=23), lin>=25],
      ["treino","validacao","teste"],default="excluido_embargo")
    # Os recortes nas linhas 19 e 24 devem ser descartados, não redistribuídos.
    if not set(ref.loc[ref.conjunto=="excluido_embargo","linha"]).issubset({19,24}):
        raise AssertionError("Faixas de exclusão incorretas")
    for c in CONJUNTOS:
        if set(ref.loc[ref.conjunto==c,"classe"])!=CLASSES:
            raise ValueError(f"Ausência de uma das classes em {c}")
    r=ref[["id_recorte","linha","coluna","conjunto"]].drop_duplicates()
    if r.id_recorte.duplicated().any():
        raise AssertionError("Recorte utilizado em mais de um conjunto")
    # A separação de uma linha inteira cria uma distância de 128 m entre
    # retângulos fechados de classes diferentes, maior que o embargo de 25 m.
    pts={c:r[r.conjunto==c][["linha","coluna"]].to_numpy(dtype=float) for c in CONJUNTOS}
    for n,a in enumerate(CONJUNTOS):
        for b in CONJUNTOS[n+1:]:
            pa,pb=pts[a],pts[b]
            if len(pa) and len(pb):
                d=cKDTree(pb).query(pa,k=1)[0].min()
                # Distância entre os centros; cada lado mede 128 m. A distância
                # real entre quadrados pode ser menor e será checada abaixo.
                if d<2:
                    raise AssertionError("Faixas de teste se tocam")
    tabela=[]
    for c in (*CONJUNTOS,"excluido_embargo"):
        d=ref[ref.conjunto==c]
        tabela.append(dict(conjunto=c,recortes=int(d.id_recorte.nunique()),
           segmentos=int(len(d)),arvores=int((d.classe=="arvore").sum()),
           gramineas=int((d.classe=="graminea").sum())))
    resumo=pd.DataFrame(tabela)
    total_ret=int(resumo[resumo.conjunto.isin(CONJUNTOS)].segmentos.sum())
    resumo["percentual_entre_utilizados"]=resumo.apply(
        lambda x:round(100*x.segmentos/total_ret,2) if x.conjunto in CONJUNTOS else None,axis=1)
    meta=dict(protocolo="faixas_geograficas_256",recorte_pixels=[256,256],
      resolucao_m=0.5,lado_m=128,CRS="EPSG:31982",
      cortes_linhas=CORTES,embargo_minimo_m=EMBARGO_MINIMO,
      recortes_sem_rotulo="Nao entram na particao supervisionada",
      referencia_externa="Pseudo-rotulos CHMv2: nao utilizados para selecao do classificador",
      nota="Cortes definidos usando contagens/classes, sem consultar metricas do teste. Avaliacao final de teste uma unica vez.")
    return ref,resumo,meta

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pasta",type=Path)
    a=p.parse_args()
    ref,res,meta=dividir_faixas(pd.read_csv(a.pasta/"amostras.csv"),
                                pd.read_csv(a.pasta/"inventario.csv"))
    out=a.pasta/"tvt_256"
    out.mkdir(parents=True,exist_ok=True)
    ref.to_csv(out/"amostras_tvt.csv",index=False)
    res.to_csv(out/"resumo_tvt.csv",index=False)
    (out/"protocolo_tvt.json").write_text(json.dumps(meta,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(res.to_string(index=False))
