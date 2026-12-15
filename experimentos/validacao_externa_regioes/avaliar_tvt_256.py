"""Treina na Área 1, escolhe por validação e mede o teste interno (recortes 256).

Usar somente depois de gerar dados reais e rodar dividir_tvt_256.py.
Os testes externos com pseudo-rótulos CHMv2 são reportados à parte.
"""
import argparse
import json
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import joblib
from sklearn.metrics import f1_score, accuracy_score, roc_auc_score, confusion_matrix
from threadpoolctl import threadpool_limits
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from v2_auditoria_regularizacao import RECEITAS, criar_modelo
from grade_256 import CAMPOS, TREINO, EXTERNAS

RECEITA = {**RECEITAS["moderada"], "KNN": RECEITAS["forte"]["KNN"]}


def avaliar(modelo, df, tipo):
    x = df[CAMPOS].to_numpy(dtype=float)
    y = df.classe.astype(str).to_numpy()
    p = modelo.predict(x)
    pos = list(modelo.classes_).index("arvore")
    if hasattr(modelo, "predict_proba"):
        s = modelo.predict_proba(x)[:,pos]
    else:
        s = modelo.decision_function(x) * (1 if pos == 1 else -1)
    return dict(referencia=tipo, segmentos=len(df), recortes=df.id_recorte.nunique(),
                f1_macro=f1_score(y,p,average="macro",labels=["arvore","graminea"],zero_division=0),
                acuracia=accuracy_score(y,p),
                auc_roc=roc_auc_score((y=="arvore").astype(int),s) if len(set(y))==2 else np.nan,
                confusao=confusion_matrix(y,p,labels=["arvore","graminea"]).tolist())


def executar(pasta):
    tvt = pd.read_csv(pasta/"tvt_256"/"amostras_tvt.csv")
    originais = pd.read_csv(pasta/"amostras.csv")
    if tvt.duplicated(["id_recorte","sid"]).any() or set(tvt.regiao)!={TREINO}:
        raise ValueError("Partição inválida ou com repetição")
    conjuntos = {c:tvt[tvt.conjunto==c] for c in ("treino","validacao","teste")}
    for nome,df in conjuntos.items():
        if set(df.classe)!={"arvore","graminea"}:
            raise ValueError(f"Classe ausente em {nome}")
        if not np.isfinite(df[CAMPOS].to_numpy(dtype=float)).all():
            raise ValueError(f"Atributos inválidos em {nome}")
    resultados = []
    modelos = {}
    with threadpool_limits(limits=1):
        for nome, parametros in RECEITA.items():
            m=criar_modelo(nome,parametros)
            m.fit(conjuntos["treino"][CAMPOS].to_numpy(),conjuntos["treino"].classe.to_numpy())
            modelos[nome]=m
            resultados.append(dict(modelo=nome, conjunto="validacao", regiao=TREINO,
                                   **avaliar(m,conjuntos["validacao"],"rotulos_area1")))
        escolhido = sorted(resultados,key=lambda r:(-r["f1_macro"],r["modelo"]))[0]["modelo"]
        final=modelos[escolhido]
        for conjunto in ("treino","teste"):
            resultados.append(dict(modelo=escolhido, conjunto=conjunto, regiao=TREINO,
                                   **avaliar(final,conjuntos[conjunto],"rotulos_area1")))
        ext=originais[(originais.regiao.isin(EXTERNAS)) &
                      (originais.classe.isin(["arvore","graminea"])) &
                      (originais.referencia.astype(str).str.lower()=="true")]
        for reg in EXTERNAS:
            d=ext[ext.regiao==reg]
            if len(d):
                resultados.append(dict(modelo=escolhido, conjunto="comparacao_externa_CHMv2",
                                       regiao=reg, **avaliar(final,d,"pseudorrotulos_CHMv2_nao_humanos")))
    destino=pasta/"tvt_256"
    destino.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(resultados).to_csv(destino/"metricas_tvt.csv",index=False)
    joblib.dump(final,destino/"modelo_selecionado.joblib")
    (destino/"selecao.json").write_text(json.dumps(dict(
        modelo=escolhido,criterio="maior F1-macro na validação",
        teste_usado_para_selecao=False,regioes_externas_usadas_no_ajuste=False,
        ressalva="Métricas externas indicam concordância com pseudo-rótulos CHMv2, não validação humana independente."
    ),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(pd.DataFrame(resultados)[["modelo","conjunto","regiao","f1_macro","auc_roc"]].to_string(index=False))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("resultados",type=Path)
    args=cli.parse_args()
    executar(args.resultados)
