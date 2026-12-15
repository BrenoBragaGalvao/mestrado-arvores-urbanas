"""Testes de invariantes da partição externa; dados sintéticos."""
import sys
from pathlib import Path
import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import box
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from grade_256 import TREINO,EXTERNAS
from validar_testar_externas_256 import particionar, selecionar

def base():
    rec,am=[],[]
    for i,reg in enumerate([TREINO,*EXTERNAS]):
        for l in range(9):
            for c in range(6):
                k=f"{reg}_{l}_{c}"
                x=(c+i*30)*128; y=l*128
                rec.append(dict(regiao=reg,id_recorte=k,linha=l,coluna=c+i*30,geometry=box(x,y,x+128,y+128)))
                for sid,cls in enumerate(("arvore","graminea")):
                    am.append(dict(regiao=reg,id_recorte=k,referencia=True,classe=cls,sid=sid))
    return gpd.GeoDataFrame(rec,crs=31982),pd.DataFrame(am)

def test_separacao_e_treino():
    a,b=base()
    inv,ref,meta=particionar(a,b)
    assert set(ref.loc[ref.regiao==TREINO,"conjunto"])=={"treino"}
    assert len(ref.loc[ref.regiao==TREINO])==len(b.loc[b.regiao==TREINO])
    assert not ref.groupby("id_recorte").conjunto.nunique().gt(1).any()
    assert meta["distancia_minima_validacao_teste_m"]>25
    assert set(ref[ref.regiao!=TREINO].conjunto)=={"validacao","teste","fora_avaliacao"}
    for reg in EXTERNAS:
        for c in ["validacao","teste"]:
            assert set(ref[(ref.regiao==reg)&(ref.conjunto==c)].classe)=={"arvore","graminea"}

def test_falha_sem_duas_classes():
    a,b=base()
    b.loc[b.regiao==EXTERNAS[0],"classe"]="arvore"
    with pytest.raises(ValueError,match="duas classes"):
        particionar(a,b)

def test_selecao_usa_media_regional():
    rows=[]
    for i,reg in enumerate(EXTERNAS):
        for nome,f in [("A",[.9,.6,.6][i]),("B",.75)]:
            rows.append(dict(regiao=reg,modelo=nome,ndvi="com",f1_total=f,auc_total=.8))
    nome,r=selecionar(pd.DataFrame(rows))
    assert nome=="B"
