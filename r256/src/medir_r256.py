"""Altura CHMv2 e distâncias em planta, sem acesso às previsões ou a rótulos de treino."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse

import geopandas as gpd
import numpy as np
import pandas as pd
import pyogrio
import pyproj
import rasterio as rio
from rasterio.features import shapes
from rasterio.warp import transform_bounds
from rasterio.windows import Window
import shapely
from shapely.geometry import shape

EPSG=31982
TREINO='area1_caxias'
ALTURA = 5.0
LATERAL = 3.0
CHM = {"2103121330": "b19bf9828015d7b3df781f5901769171d9d887624d6e5a2d7f1b0e4ed9fc9045",
       "2103123110": "382d24d7760c8fe3ead22eb3c63376f2dce9849949c27e9b922e6d36681b7089"}


def fonte_chm(reg):
    return "2103121330" if reg in [TREINO, "sagrada_familia_caxias"] else "2103123110"


def poligonos(seg, trans):
    partes = [[] for _ in range(int(seg.max())+1)]
    for geo, si in shapes(seg, transform=trans):
        partes[int(si)].append(shape(geo))
    if any(not objetos for objetos in partes):
        raise ValueError("IDs de segmentação descontínuos")
    conjuntos = np.array([c[0] if len(c)==1 else shapely.union_all(c) for c in partes],dtype=object)
    invalida = ~shapely.is_valid(conjuntos)
    if invalida.any():
        conjuntos[invalida] = shapely.make_valid(conjuntos[invalida])
    if shapely.is_empty(conjuntos).any() or not shapely.is_valid(conjuntos).all():
        raise ValueError("Polígono inválido")
    if not np.allclose(shapely.area(conjuntos), np.bincount(seg.ravel()) * abs(trans.determinant),
                       rtol=0, atol=1e-5):
        raise ValueError("A vetorização alterou a área")
    return conjuntos


def alturas(chm, xy, ida, volta,seg,tr):
    # Consulta exatamente os centros dos pixels do produto original dentro
    # do disco em UTM. A janela de leitura inclui uma margem de segurança.
    xx,yy = xy.T
    u,v = ida.transform(xx,yy)
    a = chm.transform
    if not a.is_rectilinear or not a.a>0 or not a.e<0:
        raise ValueError("Orientação CHMv2 inválida")
    col = np.floor((u-a.c)/a.a).astype(int)
    lin = np.floor((v-a.f)/a.e).astype(int)
    raio = int(np.ceil(1.35*ALTURA/min(chm.res)))+1
    c,r = col.min()-raio, lin.min()-raio
    w,h = col.max()-c+raio+1,lin.max()-r+raio+1
    if c<0 or r<0 or c+w>chm.width or r+h>chm.height:
        raise ValueError("CHMv2 sem cobertura da vizinhança")
    valores = chm.read(1,window=Window(c,r,w,h),masked=True).astype("float32").filled(np.nan)
    py,px = np.indices(valores.shape)
    X,Y = volta.transform(a.c+(px+c+.5)*a.a,a.f+(py+r+.5)*a.e)
    di,dj = np.indices((2*raio+1,)*2).reshape(2,-1)-raio
    rr,cc = (lin-r)[:,None]+di,(col-c)[:,None]+dj
    xs,ys=X[rr,cc],Y[rr,cc]
    d2=(xs-xx[:,None])**2+(ys-yy[:,None])**2
    assert np.min(d2[:,(abs(di)==raio)|(abs(dj)==raio)])>25
    z=valores[rr,cc]
    centro=z[:,len(di)//2].copy()
    centro[(centro==255)|(centro<0)]=np.nan
    ok=(d2<=25)&np.isfinite(z)&(z>=0)&(z!=255)
    def maximum(sel):
        result=np.max(np.where(sel,z,-np.inf),axis=1)
        result[~sel.any(axis=1)]=np.nan
        return result
    hs=[centro]+[maximum(ok&(d2<=i*i)) for i in range(1,6)]
    ii,jj=np.where(ok)
    col_s=np.floor((xs[ii,jj]-tr.c)/tr.a).astype(int)
    lin_s=np.floor((ys[ii,jj]-tr.f)/tr.e).astype(int)
    within=(col_s>=0)&(col_s<seg.shape[1])&(lin_s>=0)&(lin_s<seg.shape[0])
    p=np.where(within)[0]
    inside=np.zeros_like(ok)
    inside[ii[p],jj[p]]=seg[lin_s[p],col_s[p]]==ii[p]
    hs.append(maximum(inside))
    dist2=np.where(ok&(z==hs[5][:,None]),d2,np.inf)
    arg=np.argmin(dist2,axis=1)
    ix=(np.arange(len(xx)),arg)
    dd=np.sqrt(dist2[ix]);dd[~np.isfinite(dd)]=np.nan
    pos=np.column_stack([xs[ix],ys[ix]])
    pos[np.isnan(dd)]=np.nan
    return dict(alt=np.column_stack(hs),distmax=dd,localmax=pos,interno=inside[ix],
                validos=ok.sum(1).astype('uint16'),dentro=(d2<=25).sum(1).astype('uint16'),
                sentinela=((z==255)&(d2<=25)).sum(1).astype('uint16'))

def distancia_ate_rede(geoms, arvore):
    d = np.full(len(geoms),np.inf)
    pares,dist = arvore.query_nearest(geoms, return_distance=True, max_distance=LATERAL,
                                     all_matches=False)
    d[pares[0]] = dist
    if set(np.where(d==0)[0]) != set(arvore.query(geoms,predicate="intersects")[0]):
        raise ValueError("Inconsistência da interseção em planta")
    return d


