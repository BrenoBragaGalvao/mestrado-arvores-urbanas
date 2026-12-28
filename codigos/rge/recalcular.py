"""Reconstrói os polígonos originais e mede independentemente os três cenários."""

from pathlib import Path
from types import SimpleNamespace
from concurrent.futures import ProcessPoolExecutor
import sys
import zipfile
import geopandas as gpd
import numpy as np
import pandas as pd
from rasterio.io import MemoryFile
import shapely
from rasterio.features import shapes
from shapely.geometry import shape

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tgdm"))
from tgdm import MODEL, tgdm

PASTA = Path(__file__).resolve().parents[2] / "dados"
LATERAL = 3.0
CAMPOS = ["brilho", "bordas", "ndvi", "nir_g", "exg"]


def poligonos(seg, trans):
    partes = [[] for _ in range(int(seg.max()) + 1)]
    for geo, si in shapes(seg, transform=trans):
        partes[int(si)].append(shape(geo))
    if any(not objetos for objetos in partes):
        raise ValueError("IDs de segmentação descontínuos")
    conjuntos = np.array([c[0] if len(c) == 1 else shapely.union_all(c) for c in partes], dtype=object)
    invalida = ~shapely.is_valid(conjuntos)
    if invalida.any():
        conjuntos[invalida] = shapely.make_valid(conjuntos[invalida])
    if shapely.is_empty(conjuntos).any() or not shapely.is_valid(conjuntos).all():
        raise ValueError("Polígono inválido")
    if not np.allclose(
        shapely.area(conjuntos), np.bincount(seg.ravel()) * abs(trans.determinant), rtol=0, atol=1e-5
    ):
        raise ValueError("A vetorização alterou a área")
    return conjuntos


def distancia_ate_rede(geoms, arvore):
    d = np.full(len(geoms), np.inf)
    pares, dist = arvore.query_nearest(
        geoms, return_distance=True, max_distance=LATERAL, all_matches=False
    )
    d[pares[0]] = dist
    if set(np.where(d == 0)[0]) != set(arvore.query(geoms, predicate="intersects")[0]):
        raise ValueError("Inconsistência da interseção em planta")
    return d


def classificar(tab):
    x = tab[CAMPOS[:3]].to_numpy(dtype=np.float32)
    ok = ((tab.ndvi >= MODEL["ndvi_min"]) & (tab.nir_g >= 0.80) & (tab.exg >= 0.50)).to_numpy()
    score = np.zeros(len(tab))

    def somar(arvore, no, ids):
        linha = arvore[no]
        if len(linha) == 1:
            score[ids] += linha[0]
            return
        j, limite, esq, dir_ = linha
        lado = x[ids, j].astype(float) <= limite
        somar(arvore, esq, ids[lado])
        somar(arvore, dir_, ids[~lado])

    ids = np.flatnonzero(ok)
    for arvore in MODEL["trees"]:
        somar(arvore, 0, ids)
    score /= len(MODEL["trees"])
    for i in range(0, len(tab), 499):
        v = tgdm(*(tab[k].iat[i] for k in CAMPOS))
        assert (v is None and not ok[i]) or (ok[i] and v == score[i])
    return np.where(ok, 1 + (score > 0.5), 0).astype("uint8")


