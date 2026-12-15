"""Transferência em grade fixa de 128 m. Execute após recortar_256.py e medir_256.py."""
import argparse
import importlib.metadata as metadata
import json
from pathlib import Path
import platform
import sys

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio as rio
import shapely
from sklearn.metrics import roc_curve
from threadpoolctl import threadpool_limits

from grade_256 import (AREA, CAMPOS, EPSG, EXTERNAS, Grade, N_CANDIDATOS,
                       NOMES, N_REAMOSTRAGENS, PIXELS, SEMENTE, TREINO,
                       exportar_inventario, salvar_json, validar_grade)
from medir_256 import LATERAL

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from v2_auditoria_regularizacao import RECEITAS, criar_modelo

PRINCIPAL = "Regressão logística"
# A configuração publicada de KNN usa 35 vizinhos. Os demais modelos usam a receita moderada.
RECEITA = {**RECEITAS["moderada"], "KNN": RECEITAS["forte"]["KNN"]}


def grade_validada(pasta):
    inv = gpd.read_file(pasta/"grade.gpkg")
    grade = Grade(*json.loads((pasta/"origens.json").read_text(encoding="utf8"))["origem"])
    z = gpd.read_file(pasta/"zona_treino.gpkg")
    return inv, grade, z.loc[z.tipo=="area_reservada","geometry"].item()


def associar_pontos(dados, pasta, inv, grade):
    info = inv[inv.regiao==TREINO].set_index("id_recorte").motivo.to_dict()
    linhas = []
    for classe, arquivo in [("arvore","Arvores.gpkg"),("graminea","Grama.gpkg")]:
        base = gpd.read_file(dados/"area1"/arquivo).to_crs(EPSG)
        for k, ponto in enumerate(base.geometry):
            chave = grade.chave(*grade.celula(ponto.x,ponto.y))
            motivo = info.get(chave,"fora_da_grade")
            sid = -1
            if motivo=="aceito":
                with rio.open(pasta/"rotulos_qs"/(chave+".tif")) as ds:
                    i,j = ds.index(ponto.x,ponto.y)
                    if not (0<=i<PIXELS and 0<=j<PIXELS):
                        raise ValueError(f"Ponto fora do recorte {chave}")
                    sid = int(ds.read(1)[i,j])
            linhas.append(dict(regiao=TREINO, ponto=f"{arquivo}_{k}", classe=classe, id_recorte=chave,
                               sid=sid, motivo=motivo, x=ponto.x, y=ponto.y))
    return consolidar(pd.DataFrame(linhas))


def consolidar(pontos):
    pontos = pontos.copy()
    grupos = pontos.query("sid >= 0").groupby(["id_recorte","sid"])
    conflitos = grupos.classe.transform("nunique") > 1
    duplicados = grupos.cumcount() > 0
    pontos.loc[duplicados[duplicados].index,"motivo"] = "consolidado"
    pontos.loc[conflitos[conflitos].index,"motivo"] = "conflito"
    return pontos


def candidatos(df, semente, limite=N_CANDIDATOS):
    """Uma passagem por todos os recortes antes da próxima, sem reposição."""
    rng = np.random.default_rng(semente)
    blocos = [(a.id_recorte,rng.permutation(a.segmentos)) for a in df.sort_values("id_recorte").itertuples()]
    alvo = min(int(df.segmentos.sum()),max(limite,len(blocos)))
    ordem = 0
    for k in range(int(df.segmentos.max()) if len(df) else 0):
        for j in rng.permutation(len(blocos)):
            chave, amostra = blocos[j]
            if k < len(amostra):
                ordem += 1
                yield dict(id_recorte=chave, sid=int(amostra[k]), ordem=ordem)
                if ordem==alvo:
                    return


def pseudo(h):
    if not np.isfinite(h) or h < 0:
        return "sem_altura"
    return "graminea" if h==0 else "arvore" if h>=5 else "intermediaria"


