"""Casos limítrofes da transferência por recorte."""
from pathlib import Path
import sys

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
import rasterio as rio
from shapely import box, STRtree, LineString
from sklearn.metrics import roc_auc_score, f1_score

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from grade_256 import (AREA, CAMPOS, EMBARGO, EPSG, EXTERNAS, Grade, PIXELS, RES,
                       TREINO, impedimento, validar_grade, zona_protegida)
from recortar_256 import mascara, segmentar, verificar_fonte
from calcular_transferencia import (candidatos, classes_porte, consolidar, indicadores, pseudo,
                                   sorteios, treinar, validar_amostras)
from medir_256 import distancia_ate_rede, poligonos

g = Grade(480000.5,6800000)
z = g.poligono(0,0)
ext = EXTERNAS[0]


def linha(i,j,r):
    return dict(id_recorte=g.chave(i,j),geometry=g.poligono(i,j),linha=i,coluna=j,
                regiao=r,motivo="aceito",area_valida_m2=AREA,segmentos=3,hash_pixels=f"{i}_{j}")


def exemplo():
    return gpd.GeoDataFrame([linha(0,0,TREINO),linha(0,2,ext),linha(0,3,ext)],crs=EPSG)


def test_malha():
    assert (PIXELS,RES,AREA)==(256,.5,16384)
    assert g.poligono(2,-1).area==AREA
    assert g.celula(g.x+128,g.y-128)==(1,1)
    assert g.celula(g.x-.001,g.y+.001)==(-1,-1)
    assert g.extensao(z.bounds)==(0,0,1,1)
    r = validar_grade(exemplo(),g,z)
    assert r["soma_m2"]==r["uniao_m2"]==3*AREA


def test_reserva_integral():
    reserva = zona_protegida(z.bounds,z.buffer(1))
    assert reserva.covers(z)
    assert impedimento(z,ext,z,set(),"diferente")=="sobreposicao_area1"
    assert impedimento(z,TREINO,z,set(),"a")==""
    assert impedimento(g.poligono(0,3),ext,z,{"a"},"a")=="duplicata_geografica"


@pytest.mark.parametrize("delta,motivo",[(-.01,"sobreposicao_area1"),(0,"faixa_25m"),
                                         (25,"faixa_25m"),(25.0001,"")])
def test_deslocamento(delta,motivo):
    x = z.bounds[2]+delta
    outro = box(x,g.y-128,x+128,g.y)
    assert impedimento(outro,ext,z,set(),"nova_fonte")==motivo


@pytest.mark.parametrize("col,valor",[("geometry",g.poligono(0,1)),("id_recorte","x"),
                                      ("area_valida_m2",16383),("hash_pixels","0_0")])
def test_sobreposicao_e_copia_com_outro_nome(col,valor):
    d = exemplo()
    d.at[1,col] = valor
    with pytest.raises(ValueError):
        validar_grade(d,g,z)


def test_duas_fontes():
    d = exemplo()
    f = gpd.GeoDataFrame([linha(0,2,EXTERNAS[1])],crs=EPSG)
    with pytest.raises(ValueError):
        validar_grade(pd.concat([d,f]),g,z)
    with pytest.raises(ValueError):
        validar_grade(d,g,z.buffer(108))


def test_mascaras_borda_e_tamanho(tmp_path):
    a = np.ones((3,256,256),dtype="uint8")
    a[2,3,9] = 0
    path = tmp_path/"a.tif"
    with rio.open(path,"w",driver="GTiff",width=256,height=256,count=3,dtype="uint8",
                  transform=g.transform(0,0),crs=EPSG,nodata=0) as ds:
        ds.write(a)
    with rio.open(path) as ds:
        assert verificar_fonte(ds,3,"uint8")["linhas"]==256
        assert mascara(ds,g.transform(0,0),[1,2,3]).sum()==65535
        assert not mascara(ds,g.transform(0,1),[1]).any()
        with pytest.raises(ValueError):
            verificar_fonte(ds,4,"uint16")
    with pytest.raises(ValueError):
        segmentar(a[:,:,:255],np.ones((4,256,256)))


def test_conflito():
    pts = pd.DataFrame(dict(id_recorte=["a"]*4,sid=[1,1,2,2],classe=["a","a","a","g"],motivo="aceito"))
    assert list(consolidar(pts).motivo)==["aceito","consolidado","conflito","conflito"]


def test_amostragem_e_repeticao():
    ac = exemplo().iloc[1:]
    d = pd.DataFrame(candidatos(ac,10,5))
    assert d.iloc[:2].id_recorte.nunique()==2 and not d.duplicated(["id_recorte","sid"]).any()
    u,m,w = sorteios(d.id_recorte,10)
    assert set(u)==set(ac.id_recorte) and m.shape==(100,2) and np.all(m.sum(axis=1)==2)
    for k,chave in enumerate(u):
        assert np.all(w[:,d.id_recorte==chave]==m[:,[k]])


def test_fuga_de_teste():
    d = pd.DataFrame(dict(regiao=[TREINO]*2,classe=["arvore","graminea"]))
    d[CAMPOS] = np.ones((2,3))
    d.loc[1,"regiao"] = ext
    with pytest.raises(ValueError):
        treinar(d,CAMPOS)
    a = pd.DataFrame([dict(regiao=TREINO,id_segmento="u",id_recorte=g.chave(0,0),sid=0,x=g.x+4,y=g.y-5)])
    validar_amostras(a,exemplo())
    for b in [a.assign(regiao=ext),a.assign(x=g.x+130),pd.concat([a,a])]:
        with pytest.raises(ValueError):
            validar_amostras(b,exemplo())


def test_limites():
    h = np.array([np.nan,0,2,3,5,6,7])
    assert list(classes_porte(h,np.ones(7,bool)))==[4,4,1,2,2,2,3]
    assert list(map(pseudo,h))==["sem_altura","graminea","intermediaria","intermediaria",
                                "arvore","arvore","arvore"]
    s = np.array([[0,1],[1,0]],dtype=np.uint16)
    assert sum(p.area for p in poligonos(s,g.transform(0,0)))==1
    rede = STRtree([LineString([(0,0),(0,10)])])
    assert list(distancia_ate_rede([box(x,0,x+1,1) for x in [0,3,3.01]],rede))==[0,3,np.inf]


def test_metricas_e_sorteio_sem_classe():
    y,p = np.array([1,0,1,0]),np.array([1,0,0,0])
    score = np.array([.9,.1,.4,.4])
    w = np.array([[2,1,3,0],[0,4,0,0]])
    met = indicadores(y,p,score,w)
    assert met.f1[0]==pytest.approx(f1_score(y,p,average="macro",sample_weight=w[0]))
    assert met.auc[0]==pytest.approx(roc_auc_score(y,score,sample_weight=w[0]))
    assert not met.valida[1] and np.isnan(met.f1[1])
