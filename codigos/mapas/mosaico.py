"""Refaz o mosaico de Lomba Grande e verifica os exemplos dos slides 55 e 58."""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pymupdf

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
MODELO = AQUI.parent / "tgdm"
REDE = "lomba_grande_novo_hamburgo.gpkg"
HASH_REDE = "553d039595fb49d0612f414836a21524a58e2de81d7546e7932f2c5e5369c5dd"
COLUNAS = [
    "id",
    "tile",
    "sid",
    "reg",
    "brilho",
    "bordas",
    "ndvi",
    "nir_g",
    "exg",
    "h5",
    "dist_ate3",
    "rede",
    "pixels",
    "x",
    "y",
]


def selecionar(dados):
    """Duas linhas e quatro colunas na grade original da matriz privada."""
    row, col = 500, 104
    g = pd.read_csv(dados / "out/mapa.csv")
    sel = (
        g[
            (g.linha.between(row, row + 1))
            & (g.coluna.between(col, col + 3))
            & (g.reg == 2)
        ]
        .copy()
        .sort_values(["linha", "coluna"])
    )
    assert len(sel) == 8 and all(sel.pixels_lado == 256) and all(sel.resolucao_m == 0.5)
    assert sel.tile.tolist() == [2236, 2237, 2238, 2239, 2289, 2290, 2291, 2292]
    return sel


def classificar(dados, sel):
    """Calcula o TGDM nos recortes selecionados e nos controles do teste externo."""
    prev = pd.read_csv(MODELO / "resultado_443.csv")
    matriz = pq.ParquetFile(dados / "out/segmentos.parquet")
    blocos = []
    for lote in matriz.iter_batches(32768, columns=COLUNAS, use_threads=False):
        tab = lote.to_pandas(use_threads=False)
        blocos.append(tab[tab.tile.isin(sel.tile) | tab.id.isin(prev.id)].copy())
    s = pd.concat(blocos, ignore_index=True)
    model = json.loads((MODELO / "extra_trees.json").read_text(encoding="utf-8"))
    d = s[(s.ndvi >= model["ndvi_min"]) & (s.nir_g >= 0.8) & (s.exg >= 0.5)].copy()
    X = d[["brilho", "bordas", "ndvi"]].values.astype("float32").T.copy()
    p = np.zeros(len(d))
    for tree in model["trees"]:
        a = np.zeros((len(tree), 5))
        for k, node in enumerate(tree):
            if len(node) == 1:
                a[k] = [0, 0, k, k, node[0]]
            else:
                a[k, :4] = node
        feature, t, l, r, val = a.T
        feature = feature.astype(int)
        l = l.astype(int)
        r = r.astype(int)
        j = np.zeros(len(d), np.int32)
        rows = np.arange(len(d))
        while True:
            j2 = np.where(X[feature[j], rows] <= t[j], l[j], r[j])
            if np.array_equal(j2, j):
                break
            j = j2
        p += val[j]
    d["score"] = p / len(model["trees"])
    d["arv"] = d.score > 0.5
    val = prev.merge(d, on=["id", "tile", "sid"], validate="one_to_one")
    assert len(val) == len(prev) == 443 and (val.arv == (val.classe == "arvore")).all()
    np.testing.assert_allclose(val.score, val.tgdm, rtol=0, atol=1e-12)
    print(
        "Teste externo, 443 classes confirmadas. Maior diferença de escore",
        abs(val.score - val.tgdm).max(),
        flush=True,
    )
    arv = d[d.arv & d.tile.isin(sel.tile)].copy()
    oficiais = pd.read_csv(RAIZ / "dados/recortes.csv").set_index("tile")
    totais = arv.groupby("tile").size().reindex(sel.tile, fill_value=0)
    np.testing.assert_array_equal(totais, oficiais.loc[sel.tile, "a"])
    return arv


def conferir_2238(arv):
    """A identificação dos dois segmentos consta na documentação histórica da figura."""
    ex = arv[arv.tile == 2238].set_index("sid")
    np.testing.assert_array_equal(ex.loc[[135, 116], ["h5", "rede"]], [[6, 1], [16, 2]])
    np.testing.assert_allclose(
        ex.loc[[135, 116], "dist_ate3"], [0, 1.89], rtol=0, atol=0.005
    )
    pri = ex[ex.h5.gt(6) & ex.dist_ate3.between(0, 3)]
    assert pri.rede.value_counts().to_dict() == {1: 12, 2: 5}
    print(
        "Slide 55, recorte 2238. A (135) e B (116) confirmados. Só B entra na triagem entre os dois.",
        flush=True,
    )


