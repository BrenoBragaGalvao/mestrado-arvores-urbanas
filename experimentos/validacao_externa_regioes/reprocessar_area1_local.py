"""Reprodução local da Área 1 com fontes privadas e recortes públicos verificados.

Uso: python reprocessar_area1_local.py dados fontes_publicas treino_aceitos.csv modelo.joblib saida
dados: AOI_RGB_NEW.tif, AOI_NEW_MULTI.tif, postes.gpkg.
fontes_publicas: artefato fontes-publicas-area1 da execução 49645004019.
treino_aceitos.csv: recortes_aceitos_area1.csv do pacote de treinamento preservado.
O modelo deve ser o joblib local de procedência comprovada, escolhido na validação.
Nunca transmite dados privados para serviços externos.
"""
import argparse
from pathlib import Path
import json
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio as rio
from rasterio.transform import from_origin
from rasterio.windows import Window
from rasterio.vrt import WarpedVRT
from rasterio.enums import Resampling
from skimage.segmentation import quickshift
import shapely
import pyproj
import joblib

from grade_256 import assinatura, salvar_json, EPSG, PARAMS
from medir_256 import poligonos, alturas, distancia_ate_rede
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from aplicar_regiao import features_originales

RGB_SHA="07571d1509e831e51e2aec114abb9b4b13a6790d2ccad2ed8fe6e6569204c740"
MS_SHA="7ea21cf98989b2257a58764e8a23e06e2ab3776eb79d27fb738b938131f221db"
CHM_SHA="5a5f357618fdfaea6c8860693e8236823edbc9874aa9f5d50538bd8f844ace6c"
LINHAS_SHA="12b949a05569d9085eaf6a8bab237f770a452e746c6257f02ae41299983864b6"

def executar(dados,fontes,aceitos,modelo,saida):
    saida.mkdir(parents=True,exist_ok=True)
    for p,sha in [(dados/"AOI_RGB_NEW.tif",RGB_SHA),(dados/"AOI_NEW_MULTI.tif",MS_SHA),
                  (fontes/"chm_area1.tif",CHM_SHA),(fontes/"linhas_area1.gpkg",LINHAS_SHA)]:
        if assinatura(p)!=sha:raise ValueError("Fonte divergente: "+str(p))
    a=pd.read_csv(aceitos)
    if len(a)!=675 or a[["linha","coluna"]].duplicated().any():raise ValueError("Inventário da Área 1 divergente")
    mod=joblib.load(modelo)
    if set(mod.classes_)!={"arvore","graminea"}:raise ValueError("Classes inesperadas")
    rede=gpd.read_file(fontes/"linhas_area1.gpkg",layer="linhas").to_crs(EPSG)
    postes=gpd.read_file(dados/"postes.gpkg").to_crs(EPSG)
    arvore=shapely.STRtree(rede.geometry.to_numpy())
    linhas=[]
    with rio.open(dados/"AOI_RGB_NEW.tif") as rgb,rio.open(dados/"AOI_NEW_MULTI.tif") as ms,rio.open(fontes/"chm_area1.tif") as chm:
        x0,y0=rgb.bounds.left,rgb.bounds.top
        conf=dict(crs=rgb.crs,transform=from_origin(x0,y0,.5,.5),width=28*256,height=29*256,resampling=Resampling.bilinear,tolerance=1e-8)
        ida=pyproj.Transformer.from_crs(EPSG,chm.crs,always_xy=True)
        volta=pyproj.Transformer.from_crs(chm.crs,EPSG,always_xy=True)
        with WarpedVRT(rgb,**conf) as rv,WarpedVRT(ms,**conf) as mv:
            for row in a.itertuples():
                i,j=int(row.linha),int(row.coluna)
                win=Window(j*256,i*256,256,256)
                cor=rv.read([1,2,3],window=win)
                multi=mv.read([3,2,1,4],window=win)
                labels=quickshift(np.moveaxis(cor,0,-1),**PARAMS)
                _,inv=np.unique(labels.ravel(),return_inverse=True)
                seg=inv.reshape(256,256).astype("int32")
                n,X=features_originales(multi,seg,np.ones(seg.shape,dtype=bool))
                pred=mod.predict(X)=="arvore"
                geom=poligonos(seg,from_origin(x0+j*128,y0-i*128,.5,.5))
                xy=shapely.get_coordinates(shapely.point_on_surface(geom))
                h=alturas(chm,xy,ida,volta);d=distancia_ate_rede(geom,arvore)
                p1=pred&(h>0)&(h<3);p2=pred&(h>=3)&(h<=6);p3=pred&(h>6)
                linhas.append(dict(recorte=f"{i}_{j}",segmentos=len(h),arvores=int(pred.sum()),gramineas=int((~pred).sum()),p1=int(p1.sum()),p2=int(p2.sum()),p3=int(p3.sum()),sem_porte=int((pred&~(p1|p2|p3)).sum()),intersecao=int((p3&(d==0)).sum()),lateral=int((p3&(d>0)&(d<=3)).sum())))
                np.savez_compressed(saida/f"{i}_{j}.npz",seg=seg,h=h,d=d,tree=pred,xy=xy,X=X,n=n)
    df=pd.DataFrame(linhas);df["proximos"]=df.intersecao+df.lateral
    df.to_csv(saida/"inferencia_area1.csv",index=False)
    cov=shapely.union_all([shapely.box(x0+j*128,y0-(i+1)*128,x0+(j+1)*128,y0-i*128) for i,j in zip(a.linha,a.coluna)])
    pp=postes.geometry.to_numpy();ll=rede.geometry.to_numpy()
    pcover=pp[shapely.covers(cov,pp)]
    trechos=shapely.intersection(ll[shapely.intersects(cov,ll)],cov)
    tot={k:int(v) for k,v in df.select_dtypes("number").sum().to_dict().items()}
    tot.update(postes_distintos_coordenadas=len(set(shapely.to_wkb(pcover))),extensao_cadastral_km=float(shapely.length(trechos).sum()/1000),extensao_geometrica_unica_km=float(shapely.length(shapely.union_all(trechos))/1000),percentual_p3_proximo=100*tot["proximos"]/tot["p3"])
    salvar_json(saida/"resumo_area1.json",tot)
    print(json.dumps(tot,ensure_ascii=False,indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("dados","fontes","aceitos","modelo","saida"):p.add_argument(n,type=Path)
    a=p.parse_args();executar(a.dados,a.fontes,a.aceitos,a.modelo,a.saida)
