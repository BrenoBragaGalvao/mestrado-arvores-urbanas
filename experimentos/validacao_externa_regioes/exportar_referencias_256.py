"""Exporta para QGIS os segmentos usados no ajuste e nos testes, sem dissolver vizinhos."""
from pathlib import Path
import argparse

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio as rio
from rasterio.features import shapes
import shapely
from shapely.geometry import shape

from grade_256 import EPSG, RES, TREINO, validar_grade
from calcular_transferencia import grade_validada, validar_amostras, PRINCIPAL


def exportar(pasta):
    inv,grade,zona = grade_validada(pasta)
    validar_grade(inv,grade,zona)
    aceitos = inv[inv.motivo=="aceito"]
    am = pd.read_csv(pasta/"amostras.csv",float_precision="round_trip")
    validar_amostras(am,aceitos)
    am = am[am.referencia].copy()
    limites = aceitos.set_index("id_recorte").geometry
    pol = {}
    for chave,dados in am.groupby("id_recorte"):
        partes = {int(sid):[] for sid in dados.sid}
        with rio.open(pasta/"rotulos_qs"/(chave+".tif")) as ds:
            seg = ds.read(1)
            for f,s in shapes(seg,mask=np.isin(seg,dados.sid),transform=ds.transform):
                partes[int(s)].append(shape(f))
        for a in dados.itertuples():
            obj = shapely.make_valid(shapely.union_all(partes[a.sid]))
            if (not obj.is_valid or not limites[chave].covers(obj) or
                    not obj.covers(shapely.Point(a.x,a.y)) or abs(obj.area-a.n_pixels*RES**2)>1e-5):
                raise ValueError(f"Geometria inconsistente {a.id_segmento}")
            pol[a.id_segmento] = obj
    gdf = gpd.GeoDataFrame(am,geometry=am.id_segmento.map(pol),crs=EPSG)
    gdf["area_m2"] = gdf.area
    gdf["funcao"] = np.where(gdf.regiao==TREINO,"treino","teste")
    gdf["fonte"] = np.where(gdf.regiao==TREINO,"original","CHMv2")
    prev = pd.read_csv(pasta/"previsoes.csv")
    mask = (prev.modelo==PRINCIPAL)&(prev.ndvi=="com")
    pr = prev.loc[mask,["id_segmento","score","arvore"]].rename(columns={"arvore":"previsao_arvore"})
    gdf = gdf.merge(pr,how="left",on="id_segmento",validate="one_to_one")
    if not (gdf.score.isna()==(gdf.funcao=="treino")).all():
        raise ValueError("Conferir previsões externas")
    gs = gdf.geometry.to_numpy()
    i,j = shapely.STRtree(gs).query(gs,predicate="intersects")
    pares = i<j
    if (shapely.area(shapely.intersection(gs[i[pares]],gs[j[pares]]))>0).any():
        raise ValueError("Interseção positiva entre referências")
    dst = pasta/"segmentos_avaliados.gpkg"
    for reg,df in gdf.groupby("regiao",sort=False):
        df.to_file(dst,layer=reg,index=False)
        print(reg,len(df),df.id_recorte.nunique(),flush=True)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("saida",type=Path)
    exportar(cli.parse_args().saida)
