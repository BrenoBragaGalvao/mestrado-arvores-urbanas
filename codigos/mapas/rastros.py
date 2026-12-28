"""Extrai os quatro recortes de integração e o exemplo de Lomba Grande."""

import csv
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
from osgeo import gdal, ogr

gdal.UseExceptions()
ogr.UseExceptions()
dados = Path(sys.argv[1])
novos = "--novos" in sys.argv[2:]
redes = dados / ("redes" if novos else "prev/out/rede")
for r in csv.DictReader(open(dados / "out/mapa.csv")):
    t = int(r["tile"])
    if t not in (99, 871, 2345, 4252, 2238):
        continue
    if novos:
        for layer in ("rgb", "rotulos_qs"):
            origem = dados / "recortes" / layer / (r["id_recorte"] + ".tif")
            Path(f"{layer}_{t}.tif").write_bytes(origem.read_bytes())
    else:
        with zipfile.ZipFile(dados / Path(r["arquivo"]).name) as ar:
            for layer in ("rgb", "rotulos_qs"):
                Path(f"{layer}_{t}.tif").write_bytes(ar.read(layer + "/" + r["id_recorte"] + ".tif"))
    imagem = gdal.Open(f"rgb_{t}.tif")
    np.save(f"rgb_{t}.npy", imagem.ReadAsArray())
    src = gdal.Open(f"rotulos_qs_{t}.tif")
    x0 = float(r["x_min"])
    y0 = float(r["y_max"])
    assert src.GetSpatialRef().GetAuthorityCode(None) == "31982"
    np.testing.assert_allclose(
        src.GetGeoTransform(), [x0, 0.5, 0, y0, 0, -0.5], atol=1e-6, rtol=0
    )
    arr = src.ReadAsArray()
    assert arr.shape == (256, 256)
    poly = gdal.GetDriverByName("MEM").Create("", 256, 256, 1, gdal.GDT_UInt16)
    poly.SetGeoTransform([0, 0.5, 0, 0, 0, 0.5])
    band = poly.GetRasterBand(1)
    band.WriteArray(arr)
    dr = ogr.GetDriverByName("Memory")
    dst = dr.CreateDataSource("")
    layer = dst.CreateLayer("segmentos", geom_type=ogr.wkbPolygon)
    layer.CreateField(ogr.FieldDefn("sid", ogr.OFTInteger))
    gdal.Polygonize(band, None, layer, 0, [])
    features = [
        (f.GetField("sid"), json.loads(f.GetGeometryRef().ExportToJson()))
        for f in layer
    ]
    with open(f"partes_{t}.json", "w") as f:
        json.dump(features, f)
    print(t, len(features))
    net = ogr.Open(str(redes / (r["regiao"] + ".gpkg")), 0)
    subset = {}
    for key in ["linhas", "postes"]:
        l = net.GetLayerByName(key)
        assert l.GetSpatialRef().GetAuthorityCode(None) == "31982"
        l.SetSpatialFilterRect(x0 - 250, y0 - 378, x0 + 378, y0 + 250)
        subset[key] = [json.loads(f.GetGeometryRef().ExportToJson()) for f in l]
    with open(f"net_{t}.json", "w") as f:
        json.dump(subset, f)
