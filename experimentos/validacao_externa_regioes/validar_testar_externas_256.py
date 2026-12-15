"""Protocolo definitivo: Área 1 exclusivamente treino, demais regiões validação/teste.

Reutiliza recortes, atributos e medidas da grade 256 auditada, sem usar
os escores históricos. Requer os produtos de recortar_256.py e medir_256.py.
Não executar calcular_transferencia.py antes desta avaliação.
"""
import argparse
from pathlib import Path
import json
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
import joblib
from sklearn.metrics import roc_curve
from threadpoolctl import threadpool_limits
from grade_256 import TREINO, EXTERNAS, NOMES, CAMPOS, EPSG, EMBARGO, SEMENTE, salvar_json, validar_grade
from calcular_transferencia import (grade_validada, associar_pontos, amostrar,
    validar_amostras, treinar, sorteios, indicadores, inferir, RECEITA)

CONJUNTOS = ("validacao", "teste")

def particionar(aceitos, amostras):
    """Fixa faixas antes de treinar ou medir modelos; não consulta classes/escores."""
    refs = amostras.loc[amostras.referencia, ["regiao", "id_recorte"]].drop_duplicates()
    a = aceitos.copy()
    a["com_referencia"] = a.id_recorte.isin(refs.id_recorte)
    a["conjunto"] = np.where((a.regiao == TREINO) & a.com_referencia, "treino", "fora_avaliacao")
    escolhas = {}
    for reg in EXTERNAS:
        t = a[(a.regiao == reg) & a.com_referencia]
        if len(t) < 4:
            raise ValueError(f"Referências externas insuficientes em {reg}")
        opcoes = []
        for eixo in ("linha", "coluna"):
            valores = t[eixo].astype(int).to_numpy()
            for corte in range(valores.min()+1, valores.max()):
                nv = int((valores < corte).sum())
                nt = int((valores > corte).sum())
                ne = len(t) - nv - nt
                if min(nv,nt) < 2:
                    continue
                # Maximiza equilíbrio próximo de 50/50 e reduz perda espacial.
                custo = (abs(nv-nt) + 2*ne) / len(t)
                opcoes.append((custo, ne, abs(nv-nt), eixo, corte))
        if not opcoes:
            raise ValueError(f"Sem faixas independentes em {reg}")
        _, _, _, eixo, corte = min(opcoes)
        mask = (a.regiao == reg) & a.com_referencia
        a.loc[mask & (a[eixo] < corte), "conjunto"] = "validacao"
        a.loc[mask & (a[eixo] > corte), "conjunto"] = "teste"
        a.loc[mask & (a[eixo] == corte), "conjunto"] = "fora_avaliacao"
        escolhas[reg] = {"eixo":eixo, "faixa_excluida":int(corte)}
    # Defesa adicional se origens externas distintas estiverem lado a lado.
    v = a[a.conjunto=="validacao"]
    t = a[a.conjunto=="teste"]
    vg,tg=v.geometry.to_numpy(),t.geometry.to_numpy()
    pares = shapely.STRtree(vg).query(tg,predicate="dwithin",distance=EMBARGO)
    if pares.size:
        a.loc[t.index[np.unique(pares[0])],"conjunto"]="fora_avaliacao"
    v=a[a.conjunto=="validacao"];t=a[a.conjunto=="teste"]
    dist=shapely.STRtree(v.geometry.to_numpy()).query_nearest(
        t.geometry.to_numpy(),return_distance=True,all_matches=False)[1]
    if not len(dist) or float(dist.min()) <= EMBARGO:
        raise ValueError("Separação espacial insuficiente")
    # Somente referências participam das avaliações; a cobertura física é distinta.
    am=amostras.merge(a[["id_recorte","conjunto"]],on="id_recorte",validate="many_to_one")
    for reg in EXTERNAS:
        for c in CONJUNTOS:
            d=am[(am.regiao==reg)&(am.conjunto==c)&am.referencia]
            if set(d.classe)!={"arvore","graminea"}:
                raise ValueError(f"Conjunto sem duas classes: {reg}/{c}")
    return a, am, dict(cortes=escolhas, distancia_minima_validacao_teste_m=float(dist.min()),
                        embargo_m=EMBARGO, estrategia="faixas fixadas por contagens de recortes, sem métricas")

