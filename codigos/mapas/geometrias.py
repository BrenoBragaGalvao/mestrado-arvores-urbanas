import csv
import json
import sys

from osgeo import gdal, ogr

ogr.UseExceptions()
gdal.UseExceptions()
rede_gpkg = sys.argv[1] if len(sys.argv) > 1 else "lomba_grande_novo_hamburgo.gpkg"
net = ogr.Open(rede_gpkg)
reg = net.GetLayerByName("linhas")
post = net.GetLayerByName("postes")
src = gdal.Open("rgb.vrt")
x, dx, _, y, _, dy = src.GetGeoTransform()
assert dx == 0.5 and dy == -0.5 and src.RasterXSize == 1024 and src.RasterYSize in (512, 768)
sul = y + src.RasterYSize * dy
gdata = {"left": x, "top": y, "lines": [], "poles": [], "polys": []}
reg.SetSpatialFilterRect(x - 3, sul - 3, x + 515, y + 3)
linelist = [f.GetGeometryRef().Clone() for f in reg]
gdata["lines"] = [json.loads(g.ExportToJson())["coordinates"] for g in linelist]
post.SetSpatialFilterRect(x, sul, x + 512, y)
gdata["poles"] = [
    json.loads(f.GetGeometryRef().ExportToJson())["coordinates"] for f in post
]
print("Rede", len(gdata["lines"]), "postes", len(gdata["poles"]))
data = {int(s["id"]): s for s in csv.DictReader(open("arv8.csv"))}
n = 0
for t in csv.DictReader(open("selecao.csv")):
    tile = int(t["tile"])
    img = gdal.Open(f"rotulos_qs_{tile}.tif")
    assert img.RasterXSize == 256 and img.RasterYSize == 256
    assert (
        abs(img.GetGeoTransform()[0] - float(t["x_min"])) < 1e-5
        and abs(img.GetGeoTransform()[3] - float(t["y_max"])) < 1e-5
    )
    v = ogr.GetDriverByName("Memory").CreateDataSource("")
    lyr = v.CreateLayer("polys", geom_type=ogr.wkbPolygon)
    lyr.CreateField(ogr.FieldDefn("sid", ogr.OFTInteger))
    gdal.Polygonize(img.GetRasterBand(1), None, lyr, 0, [])
    geoms = {}
    for f in lyr:
        key = tile * 10000 + f.GetField("sid")
        if key not in data:
            continue
        g = f.GetGeometryRef().Clone()
        if not g.IsValid():
            g = g.MakeValid()
        if key in geoms:
            g = geoms[key].Union(g)
        geoms[key] = g
    for k, g in geoms.items():
        s = data[k]
        assert abs(g.GetArea() - int(s["pixels"]) * 0.25) < 0.00001
        d = min(g.Distance(q) for q in linelist)
        n += 1
        rede = 1 if d == 0 else (2 if d <= 3 else 0)
        assert rede == int(s["rede"]), (k, rede, s["rede"])
        if not rede:
            continue
        assert abs(d - float(s["dist_ate3"])) < 1e-5
        h = float(s["h5"])
        r = dict(id=k, tile=tile, h=h, d=d, r=rede, geo=json.loads(g.ExportToJson()))
        gdata["polys"].append(r)
assert n == len(data)
print(n, "distâncias confirmadas")
json.dump(gdata, open("geom.json", "w"))