def insumos(tmp, dados, sel, arv, novos=False):
    arv.to_csv(tmp / "arv8.csv", index=False)
    sel.to_csv(tmp / "selecao.csv", index=False)
    if novos:
        for t in sel.itertuples():
            for k in ("rgb", "rotulos_qs"):
                origem = dados / "recortes" / k / (t.id_recorte + ".tif")
                shutil.copyfile(origem, tmp / f"{k}_{t.tile}.tif")
        shutil.copyfile(dados / "redes" / REDE, tmp / REDE)
        return
    with ZipFile(dados / "Recortes_256_Lomba_Grande_1.zip") as z:
        for t in sel.itertuples():
            for k in ["rgb", "rotulos_qs"]:
                f = k + "/" + t.id_recorte + ".tif"
                (tmp / f"{k}_{t.tile}.tif").write_bytes(z.read(f))
    with ZipFile(dados / "Experimentos_R256.zip") as z:
        gpkg = z.read("auditoria_rge/resultados/redes/" + REDE)
    assert hashlib.sha256(gpkg).hexdigest() == HASH_REDE, (
        "Rede diferente daquela usada no mapa"
    )
    (tmp / REDE).write_bytes(gpkg)


def conferir_pdf(pdf):
    """Compara o desenho e a rasterização, sem depender do horário de gravação."""
    with (
        pymupdf.open(pdf) as novo,
        pymupdf.open(RAIZ / "defesa/mosaico2238.pdf") as ref,
    ):
        assert len(novo) == len(ref) == 1
        a, b = novo[0], ref[0]
        assert a.rect == b.rect
        assert a.get_pixmap().samples == b.get_pixmap().samples, (
            "Imagem diferente do mapa da defesa"
        )
        assert a.read_contents() == b.read_contents(), (
            "Desenho vetorial diferente do mapa da defesa"
        )
        print(
            "Slide 58, comandos da página e todos os pixels em 1024 × 512 conferidos."
        )


def executar():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "dados", type=Path, help="Diretório privado dos dois ZIPs e de out/"
    )
    cli.add_argument("saida", type=Path, help="Novo PDF fora do repositório")
    cli.add_argument(
        "--fonte", required=True, type=Path, help="Arquivo LiberationSans-Bold.ttf"
    )
    cli.add_argument(
        "--python-gdal",
        type=Path,
        default=Path(sys.executable),
        help="Python com osgeo instalado",
    )
    cli.add_argument("--novos", action="store_true", help="Usar a saída de desde_imagens.py")
    args = cli.parse_args()
    if not __debug__ or sys.flags.optimize:
        cli.error("Execute sem otimizar para manter as verificações.")
    saida = args.saida.resolve()
    if saida.exists() or saida.is_relative_to(RAIZ) or saida.suffix.lower() != ".pdf":
        cli.error("Informe um novo arquivo PDF fora do repositório.")
    sel = selecionar(args.dados)
    arv = classificar(args.dados, sel)
    assert len(arv) == 873
    conferir_2238(arv)
    with TemporaryDirectory() as pasta:
        tmp = Path(pasta)
        insumos(tmp, args.dados, sel, arv, args.novos)
        subprocess.run(
            [
                "gdalbuildvrt",
                "-q",
                "rgb.vrt",
                *[f"rgb_{tile}.tif" for tile in sel.tile],
            ],
            cwd=tmp,
            check=True,
        )
        subprocess.run(
            ["gdal_translate", "-q", "-of", "PNG", "rgb.vrt", "basecarto.png"],
            cwd=tmp,
            check=True,
        )
        subprocess.run(
            [args.python_gdal.resolve(), AQUI / "geometrias.py"], cwd=tmp, check=True
        )
        subprocess.run(
            [sys.executable, AQUI / "cartografia.py", args.fonte.resolve(strict=True)],
            cwd=tmp,
            check=True,
        )
        pdf = tmp / "mosaico2238.pdf"
        conferir_pdf(pdf)
        with pdf.open("rb") as f, saida.open("xb") as saida_pdf:
            shutil.copyfileobj(f, saida_pdf)


if __name__ == "__main__":
    executar()