def amostrar(pasta, aceitos, pts):
    selecao = pts[pts.motivo=="aceito"][["regiao","id_recorte","sid","classe"]].copy()
    selecao["ordem"] = 0
    partes = [selecao] if not selecao.empty else []
    for k,reg in enumerate(EXTERNAS):
        df = aceitos[aceitos.regiao==reg]
        if not df.empty:
            partes.append(pd.DataFrame(candidatos(df,SEMENTE+k)).assign(regiao=reg))
    if not partes:
        raise ValueError('Nenhum segmento candidato disponível')
    am = pd.concat(partes,ignore_index=True)
    am['sid'] = pd.to_numeric(am.sid, errors='raise').astype('int64')
    saida = []
    for chave, grupo in am.groupby("id_recorte",sort=False):
        idx = grupo.sid.to_numpy(dtype=np.int64)
        with (np.load(pasta/"atributos"/(chave+".npz")) as a,
              np.load(pasta/"medidas"/(chave+".npz")) as m):
            grupo = grupo.copy()
            grupo[CAMPOS] = a["X"][idx]
            grupo["n_pixels"] = a["n"][idx]
            grupo[["x","y"]] = m["xy"][idx]
            grupo["h"] = m["h"][idx]
            if grupo.regiao.iloc[0]!=TREINO:
                grupo["classe"] = grupo.h.map(pseudo)
            saida.append(grupo)
    df = pd.concat(saida).sort_index()
    df["id_segmento"] = df.id_recorte+"_"+df.sid.astype(str)
    df["referencia"] = df.classe.isin(["arvore","graminea"])
    return df


def validar_amostras(df, aceitos):
    if df.id_segmento.duplicated().any() or df.duplicated(["id_recorte","sid"]).any():
        raise ValueError("Segmento repetido")
    real = aceitos.set_index("id_recorte").loc[df.id_recorte]
    ok = ((real.regiao.to_numpy()==df.regiao.to_numpy()) & (df.sid.to_numpy()>=0) &
          (df.sid.to_numpy()<real.segmentos.to_numpy()) &
          shapely.covers(real.geometry.to_numpy(),shapely.points(df.x,df.y)))
    if not ok.all():
        raise ValueError("Erro espacial ou troca de função " + str(
            df.loc[~ok,["id_segmento","regiao","x","y"]].to_dict("records")))


def treinar(treino, campos):
    if set(treino.regiao)!={TREINO} or set(treino.classe)!={"arvore","graminea"}:
        raise ValueError("Ajuste requer exclusivamente as duas classes da Área 1")
    return {n: criar_modelo(n,p).fit(treino[campos].to_numpy(),treino.classe.to_numpy())
            for n,p in RECEITA.items()}


def sorteios(chaves, semente, n=N_REAMOSTRAGENS):
    """Cada coluna corresponde a uma chave real. Os valores são multiplicidades."""
    unicos, grupos = np.unique(np.asarray(chaves),return_inverse=True)
    rng = np.random.default_rng(semente)
    pesos = np.stack([np.bincount(rng.integers(len(unicos),size=len(unicos)),
                                  minlength=len(unicos)) for _ in range(n)])
    return unicos, pesos, pesos[:,grupos.ravel()]


def indicadores(y, pred, score, pesos):
    # AUC de Mann–Whitney ponderada pelas multiplicidades dos recortes.
    # Empates recebem peso 1/2, independentemente da ordem dos exemplos.
    y, pred = np.asarray(y,int),np.asarray(pred,int)
    ordem = np.argsort(score)
    inicio = np.r_[0,1+np.flatnonzero(np.diff(score[ordem]))]
    p = np.add.reduceat((pesos*y)[:,ordem],inicio,axis=1)
    n = np.add.reduceat((pesos*(1-y))[:,ordem],inicio,axis=1)
    tp,fn,tn,fp = (pesos@v for v in (y*pred,y*(1-pred),(1-y)*(1-pred),(1-y)*pred))
    valida = (tp+fn>0)&(tn+fp>0)
    with np.errstate(invalid="ignore",divide="ignore"):
        r = pd.DataFrame(dict(vp=tp,fn=fn,vn=tn,fp=fp,valida=valida,
              f1=tp/(2*tp+fp+fn)+tn/(2*tn+fp+fn),
              auc=((n.cumsum(axis=1)-.5*n)*p).sum(axis=1)/((tp+fn)*(tn+fp)),
              acuracia=(tp+tn)/(tp+tn+fp+fn),sensibilidade=tp/(tp+fn),
              especificidade=tn/(tn+fp),precisao=tp/np.maximum(tp+fp,1)))
    r.loc[~valida,"f1":] = np.nan
    return r