def avaliar_conjunto(modelos, am, conjunto, destino, nomes=None):
    """Cada conjunto tem sua própria reamostragem por recorte, sem retreinamento."""
    tab,rodadas,curvas,previsoes=[],[],[],[]
    for k,reg in enumerate(EXTERNAS):
        d=am[(am.regiao==reg)&(am.conjunto==conjunto)&am.referencia].copy()
        y=(d.classe=="arvore").to_numpy()
        chaves, multiplicidades,w=sorteios(d.id_recorte,SEMENTE+100+k+(1000 if conjunto=="teste" else 0))
        w=np.vstack([np.ones(len(d),dtype=int),w])
        np.savez_compressed(destino/f"{conjunto}_{reg}_sorteios.npz",id_recorte=chaves.astype(str),multiplicidade=multiplicidades)
        for tag,cols,mods in modelos:
            for nome,mod in mods.items():
                if nomes is not None and nome not in nomes:
                    continue
                x=d[cols].to_numpy()
                pred=mod.predict(x)=="arvore"
                pos=list(mod.classes_).index("arvore")
                score=mod.predict_proba(x)[:,pos] if hasattr(mod,"predict_proba") else mod.decision_function(x)*(1 if pos else -1)
                met=indicadores(y,pred,score,w)
                ident=dict(regiao=reg,conjunto=conjunto,modelo=nome,ndvi=tag)
                ref=met.iloc[0];boot=met.iloc[1:].query("valida")
                row=dict(**ident,recortes=len(chaves),segmentos=len(d),arvores=int(y.sum()),gramineas=int((~y).sum()),validas=len(boot))
                for c in ("vp","fn","vn","fp"):
                    row[c]=int(ref[c])
                for c in ("f1","auc","acuracia","sensibilidade","especificidade","precisao"):
                    row[c+"_total"]=float(ref[c])
                    row[c]=float(boot[c].mean())
                    row[c+"_dp"]=float(boot[c].std(ddof=1))
                    row[c+"_ic_inf"]=float(boot[c].quantile(.025))
                    row[c+"_ic_sup"]=float(boot[c].quantile(.975))
                tab.append(row)
                rodadas.append(met.assign(**ident,rodada=met.index))
                fpr,tpr,lim=roc_curve(y,score)
                curvas.append(pd.DataFrame(dict(**ident,fpr=fpr,tpr=tpr,limiar=lim)))
                previsoes.append(pd.DataFrame(dict(**ident,id_segmento=d.id_segmento,classe=d.classe,arvore=pred,score=score)))
    for arq,lista in [("rodadas",rodadas),("roc",curvas),("previsoes",previsoes)]:
        pd.concat(lista,ignore_index=True).to_csv(destino/f"{conjunto}_{arq}.csv",index=False)
    r=pd.DataFrame(tab)
    r.to_csv(destino/f"{conjunto}_metricas.csv",index=False)
    return r

def selecionar(val):
    # A seleção usa as três regiões com pesos iguais e os valores do conjunto completo.
    v=val[val.ndvi=="com"]
    if not (v.groupby("modelo").regiao.nunique()==len(EXTERNAS)).all():
        raise ValueError("Comparação incompleta")
    ranking=(v.groupby("modelo").agg(f1=("f1_total","mean"),auc=("auc_total","mean"),
              dp_regional=("f1_total","std")).reset_index()
              .sort_values(["f1","auc","dp_regional","modelo"],ascending=[False,False,True,True]))
    return ranking.modelo.iloc[0],ranking

