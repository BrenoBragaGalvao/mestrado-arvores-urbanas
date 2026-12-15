"""Testes sinteticos da particao geográfica com duas faixas de embargo."""
import sys
from pathlib import Path
import pandas as pd
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dividir_tvt_faixas_256 import dividir_faixas

def dados():
    rec,inv=[],[]
    for i in range(1,28):
        for j in (1,3,5,7,9,11):
            id=f"{i}_{j}"
            inv.append(dict(id_recorte=id,regiao="area1_caxias",motivo="aceito",linha=i,coluna=j))
            for n,cls in enumerate(("arvore","graminea")):
                rec.append(dict(regiao="area1_caxias",id_recorte=id,
                                sid=n,classe=cls,referencia=True,
                                mean_intensity=.01,mean_edges=.1,mean_ndvi=.5))
    return pd.DataFrame(rec),pd.DataFrame(inv)

def test_faixas_nunca_duplicam_recortes():
    am,inv=dados()
    p,s,m=dividir_faixas(am,inv)
    assert s.segmentos.sum()==len(am)
    assert not p.duplicated(["id_recorte","sid"]).any()
    assert set(p[p.conjunto=="treino"].linha).issubset(set(range(1,19)))
    assert set(p[p.conjunto=="validacao"].linha).issubset(set(range(20,24)))
    assert set(p[p.conjunto=="teste"].linha).issubset(set(range(25,28)))
    assert set(p[p.conjunto=="excluido_embargo"].linha)=={19,24}
    assert m["lado_m"]==128
    assert s.loc[s.conjunto=="treino","recortes"].item()>0

def test_referencias_nao_aceitas_falham():
    am,inv=dados()
    am.loc[0,"id_recorte"]="invalido"
    with pytest.raises(ValueError,match="fora de recorte aceito"):
        dividir_faixas(am,inv)

def test_duplicacao_falha():
    am,inv=dados()
    with pytest.raises(ValueError,match="duplicados"):
        dividir_faixas(pd.concat([am,am.iloc[:1]],ignore_index=True),inv)