def avaliar(treino, testes, destino):
    resultados, repeticoes, previsoes, curvas = [],[],[],[]
    configs = [(tag,cols,treinar(treino,cols)) for tag,cols in [("com",CAMPOS),("sem",CAMPOS[:2])]]
    for k,reg in enumerate(EXTERNAS):
        t = testes[testes.regiao==reg]
        if t.classe.nunique()!=2:
            print("Sem teste com duas classes",reg,flush=True)
            continue
        chaves, rep, w = sorteios(t.id_recorte,SEMENTE+100+k)
        np.savez_compressed(destino/(reg+"_sorteios.npz"),id_recorte=chaves.astype(str),multiplicidade=rep)
        w = np.vstack([np.ones(len(t),dtype=int),w])
        y = (t.classe=="arvore").to_numpy()
        for tag,campos,modelos in configs:
            x = t[campos].to_numpy()
            for nome,modelo in modelos.items():
                ident = dict(regiao=reg,modelo=nome,ndvi=tag)
                pred = modelo.predict(x)=="arvore"
                pos = list(modelo.classes_).index("arvore")
                if hasattr(modelo,"predict_proba"):
                    score = modelo.predict_proba(x)[:,pos]
                else:
                    score = modelo.decision_function(x)*(1 if pos else -1)
                met = indicadores(y,pred,score,w)
                repeticoes.append(met.assign(**ident,rodada=met.index))
                ref = met.iloc[0]
                am = met.iloc[1:].query("valida")
                linha = dict(**ident,recortes=len(chaves),segmentos=len(t),arvores=int(y.sum()),
                             gramineas=len(t)-int(y.sum()),validas=len(am))
                for c in ["vp","fn","vn","fp"]:
                    linha[c] = int(ref[c])
                for c in met.columns[5:]:
                    linha[c] = am[c].mean()
                    linha[c+"_dp"] = am[c].std(ddof=1)
                    linha[c+"_total"] = ref[c]
                resultados.append(linha)
                fpr,tpr,lim = roc_curve(y,score)
                curvas.append(pd.DataFrame(dict(**ident,fpr=fpr,tpr=tpr,limiar=lim)))
                previsoes.append(pd.DataFrame(dict(**ident,id_segmento=t.id_segmento,
                                                  classe=t.classe,arvore=pred,score=score)))
    for nome,lista in [("rodadas",repeticoes),("previsoes",previsoes),("roc",curvas)]:
        if lista:
            pd.concat(lista).to_csv(destino/(nome+".csv"),index=False)
    r = pd.DataFrame(resultados)
    r.to_csv(destino/"metricas.csv",index=False)
    if len(r):
        print(r[(r.modelo==PRINCIPAL)&(r.ndvi=="com")].to_string(index=False),flush=True)
    return configs[0][2][PRINCIPAL]



def classes_porte(h,arv):
    return np.select([~arv, (h>0)&(h<3), (h>=3)&(h<=6), h>6],[0,1,2,3],default=4).astype("uint8")


def inferir(pasta,aceitos,modelo):
    (pasta/"previsao").mkdir(exist_ok=True)
    saida = []
    for row in aceitos.itertuples():
        nome = row.id_recorte+".npz"
        with np.load(pasta/"atributos"/nome) as a, np.load(pasta/"medidas"/nome) as m:
            arv = modelo.predict(a["X"])=="arvore"
            h,d = m["h"],m["d"]
            porte = classes_porte(h,arv)
            if len(porte)!=row.segmentos or len(d)!=len(porte):
                raise ValueError(f"Quantidade de polígonos incorreta {row.id_recorte}")
            p3 = porte==3
            cruz = p3&(d==0)
            prox = p3&(d>0)&(d<=LATERAL)
            rede = cruz.astype("uint8")+2*prox.astype("uint8")
            np.savez(pasta/"previsao"/nome,porte=porte,rede=rede)
            saida.append(dict(regiao=row.regiao,id_recorte=row.id_recorte,segmentos=len(arv),
                        arvores=int(arv.sum()),gramineas=int((~arv).sum()),sem_porte=int((porte==4).sum()),
                        p1=int((porte==1).sum()),p2=int((porte==2).sum()),p3=int(p3.sum()),
                        intersecao=int(cruz.sum()),lateral=int(prox.sum()),proximos=int((rede>0).sum())))
    detalhe = pd.DataFrame(saida)
    detalhe.to_csv(pasta/"inferencia.csv",index=False)
    r = detalhe.groupby("regiao",sort=False).sum(numeric_only=True)
    r["percentual_p3_proximo"] = 100*r.proximos/r.p3
    r.to_csv(pasta/"porte_rede.csv")
    print(r.to_string())