def executar(dados,pasta,destino):
    pasta,destino=Path(pasta),Path(destino)
    if destino.exists() and any(destino.iterdir()):
        raise FileExistsError("Use uma pasta de saída vazia")
    destino.mkdir(parents=True,exist_ok=True)
    inv,grade,zona=grade_validada(pasta)
    audit=validar_grade(inv,grade,zona)
    aceitos=inv[inv.motivo=="aceito"].copy()
    pts=associar_pontos(Path(dados),pasta,inv,grade)
    am=amostrar(pasta,aceitos,pts)
    validar_amostras(am,aceitos)
    a,am,meta=particionar(aceitos,am)
    a.to_file(destino/"recortes_aceitos.gpkg",index=False)
    am.to_csv(destino/"amostras.csv",index=False)
    ref=am[am.referencia].copy()
    for c in ("treino",*CONJUNTOS):
        ref[ref.conjunto==c].to_csv(destino/f"referencias_{c}.csv",index=False)
    treino=ref[ref.regiao==TREINO]
    if set(treino.conjunto)!={"treino"}:
        raise ValueError("Área 1 não está exclusivamente no treino")
    resumo=(ref[ref.conjunto.isin(("treino",*CONJUNTOS))].groupby(["regiao","conjunto"])
        .agg(recortes=("id_recorte","nunique"),segmentos=("id_segmento","size"),
             arvores=("classe",lambda x:int((x=="arvore").sum())),
             gramineas=("classe",lambda x:int((x=="graminea").sum()))).reset_index())
    resumo.to_csv(destino/"distribuicao_experimental.csv",index=False)
    a.groupby("regiao").size().rename("aceitos").to_csv(destino/"recortes_aceitos.csv")
    salvar_json(destino/"particao.json",dict(**meta,**audit,
        rotulos_externos="Pseudo-rótulos CHMv2; concordância, não verdade-terreno humana.",
        criterio="Maior média não ponderada do F1-macro completo de validação; desempates AUC, DP regional, nome."))
    with threadpool_limits(limits=1):
        modelos=[(tag,cols,treinar(treino,cols)) for tag,cols in [("com",CAMPOS),("sem",CAMPOS[:2])]]
        val=avaliar_conjunto(modelos,ref,"validacao",destino)
        nome,rank=selecionar(val)
        rank.to_csv(destino/"ranking_validacao.csv",index=False)
        fixo=modelos[0][2][nome]
        joblib.dump(fixo,destino/"modelo_selecionado.joblib")
        salvar_json(destino/"selecao.json",dict(modelo=nome,parametros=RECEITA[nome],treino=len(treino),
            criterio="validação externa, média igual por região",teste_consultado_na_selecao=False))
        teste=avaliar_conjunto(modelos,ref,"teste",destino,nomes={nome})
        # O mesmo classificador sem NDVI é um braço de ablação predefinido.
        comparacao=teste.pivot(index="regiao",columns="ndvi",values="f1_total").reset_index()
        comparacao["variacao_pp"]=100*(comparacao["com"]-comparacao["sem"])
        comparacao.to_csv(destino/"impacto_ndvi_teste.csv",index=False)
        # Usa somente o modelo fixo; escreve as previsões em pasta própria de
        # modo a não sobrescrever os mapas e resultados históricos.
        for sub in ("atributos","medidas"):
            (destino/sub).symlink_to((pasta/sub).resolve(),target_is_directory=True)
        inferir(destino,a,fixo)
        # Infraestrutura contabilizada somente no território efetivamente aceito.
        rede_rows=[]
        for reg in NOMES:
            cobertura=shapely.union_all(a.loc[a.regiao==reg,"geometry"].to_numpy())
            p=gpd.read_file(pasta/"rede"/(reg+".gpkg"),layer="postes").to_crs(EPSG)
            l=gpd.read_file(pasta/"rede"/(reg+".gpkg"),layer="linhas").to_crs(EPSG)
            pts=p.geometry.to_numpy()
            lin=l.geometry.to_numpy()
            pts=pts[shapely.covers(cobertura,pts)]
            # Geometria única de ponto, sem contagem duplicada de coordenadas.
            n_postes=len(set(shapely.to_wkb(pts)))
            trechos=shapely.intersection(lin[shapely.intersects(cobertura,lin)],cobertura)
            ext=float(shapely.length(trechos).sum()/1000)
            rede_rows.append(dict(regiao=reg,postes_distintos_coordenadas=n_postes,
                                  extensao_cadastral_km=ext,
                                  extensao_geometrica_unica_km=float(shapely.length(shapely.union_all(trechos))/1000)))
        rede=pd.DataFrame(rede_rows)
        porte=pd.read_csv(destino/"porte_rede.csv").merge(rede,on="regiao",validate="one_to_one")
        porte.to_csv(destino/"porte_rede.csv",index=False)
        teste[teste.ndvi=="com"][["regiao","modelo","vp","fn","fp","vn"]].to_csv(destino/"matrizes_confusao.csv",index=False)
        consolidado={"modelo":nome,"recortes":a.groupby("regiao").size().to_dict(),
                     "distribuicao":resumo.to_dict("records"),"ranking":rank.to_dict("records"),
                     "teste_com_ndvi":teste[teste.ndvi=="com"].to_dict("records"),
                     "media_regional_teste":teste[teste.ndvi=="com"][["f1_total","auc_total","acuracia_total"]].mean().to_dict(),
                     "impacto_ndvi":comparacao.to_dict("records"),"porte_rede":porte.to_dict("records"),
                     "limitacoes":"Referências externas CHMv2, não verdade-terreno humana. Comprimento cadastral soma trechos por circuito; comprimento geométrico único dissolve coincidências."}
        (destino/"resultados_consolidados.json").write_text(pd.Series(consolidado).to_json(force_ascii=False,indent=2),encoding="utf-8")
    print(resumo.to_string(index=False))
    print(rank.to_string(index=False))
    print(teste[teste.ndvi=="com"][["regiao","f1_total","auc_total","acuracia_total"]].to_string(index=False))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("dados",type=Path)
    p.add_argument("recortes_processados",type=Path)
    p.add_argument("saida",type=Path)
    args=p.parse_args()
    executar(args.dados,args.recortes_processados,args.saida)
