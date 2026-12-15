"""Grade única do estudo de transferência. Todas as distâncias estão em metros."""
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from rasterio.transform import from_origin
import shapely

EPSG = 31982
PIXELS = 256
RES = 0.50
LADO = PIXELS * RES
AREA = LADO**2
EMBARGO = 25
SEMENTE = 20261201
N_REAMOSTRAGENS = 100
N_CANDIDATOS = 4000
CAMPOS = ["mean_intensity", "mean_edges", "mean_ndvi"]
TREINO = "area1_caxias"
NOMES = {TREINO: "Área 1", "sagrada_familia_caxias": "Sagrada Família",
         "lomba_grande_novo_hamburgo": "Lomba Grande", "cristo_rei_sao_leopoldo": "Cristo Rei"}
EXTERNAS = list(NOMES)[1:]
PARAMS = dict(kernel_size=3, max_dist=5, ratio=0.04, rng=42)


def assinatura(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for dados in iter(lambda: f.read(2**20), b""):
            h.update(dados)
    return h.hexdigest()


def salvar_json(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                          encoding="utf-8")


@dataclass(frozen=True)
class Grade:
    x: float
    y: float

    def chave(self, i, j):
        return f"{EPSG}_{self.x:.9f}_{self.y:.9f}_{i}_{j}"

    def celula(self, x, y):
        # Pontos na fronteira pertencem à célula à direita e abaixo.
        return (math.floor((self.y-y)/LADO), math.floor((x-self.x)/LADO))

    def poligono(self, i, j):
        return shapely.box(self.x+j*LADO, self.y-(i+1)*LADO,
                           self.x+(j+1)*LADO, self.y-i*LADO)

    def transform(self, i, j):
        return from_origin(self.x+j*LADO, self.y-i*LADO, RES, RES)

    def extensao(self, bounds):
        x0, y0, x1, y1 = bounds
        return (math.floor(round((self.y-y1)/LADO, 10)),
                math.floor(round((x0-self.x)/LADO, 10)),
                math.ceil(round((self.y-y0)/LADO, 10)),
                math.ceil(round((x1-self.x)/LADO, 10)))


def zona_protegida(rgb_bounds, aoi):
    if aoi.is_empty or not aoi.is_valid or not aoi.intersects(shapely.box(*rgb_bounds)):
        raise ValueError("AOI da Área 1 incompatível com a imagem")
    return shapely.union(shapely.box(*rgb_bounds), aoi)


def impedimento(poly, regiao, zona, ocupados, chave):
    if regiao != TREINO:
        if poly.intersection(zona).area > 0:
            return "sobreposicao_area1"
        if poly.distance(zona) <= EMBARGO:
            return "faixa_25m"
    if chave in ocupados:
        return "duplicata_geografica"
    return ""


def validar_grade(inventario, grade, zona):
    """Segunda conferência independente, com geometrias reais e índice espacial."""
    a = inventario.query("motivo == 'aceito'").reset_index(drop=True)
    if a.empty or a.crs is None or a.crs.to_epsg() != EPSG:
        raise ValueError("Sem recortes ou CRS incompatível")
    g = a.geometry.to_numpy()
    for row in a.itertuples():
        i, j = row.linha, row.coluna
        if (row.id_recorte != grade.chave(i, j) or not row.geometry.equals(grade.poligono(i, j))
                or row.area_valida_m2 != AREA or row.regiao not in NOMES):
            raise ValueError(f"Recorte inconsistente {row.id_recorte} {row.geometry.bounds}")
    if a.id_recorte.duplicated().any():
        raise ValueError("Recortes repetidos " + str(a.loc[a.id_recorte.duplicated(), "id_recorte"].tolist()))
    if "hash_pixels" in a and a.hash_pixels.duplicated().any():
        raise ValueError("Mesmo conteúdo em locais diferentes. Verificar georreferenciamento.")
    idx, jdx = shapely.STRtree(g).query(g, predicate="intersects")
    sel = idx < jdx
    i, j = idx[sel], jdx[sel]
    ruins = shapely.area(shapely.intersection(g[i], g[j])) > 0
    if ruins.any():
        raise ValueError(f"Interseção positiva {a.iloc[i[ruins]].id_recorte.tolist()}")
    ext = a.regiao != TREINO
    d = shapely.distance(g[ext], zona)
    if (d <= EMBARGO).any():
        raise ValueError("Invasão da zona de treino " + str(a[ext].loc[d <= EMBARGO,
                         ["id_recorte", "geometry"]].to_dict("records")))
    soma, uniao = float(shapely.area(g).sum()), float(shapely.union_all(g).area)
    if not math.isclose(soma, uniao, rel_tol=0, abs_tol=1e-5):
        raise ValueError("Área duplicada")
    return dict(recortes=len(g), duplicatas=0, sobreposicoes=0, violacoes_25m=0,
                soma_m2=soma, uniao_m2=uniao, distancia_minima_m=float(d.min()) if len(d) else None)


def exportar_inventario(gdf, pasta, nome="inventario"):
    gdf.to_file(pasta/f"{nome}.gpkg", layer=nome, driver="GPKG", index=False)
    gdf.drop(columns=["geometry"]).to_csv(pasta/f"{nome}.csv", index=False)

