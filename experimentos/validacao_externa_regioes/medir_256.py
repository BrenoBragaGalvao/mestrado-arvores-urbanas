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

from grade_256 import EPSG, NOMES, TREINO, assinatura, salvar_json
from recortar_256 import ler_regiao

ALTURA = 5.0
LATERAL = 3.0
CHM = {"2103121330": "b19bf9828015d7b3df781f5901769171d9d887624d6e5a2d7f1b0e4ed9fc9045",
       "2103123110": "382d24d7760c8fe3ead22eb3c63376f2dce9849949c27e9b922e6d36681b7089"}


def fonte_chm(reg):
    return "2103121330" if reg in [TREINO, "sagrada_familia_caxias"] else "2103123110"


def rede_regional(dados, fonte, destino, regioes=None):
    """BDGD RGE 396, 31/12/2025. Usa apenas as linhas aéreas do protocolo."""
    destino.mkdir(parents=True,exist_ok=True)
    valores = {}
    for reg in (NOMES if regioes is None else regioes):
        with rio.open(ler_regiao(dados,reg)[0]) as ds:
            l,b,r,t = ds.bounds
        bbox = transform_bounds(EPSG,4674,l-100,b-100,r+100,t+100)
        def ler(n, campo):
            return pyogrio.read_dataframe(fonte/f"a000000{n}.gdbtable", columns=[campo],
                                          bbox=bbox).to_crs(EPSG)
        rede = []
        for n, nivel in zip(("35","36","37"),("AT","MT","BT")):
            linhas = ler(n, "TIP_INST")
            linhas = linhas.loc[linhas.TIP_INST.isin(["RD_AER_URB","LD_AER_AT"])].copy()
            linhas["nivel"] = nivel
            rede.append(linhas)
        rede = gpd.GeoDataFrame(pd.concat(rede,ignore_index=True),crs=EPSG)
        if reg == TREINO:
            postes = gpd.read_file(dados/"area1"/"postes.gpkg",columns=[]).to_crs(EPSG)
        else:
            postes = ler("38","TIP_PN")
            postes = postes[postes.TIP_PN=="POS"]
        postes = postes[postes.intersects(shapely.box(l,b,r,t))]
        if rede.empty or not rede.is_valid.all():
            raise ValueError(f"Verifique a rede de {reg}")
        destino_reg = destino/(reg+".gpkg")
        rede.to_file(destino_reg,layer="linhas",index=False)
        postes.to_file(destino_reg,layer="postes",index=False)
        valores[reg] = dict(trechos=len(rede),postes_no_retangulo=len(postes))
        print(reg,valores[reg],flush=True)
    salvar_json(destino/"rede.json",valores)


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


def alturas(chm, xy, ida, volta):
    # Consulta exatamente os centros dos pixels do produto original dentro
    # do disco em UTM. A janela de leitura inclui uma margem de segurança.
    xx,yy = xy.T
    u,v = ida.transform(xx,yy)
    a = chm.transform
    if not a.is_rectilinear or not a.a>0 or not a.e<0:
        raise ValueError("Orientação CHMv2 inválida")
    col = np.floor((u-a.c)/a.a).astype(int)
    lin = np.floor((v-a.f)/a.e).astype(int)
    raio = int(np.ceil(2*ALTURA/min(chm.res)))+1
    c,r = col.min()-raio, lin.min()-raio
    w,h = col.max()-c+raio+1,lin.max()-r+raio+1
    if c<0 or r<0 or c+w>chm.width or r+h>chm.height:
        raise ValueError("CHMv2 sem cobertura da vizinhança")
    valores = chm.read(1,window=Window(c,r,w,h),masked=True).astype("float32").filled(np.nan)
    py,px = np.indices(valores.shape)
    X,Y = volta.transform(a.c+(px+c+.5)*a.a,a.f+(py+r+.5)*a.e)
    di,dj = np.indices((2*raio+1,)*2).reshape(2,-1)-raio
    rr,cc = (lin-r)[:,None]+di,(col-c)[:,None]+dj
    dentro = (X[rr,cc]-xx[:,None])**2 + (Y[rr,cc]-yy[:,None])**2 <= ALTURA**2+1e-7
    z = valores[rr,cc]
    ok = dentro & np.isfinite(z) & (z>=0) & (z!=255)
    saida = np.max(np.where(ok,z,-np.inf),axis=1)
    saida[~ok.any(axis=1)] = np.nan
    return saida


def distancia_ate_rede(geoms, arvore):
    d = np.full(len(geoms),np.inf)
    pares,dist = arvore.query_nearest(geoms, return_distance=True, max_distance=LATERAL,
                                     all_matches=False)
    d[pares[0]] = dist
    if set(np.where(d==0)[0]) != set(arvore.query(geoms,predicate="intersects")[0]):
        raise ValueError("Inconsistência da interseção em planta")
    return d


def lote(args):
    dados, pasta, reg, chaves = args
    rede = gpd.read_file(pasta/"rede"/(reg+".gpkg"),layer="linhas")
    arvore = shapely.STRtree(rede.geometry.to_numpy())
    with rio.open(dados/"chm"/(fonte_chm(reg)+".tif")) as chm:
        ida = pyproj.Transformer.from_crs(EPSG,chm.crs,always_xy=True)
        volta = pyproj.Transformer.from_crs(chm.crs,EPSG,always_xy=True)
        for chave in chaves:
            destino = pasta/"medidas"/(chave+".npz")
            with rio.open(pasta/"rotulos_qs"/(chave+".tif")) as d:
                g = poligonos(d.read(1), d.transform)
            xy = shapely.get_coordinates(shapely.point_on_surface(g))
            z = alturas(chm,xy,ida,volta)
            dist = distancia_ate_rede(g,arvore)
            np.savez(destino,xy=xy,h=z,d=dist)
    return len(chaves)


def medir(dados, pasta, inv, processos=4):
    (pasta/"medidas").mkdir(exist_ok=True)
    for key in {fonte_chm(r) for r in inv.regiao.unique()}:
        if assinatura(dados/"chm"/(key+".tif")) != CHM[key]:
            raise ValueError(f"Versão CHMv2 não conferida {key}")
    tarefas = []
    for reg, df in inv.query("motivo == 'aceito'").groupby("regiao",sort=False):
        fatias = np.array_split(df.id_recorte.to_numpy(), min(processos,len(df)))
        tarefas += [(dados,pasta,reg,f.tolist()) for f in fatias]
    total = 0
    with ProcessPoolExecutor(max_workers=processos) as pool:
        for n in pool.map(lote,tarefas):
            total += n
            print("Recortes medidos",total,flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dados", type=Path)
    parser.add_argument("saida", type=Path)
    parser.add_argument("bdgd", type=Path)
    parser.add_argument("--processos",type=int,default=4)
    parser.add_argument("--so-rede",action="store_true")
    args = parser.parse_args()
    rede_regional(args.dados,args.bdgd,args.saida/"rede")
    if not args.so_rede:
        medir(args.dados,args.saida,gpd.read_file(args.saida/"grade.gpkg"),args.processos)