def inventariar(pasta,inv,am):
    inv = inv.copy()
    ref = am[am.referencia]
    ok = inv.motivo=="aceito"
    for classe in ["arvore","graminea"]:
        contagem = ref.loc[ref.classe==classe,"id_recorte"].value_counts()
        inv["ref_"+classe] = inv.id_recorte.map(contagem).where(ok,0).fillna(0).astype(int)
    inv["referencias"] = inv.ref_arvore+inv.ref_graminea
    inv["funcao"] = np.select([~ok,inv.referencias==0,inv.regiao==TREINO],
                              ["excluido","inferencia","treino"],default="teste")
    exportar_inventario(inv,pasta)
    inv.loc[(inv.regiao==TREINO)&(inv.funcao=="inferencia"),
            ["id_recorte","linha","coluna","x_min","x_max","y_min","y_max"]].to_csv(
                pasta/"sem_anotacao.csv",index=False)
    grupos = inv.groupby("regiao",sort=False)
    r = grupos.size().to_frame("candidatos")
    r = r.join(pd.crosstab(inv.regiao,inv.motivo)).join(pd.crosstab(inv.regiao,inv.funcao))
    for k in ["treino","teste","inferencia","aceito"]:
        if k not in r:
            r[k] = 0
    r["com_referencia"] = r.treino+r.teste
    r["area_ha"] = r.aceito*AREA/10000
    r = r.join(grupos[["ref_arvore","ref_graminea","referencias","segmentos"]].sum())
    r.to_csv(pasta/"cobertura.csv")
    print(r.to_string())


def executar(dados,pasta):
    inv,grade,zona = grade_validada(pasta)
    aceitos = inv[inv.motivo=="aceito"]
    validar_grade(inv,grade,zona)
    pts = associar_pontos(dados,pasta,inv,grade)
    pts.to_csv(pasta/"pontos.csv",index=False)
    pts.groupby(["classe","motivo"]).size().rename("n").to_csv(pasta/"retencao.csv")
    am = amostrar(pasta,aceitos,pts)
    am.to_csv(pasta/"amostras.csv",index=False)
    am.groupby(["regiao","classe"]).size().rename("n").to_csv(pasta/"selecao.csv")
    gpd.GeoDataFrame(am,geometry=gpd.points_from_xy(am.x,am.y),crs=EPSG).to_file(
        pasta/"referencias.gpkg",layer="pontos_internos",index=False)
    validar_amostras(am,aceitos)
    salvar_json(pasta/"conferencia_espacial.json",validar_grade(inv,grade,zona))
    inventariar(pasta,inv,am)
    ref = am[am.referencia]
    with threadpool_limits(limits=1):
        modelo = avaliar(ref[ref.regiao==TREINO],ref[ref.regiao!=TREINO],pasta)
        norm,reg = modelo.steps[0][1],modelo.steps[1][1]
        salvar_json(pasta/"modelo.json",dict(campos=CAMPOS,media=norm.mean_.tolist(),
              escala=norm.scale_.tolist(),coeficientes=reg.coef_.tolist(),intercepto=reg.intercept_.tolist(),
              classes=reg.classes_.tolist(),configuracoes=RECEITA))
        inferir(pasta,aceitos,modelo)
    pacotes = ("scikit-learn","pandas","rasterio","numpy","scipy","scikit-image",
               "geopandas","shapely","pyogrio","pyproj","matplotlib")
    salvar_json(pasta/"ambiente.json",dict(python=platform.python_version(),
        pacotes={n:metadata.version(n) for n in pacotes},gdal=rio.__gdal_version__,
        semente_selecao=SEMENTE,semente_reamostragem=SEMENTE+100,ordem=EXTERNAS,
        reamostragens=N_REAMOSTRAGENS))


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("dados",type=Path)
    cli.add_argument("saida",type=Path)
    args = cli.parse_args()
    executar(args.dados,args.saida)
