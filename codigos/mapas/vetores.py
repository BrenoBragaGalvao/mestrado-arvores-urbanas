"""Reclassifica os segmentos e converte os vetores para coordenadas dos recortes."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
dados = Path(sys.argv[1])
import json

import numpy as np
import pandas as pd
import shapely as sh
import verificar as v
from shapely.geometry import mapping, shape

ts = [99, 871, 2345, 4252, 2238]
r = v.ler("referencias")
params = v.ler("parametros").query("k=='ET' and ndvi==1").params.item()
m = v.ajustar("ET", params, r[(r.uso == "T") & r.passa], v.ATRIBUTOS)
d = pd.read_parquet(
    dados / "out/segmentos.parquet", use_threads=False, filters=[("tile", "in", ts)]
).sort_values(["tile", "sid"])
ok = v.filtro(d, v.ler("percentis").query("regra==0.015").corte.item())
d["atual"] = np.where(ok, 1 + m.predict(d[v.ATRIBUTOS].to_numpy()), 0)
d["p_et"] = np.where(ok, m.predict_proba(d[v.ATRIBUTOS].to_numpy())[:, 1], np.nan)
d["cat"] = np.select(
    [d.atual != 2, d.h5 <= 0, d.dist_ate3 > 3, d.h5 <= 6, d.dist_ate3 == 0],
    [0, 5, 4, 3, 1],
    default=2,
)

mm = pd.read_csv(dados / "out/mapa.csv", float_precision="round_trip").set_index("tile")
for t in ts:
    q = d[d.tile == t].copy().reset_index(drop=True)
    x0, y0 = mm.loc[t, ["x_min", "y_max"]]
    assert np.array_equal(q.sid, q.index)
    p = [[] for _ in q.index]
    for sid, g in json.load(open(f"partes_{t}.json")):
        p[sid].append(shape(g))
    geom = sh.make_valid(np.array([sh.union_all(u) for u in p]))
    assert np.array_equal(sh.area(geom), q.pixels * 0.25)
    assert np.all(sh.is_valid(geom))
    assert sh.union_all(geom).area == 128 * 128
    print(
        t,
        "partes",
        [
            (j, len(q[q.cat == j]), int(sh.get_num_geometries(geom[q.cat == j]).sum()))
            for j in range(6)
        ],
    )
    q["x_utm"] = q.x
    q["y_utm"] = q.y
    q["x"] = q.x - x0
    q["y"] = y0 - q.y
    net = json.load(open(f"net_{t}.json"))
    selectbox = sh.box(0, 0, 128, 128)

    def local(p):
        return sh.transform(p, lambda a: (a - [x0, y0]) * [1, -1])

    ln = local(np.array([shape(a) for a in net["linhas"]]))
    po = local(np.array([shape(a) for a in net["postes"]]))
    sol = sh.STRtree(ln)
    dist = sh.distance(geom, ln[sol.nearest(geom)])
    np.testing.assert_allclose(np.where(dist > 3, np.inf, dist), q.dist_ate3, atol=1e-6)
    q["d_m"] = dist
    q["partes"] = sh.get_num_geometries(geom)
    cols = [
        "tile",
        "sid",
        "id",
        "reg",
        "pixels",
        "x",
        "y",
        "x_utm",
        "y_utm",
        "h0",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "dist_ate3",
        "d_m",
        "atual",
        "cat",
        "ndvi",
        "exg",
        "nir_g",
        "brilho",
        "bordas",
        "p_et",
        "partes",
        "N",
        "R",
        "G",
        "B",
    ]
    props = json.loads(q[cols].to_json(orient="records", double_precision=15))
    feats = [
        dict(type="Feature", id=int(q.id[k]), properties=props[k], geometry=mapping(o))
        for k, o in enumerate(geom)
    ]
    json.dump(
        dict(type="FeatureCollection", features=feats),
        open(f"geometrias_{t}.json", "w"),
    )
    rec = {}
    for key, val in [("linhas", ln), ("postes", po)]:
        rec[key] = [
            mapping(g) for g in sh.intersection(val, selectbox) if not g.is_empty
        ]
    json.dump(rec, open(f"rede_{t}.json", "w"))
