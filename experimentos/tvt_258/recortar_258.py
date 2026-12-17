"""Inventaria e recorta as imagens originais. Não recebe a seleção antiga de segmentos."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from collections import deque
import hashlib
import json
import os
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio as rio
from rasterio.enums import Resampling
from rasterio.vrt import WarpedVRT
from rasterio.windows import Window
from rasterio.features import geometry_mask
from shapely import box
from skimage.segmentation import quickshift

from grade_258 import (AREA, CAMPOS, EPSG, Grade, LADO, NOMES, PARAMS, PIXELS, RES, TREINO,
                       assinatura, exportar_inventario, impedimento, salvar_json,
                       validar_grade, zona_protegida)
from skimage.feature import canny
from skimage.color import rgb2hsv

def features_originales(multis, seg, valid):
    nir, red = multis[[3,0]].astype("float32")
    if (nir+red==0).any():
        raise ValueError("NDVI indefinido")
    ndvi = (nir - red) / (nir + red)
    v = rgb2hsv(np.moveaxis(multis[:3], 0, -1))[..., 2].astype("float32")
    bordas = canny(nir/10000.0,sigma=1)
    counts = np.bincount(seg.ravel())
    return counts, np.column_stack([np.bincount(seg.ravel(),weights=t.ravel())/counts for t in (v,bordas,ndvi)])

BASE = Path(__file__).resolve().parent
CANAIS = ("R", "G", "B", "NIR")


def verificar_fonte(ds, n, tipo):
    if (ds.crs is None or ds.crs.to_epsg() != EPSG or ds.count != n or
            not np.allclose(tuple(ds.transform)[:2]+tuple(ds.transform)[3:5],
                            [RES, 0, 0, -RES], rtol=0, atol=1e-9) or
            set(ds.dtypes) != {tipo}):
        raise ValueError(f"Revisar a origem, o CRS, as bandas e a resolução de {ds.name}")
    return dict(linhas=ds.height, colunas=ds.width, crs=ds.crs.to_string(),
                tipo=tipo, limites=list(ds.bounds), transform=list(ds.transform)[:6],
                nodata=ds.nodatavals, cores=[c.name for c in ds.colorinterp],
                sha256=assinatura(ds.name), arquivo=Path(ds.name).name)


def mascara(fonte, trans, bandas):
    # Vizinhos mais próximos na grade nativa de mesma resolução. Toda a máscara
    # das bandas é exigida, independentemente da interpolação dos valores.
    x, y = ~fonte.transform * (trans.c, trans.f)
    janela = Window(int(np.floor(x+.5)), int(np.floor(y+.5)), PIXELS, PIXELS)
    return (fonte.read_masks(bandas, window=janela, boundless=True) > 0).all(axis=0)


def geotiff(path, data, trans, nomes, item):
    with rio.open(path, "w", driver="GTiff", width=PIXELS, height=PIXELS,
                  count=len(data), crs=f"EPSG:{EPSG}", transform=trans,
                  dtype=data.dtype, tiled=True, blockxsize=144, blockysize=144,
                  compress="deflate", predictor=2, zlevel=4, interleave="band") as ds:
        ds.write(data)
        ds.descriptions = nomes
        ds.update_tags(id_recorte=item["id_recorte"], regiao=item["regiao"])


def segmentar(rgb, multi):
    if rgb.shape != (3, PIXELS, PIXELS) or multi.shape != (4, PIXELS, PIXELS):
        raise ValueError("Dimensão do recorte incompatível")
    labels = quickshift(np.moveaxis(rgb, 0, -1), **PARAMS)
    _, compact = np.unique(labels.reshape(-1), return_inverse=True)
    seg = compact.reshape(PIXELS, PIXELS).astype("uint16")
    cnt, x = features_originales(multi, seg, np.ones(seg.shape, bool))
    if not np.isfinite(x).all() or np.any(cnt == 0) or cnt.sum() != PIXELS**2:
        raise ValueError("Atributos ou segmentos inválidos")
    return seg, cnt, x


def gravar_item(pasta, item, trans, rgb, multi):
    chave = item["id_recorte"]
    controle=pasta/"atributos"/(chave+".npz")
    if controle.exists():
        with np.load(controle) as antigo:
            if "hash" in antigo and str(antigo["hash"])==item["hash_pixels"] and all((pasta/f/(chave+".tif")).exists() for f in ["imagens","rgb","rotulos_qs"]):
                return len(antigo["n"])
    seg, cnt, features = segmentar(rgb, multi)
    geotiff(pasta/"imagens"/(chave+".tif"), multi, trans, CANAIS, item)
    geotiff(pasta/"rgb"/(chave+".tif"), rgb, trans, ("R","G","B"), item)
    geotiff(pasta/"rotulos_qs"/(chave+".tif"), seg[None, ...], trans, ("segmento_local",), item)
    np.savez(controle.with_suffix(".novo.npz"),n=cnt,X=features,hash=item["hash_pixels"])
    controle.with_suffix(".novo.npz").replace(controle)
    return len(cnt)


def ler_regiao(entrada, regiao):
    if regiao == TREINO:
        return entrada/"area1"/"AOI_RGB_NEW.tif", entrada/"area1"/"AOI_NEW_MULTI.tif"
    return entrada/regiao/"rgb.tif", entrada/regiao/"multi.tif"


def executar(entrada, pasta, processos=4, bandas=BASE/"bandas_verificadas_jilin.json", regioes=None, reserva=None):
    entrada, pasta = Path(entrada), Path(pasta)
    if processos < 1:
        raise ValueError("Informe ao menos um processo")
    if (pasta/"grade.gpkg").exists():
        raise FileExistsError("Use uma pasta nova para manter os resultados anteriores")
    for sub in ("imagens", "rgb", "rotulos_qs", "atributos"):
        (pasta/sub).mkdir(exist_ok=True, parents=True)
    spec = json.loads(Path(bandas).read_text(encoding="utf-8"))
    regioes = list(NOMES) if regioes is None else list(regioes)
    if reserva is None:
        aoi = gpd.read_file(entrada/"area1"/"AOI_new.shp").to_crs(EPSG).geometry.union_all()
        with rio.open(ler_regiao(entrada, TREINO)[0]) as rgb:
            grade = Grade(rgb.bounds.left, rgb.bounds.top)
            zona = zona_protegida(rgb.bounds, aoi)
    else:
        if TREINO in regioes:
            raise ValueError("Reserva externa não substitui os dados da Área 1 no treino")
        origem, limites = reserva
        grade = Grade(*origem)
        zona = box(*limites)
        aoi = zona # envoltória conservadora da reserva original, somente para processamento externo
    gpd.GeoDataFrame({"tipo":["area_reservada", "AOI"]},geometry=[zona,aoi],crs=EPSG).to_file(
        pasta/"area_original.gpkg", layer="dominio", index=False)
    meta = dict(origem=[grade.x,grade.y], pixels=PIXELS, resolucao=RES, lado=LADO, ordem=list(NOMES),
                quickshift=PARAMS, campos=CAMPOS, bandas=list(CANAIS), imagens={})
    inventario, ocupados, hashes = [], set(), {}
    fila = deque()
    def concluir():
        item, fut = fila.popleft()
        item["segmentos"] = fut.result()

    with ProcessPoolExecutor(max_workers=processos) as pool, rio.Env(GDAL_CACHEMAX=400*1024**2):
        for reg in regioes:
            rgb_path, ms_path = ler_regiao(entrada, reg)
            import time
            if os.environ.get('AGUARDAR'):
                while not (rgb_path.exists() and ms_path.exists() and (reg==TREINO or (rgb_path.parent/".ok").exists())): time.sleep(3)
            with rio.open(rgb_path) as rgb, rio.open(ms_path) as ms:
                r = verificar_fonte(rgb, 3, "uint8")
                m = verificar_fonte(ms, 4, "uint16")
                base = spec[reg]
                assert json.loads((BASE/"antes.json").read_text())["imagens"][reg]["rgb"]["sha256"] == r["sha256"]
                ordem = base["ordem_R_G_B_NIR"]
                if (not base["confirmada"] or sorted(ordem) != [1,2,3,4] or
                        base["arquivo_multiespectral_sha256"] != m["sha256"]):
                    raise ValueError(f"Identidade ou ordem das bandas não confirmada em {reg}")
                meta["imagens"][reg] = dict(rgb=r, multiespectral=m, ordem=ordem)
                salvar_json(pasta/"origens.json", meta)
                i0,j0,i1,j1 = grade.extensao(rgb.bounds)
                limites = box(*rgb.bounds).intersection(box(*ms.bounds))
                if reg == TREINO:
                    limites = limites.intersection(aoi)
                conf = dict(crs=rgb.crs, transform=grade.transform(i0,j0),
                            width=(j1-j0)*PIXELS, height=(i1-i0)*PIXELS,
                            resampling=Resampling.bilinear, tolerance=1e-8)
                with WarpedVRT(rgb, **conf) as rv, WarpedVRT(ms, **conf) as mv:
                    for i in range(i0,i1):
                        for j in range(j0,j1):
                            chave = grade.chave(i,j)
                            pol = grade.poligono(i,j)
                            trans = grade.transform(i,j)
                            sobre = pol.intersection(zona).area if reg != TREINO else 0
                            motivo = impedimento(pol,reg,zona,ocupados,chave)
                            if not motivo and not limites.covers(pol):
                                motivo = "borda_incompleta" if not box(*rgb.bounds).covers(pol) else "fora_cobertura"
                            valid = mascara(rgb,trans,[1,2,3]) & mascara(ms,trans,ordem)
                            if reg == TREINO:
                                valid &= geometry_mask([aoi], valid.shape, trans, invert=True)
                            nvalidos = int(valid.sum())
                            if not motivo and nvalidos != PIXELS**2:
                                motivo = "sem_dados"
                            registro = dict(id_recorte=chave, regiao=reg, linha=i, coluna=j, epsg=EPSG,
                                x_min=pol.bounds[0], y_min=pol.bounds[1], x_max=pol.bounds[2], y_max=pol.bounds[3],
                                resolucao_m=RES, pixels_lado=PIXELS, area_valida_m2=nvalidos*RES**2,pixels_validos=nvalidos,lado_m=LADO,area_m2=AREA,
                                area_sobreposta_m2=sobre, distancia_area1_m=pol.distance(zona),
                                origem_rgb=r["arquivo"], origem_multi=m["arquivo"], hash_pixels="",
                                segmentos=0, motivo=motivo or "aceito", geometry=pol)
                            inventario.append(registro)
                            if motivo:
                                continue
                            win = Window((j-j0)*PIXELS,(i-i0)*PIXELS,PIXELS,PIXELS)
                            im = rv.read([1,2,3],window=win)
                            multi = mv.read(ordem,window=win)
                            if np.any(multi == 0) and ms.nodata == 0:
                                registro.update(motivo="sem_dados",area_valida_m2=float(
                                    np.count_nonzero((multi != 0).all(axis=0))*RES**2))
                                continue
                            sig = hashlib.sha256(im.tobytes()+multi.tobytes()).hexdigest()
                            if sig in hashes:
                                raise ValueError(f"Investigar imagem idêntica em {hashes[sig]} e {chave}")
                            registro["hash_pixels"] = sig
                            hashes[sig] = chave
                            ocupados.add(chave)
                            fila.append((registro,pool.submit(gravar_item,pasta,registro,trans,im,multi)))
                            if len(fila) >= 2*processos:
                                concluir()
                        if (i-i0)%5 == 0:
                            print(reg,i-i0+1,"/",i1-i0,"linhas. Aceitos acumulados",len(ocupados),flush=True)
                while fila:
                    concluir()
                exportar_inventario(gpd.GeoDataFrame(inventario,crs=EPSG),pasta,"parcial_"+reg)
    inv = gpd.GeoDataFrame(inventario,crs=EPSG)
    salvar_json(pasta/"conferencia_espacial.json",validar_grade(inv,grade,zona))
    exportar_inventario(inv,pasta,"grade")
    print(inv.groupby(["regiao","motivo"]).size())
    return inv


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("entrada", type=Path)
    cli.add_argument("saida", type=Path)
    cli.add_argument("--processos", type=int, default=4)
    args = cli.parse_args()
    executar(args.entrada, args.saida, args.processos)