def lote(args):
    caminho, grupo, dir_antigo, dir_novo = args
    nome = grupo[0].regiao + ".gpkg"
    anterior = gpd.read_file(dir_antigo / nome, layer="linhas")
    completo = gpd.read_file(dir_novo / nome, layer="linhas")
    igual = completo.loc[completo.TIP_INST.ne("RD_AER_RUR")]
    redes = [shapely.STRtree(z.geometry.to_numpy()) for z in (anterior, igual, completo)]
    saidas = []
    with zipfile.ZipFile(caminho) as arquivo:
        for row in grupo:
            with MemoryFile(arquivo.read(f"rotulos_qs/{row.id_recorte}.tif")) as buf, buf.open() as src:
                assert src.shape == (256, 256) and src.crs.to_epsg() == row.epsg == 31982
                np.testing.assert_allclose(
                    tuple(src.bounds), [row.x_min, row.y_min, row.x_max, row.y_max], rtol=0, atol=1e-7
                )
                seg, tr = src.read(1), src.transform
            g = poligonos(seg, tr)
            assert len(g) == row.segmentos
            ds = [distancia_ate_rede(g, arv) for arv in redes]
            np.testing.assert_allclose(ds[0], ds[1], atol=1e-7, rtol=0)
            assert np.all(ds[2] <= ds[1] + 1e-7)
            saidas.append((row.tile, np.bincount(seg.ravel()), *ds))
    return saidas


def medir_todos(entrada, orig, redes, destino, processos):
    if not __debug__:
        raise RuntimeError("Execute sem a opção -O para manter as verificações.")
    with zipfile.ZipFile(entrada / "Dados_espaciais_R256.zip") as ar:
        mapa = pd.read_csv(ar.open("out/mapa.csv"))
        col = ["tile", "sid", "id", "reg", "pixels", "h5", "dist_ate3", *CAMPOS]
        tab = pd.read_parquet(ar.open("out/segmentos.parquet"), columns=col)
    tab.sort_values(["tile", "sid"], inplace=True, ignore_index=True)
    assert len(mapa) == mapa.tile.nunique() == 5698 and len(tab) == 1179357
    tab["cl"] = classificar(tab)
    blocos = []
    for arquivo, grupo in mapa.groupby("arquivo", sort=False):
        linhas = grupo.to_dict("records")
        for i in range(0, len(linhas), 65):
            blocos.append(
                (
                    entrada / Path(arquivo).name,
                    [SimpleNamespace(**j) for j in linhas[i : i + 65]],
                    orig,
                    redes,
                )
            )
    todas = {}
    with ProcessPoolExecutor(max_workers=processos) as pool:
        for n, bloco in enumerate(pool.map(lote, blocos)):
            for tile, *valores in bloco:
                assert tile not in todas
                todas[tile] = valores
            if n % 10 == 0:
                print(len(todas), "recortes medidos", flush=True)
    assert len(todas) == len(mapa)
    for tile, fatia in tab.groupby("tile", sort=False):
        np.testing.assert_array_equal(fatia.sid, np.arange(len(fatia)))
        np.testing.assert_array_equal(fatia.pixels, todas[tile][0])
    for i, campo in enumerate(["antes", "rotulos", "aerea"], start=1):
        d = np.concatenate([todas[t][i] for t in sorted(todas)])
        tab["d_" + campo] = d
        apto = (tab.cl == 2) & (tab.h5 > 6)
        tab["p_" + campo] = np.select([apto & (d == 0), apto & (d > 0) & (d <= 3)], [1, 2], 0).astype(
            "uint8"
        )
    destino.mkdir(exist_ok=True, parents=True)
    tab.drop(columns=CAMPOS).to_parquet(destino / "medicoes.parquet", index=False)
    np.testing.assert_allclose(tab.d_antes, tab.dist_ate3, atol=1e-6, rtol=0)
    np.testing.assert_array_equal(tab.p_antes, tab.p_rotulos)
    conf = pd.DataFrame(
        dict(
            tile=tab.tile,
            seg=1,
            cand=tab.cl > 0,
            g=tab.cl == 1,
            a=tab.cl == 2,
            alta=apto,
            inter=tab.p_aerea == 1,
            lat=tab.p_aerea == 2,
        )
    )
    conf = conf.groupby("tile").sum()
    publicado = pd.read_csv(PASTA / "recortes.csv").set_index("tile")
    for c in conf:
        np.testing.assert_array_equal(conf[c], publicado.loc[conf.index, c], err_msg=c)
    print("Conferidos", len(conf), "recortes e", len(tab), "segmentos.")
