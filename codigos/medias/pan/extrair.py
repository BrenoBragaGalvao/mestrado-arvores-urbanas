"""Extrai atributos TGDI com os pares PAN e MSS nativos da órbita Jilin-1."""

from pathlib import Path
import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import argparse, io
from hashlib import file_digest, sha256
from zipfile import ZipFile
from contextlib import ExitStack
import pandas as pd
import numpy as np
from rasterio.io import MemoryFile
import cv2 as cv
from registro import Cena, coordenadas, projetar

BASE = Path(__file__).resolve().parents[3]
REGIOES = {"PMSR2": [0, 1], "PMSR3": [2], "PMSL3": [3]}
# Impressões dos quatro ZIPs de origem, conforme dados/produtos.sha256.
PRODUTOS = {
    "PMSR2": {"30f4706dd0c0d32092ab014fc8bf92b0b7b98f567c036e80ecf8624735feb423"},
    "PMSR3": {"26fda3b8378c94796784594ed4e33ebfc85a9c04a66e18f0751d6e5465d389d2",
               "4295f8865328ecbf486811fae5eb121f11df5b147c8b74a00c112f4e039490d5"},
    "PMSL3": {"a19bcbe6f1ebe1f29a4ca741c46eebf78ca1f31efe098e73a4cd2aabfd46c5b8"},
}


def validar_saida(destino):
    if not __debug__:
        raise RuntimeError("Execute sem -O para manter as verificações")
    if destino.resolve().is_relative_to(BASE) or destino.exists() or destino.is_symlink():
        raise ValueError("Use uma saída nova fora do projeto")


def produtos(fontes, sensores):
    selecionados = {}
    for sensor in sensores:
        arquivos = sorted(fontes.glob(f"JL1KF01B_{sensor}_*.zip"))
        hashes = set()
        for caminho in arquivos:
            with caminho.open("rb") as arq:
                hashes.add(file_digest(arq, "sha256").hexdigest())
        if hashes != PRODUTOS[sensor] or len(arquivos) != len(hashes):
            raise ValueError(f"Faltam produtos originais de {sensor}, ou os arquivos divergem")
        selecionados[sensor] = arquivos
    return selecionados


def mapa(raiz, novos):
    if novos:
        return pd.read_csv(raiz / "out/mapa.csv", float_precision="round_trip").sort_values("tile")
    with ZipFile(raiz / "Dados_espaciais_R256.zip") as z:
        return pd.read_csv(z.open("out/mapa.csv"), float_precision="round_trip").sort_values("tile")


def fonte_recorte(raiz, row, novos, pilha, abertos):
    if novos:
        return raiz / "recortes"
    nome = Path(row.arquivo).name
    if nome not in abertos:
        abertos[nome] = pilha.enter_context(ZipFile(raiz / nome))
    return abertos[nome]


def ler(z, tipo, row):
    nome = f"{tipo}/{row.id_recorte}.tif"
    dados = (z / nome).read_bytes() if isinstance(z, Path) else z.read(nome)
    with MemoryFile(dados) as m, m.open() as f:
        if f.crs.to_epsg() != 31982 or f.shape != (256, 256):
            raise ValueError("Grade diferente da defesa")
        np.testing.assert_allclose(
            tuple(f.transform)[:6],
            (0.5, 0, row.x_min, 0, -0.5, row.y_max),
            rtol=0,
            atol=1e-7,
        )
        if tipo == "imagens" and f.descriptions != ("R", "G", "B", "NIR"):
            raise ValueError("Canais da referência espacial inesperados")
        return f.read()


def canny(pan):
    """Gradientes Sobel de 16 bits preservam os DN da PAN de 12 bits."""
    if pan.dtype != np.uint16 or pan.ndim != 2 or pan.max() > 4095:
        raise ValueError("Requer PAN de 12 bits em uint16")
    dx, dy = [
        cv.Sobel(pan, cv.CV_16S, i, j, ksize=3, borderType=cv.BORDER_REPLICATE)
        for i, j in ((1, 0), (0, 1))
    ]
    return cv.Canny(dx, dy, 0, 0, L2gradient=False) > 0


def atributos(ms, pan, sid):
    n = np.bincount(sid.ravel())
    if not n.min() or n.sum() != 65536:
        raise ValueError("Inconsistência nos segmentos")

    def media(a):
        return np.bincount(sid.ravel(), weights=a.ravel()) / n

    r, g, b, nir = ms.astype("f8")

    def razao(x, y):
        return media(np.divide(x - y, x + y, out=np.zeros_like(x), where=x + y > 0))

    dn = np.array(list(map(media, [r, g, b, nir, pan])))
    ce = media(canny(pan))
    brilho = dn.mean(axis=0)
    indice = np.full_like(brilho, np.nan)
    ok = ce > 0
    indice[ok] = -np.log10(ce[ok]) * brilho[ok]
    return dict(
        pixels=n,
        R=dn[0],
        G=dn[1],
        B=dn[2],
        N=dn[3],
        PAN=dn[4],
        brilho5=brilho,
        amplitude=np.ptp(dn, axis=0),
        ndvi_q=razao(nir, r),
        ndwi=razao(g, nir),
        canny_pan=ce,
        tgdi=indice,
    )


def registrar(row, ref, cenas):
    respostas = []
    erros = []
    for c in cenas:
        if len(cenas) > 1:
            H = projetar(c.tpan, coordenadas(row.x_min, row.y_max), c.h)
            x, y = H @ [127.5, 127.5, 1]
            if x < -60 or y < -60 or x > c.pan.shape[1] + 60 or y > c.pan.shape[0] + 60:
                continue
        try:
            p, m, q = c.alinhar(row.x_min, row.y_max, ref)
            a = m.astype("f4").mean(axis=0)
            b = cv.GaussianBlur(ref.astype("f4").mean(axis=0), (11, 11), 1.75)
            q["ncc_mss"] = float(cv.matchTemplate(a, b, cv.TM_CCOEFF_NORMED)[0, 0])
            q["zeros_pan"] = int((p == 0).sum())
            q["zeros_mss"] = int((m == 0).sum())
            respostas.append((p, m, q))
        except ValueError as e:
            erros.append(str(e))
    if not respostas:
        raise ValueError(", ".join(erros) or "Nenhuma cena elegível")
    return max(respostas, key=lambda t: t[2]["ncc_pan"])


def processar(lotes, fontes, saida, todos=False, sensores=tuple(REGIOES), novos=False):
    validar_saida(saida)
    arquivos = produtos(fontes, sensores)
    saida.mkdir(parents=True)
    refs = pd.read_csv(BASE / "dados/referencias.csv", float_precision="round_trip")
    tab = mapa(lotes, novos)
    if not todos:
        tab = tab[tab.tile.isin(refs.tile)]
    assert len(tab) == (5698 if todos else 413) and tab.tile.is_unique
    regioes = [i for s in arquivos for i in REGIOES[s]]
    tab = tab[tab.reg.isin(regioes)]
    refs = refs[refs.reg.isin(regioes)]
    if set(arquivos) != set(REGIOES):
        print("Extração parcial", len(tab), "recortes e", len(refs), "referências")
    problemas = []
    qualidade = []
    partes = []
    hist = []
    for sensor, regs in REGIOES.items():
        if sensor not in arquivos:
            continue
        cenas = [Cena(f) for f in arquivos[sensor]]
        with ExitStack() as stack:
            arqs = {}
            for c in cenas:
                stack.callback(c.fechar)
                for meta in [c.meta_pan, c.meta_mss]:
                    assert int(meta["DataBits"]) == 12
                    hist.append(
                        {
                            k: meta[k]
                            for k in [
                                "SceneID",
                                "ProductID",
                                "OrbitID",
                                "CenterTime",
                                "Bands",
                                "FUSMethod",
                                "DataBits",
                                "ImageRowGSD",
                                "ImageColumnGSD",
                                "sha256_tif",
                            ]
                        }
                    )
            for row in tab[tab.reg.isin(regs)].itertuples():
                z = fonte_recorte(lotes, row, novos, stack, arqs)
                ref = ler(z, "imagens", row)
                sid = ler(z, "rotulos_qs", row)[0]
                if (
                    sha256(ler(z, "rgb", row).tobytes() + ref.tobytes()).hexdigest()
                    != row.hash_pixels
                ):
                    raise ValueError("Pixels diferentes")
                try:
                    pan, mss, qual = registrar(row, ref, cenas)
                except ValueError as e:
                    problemas.append((row.tile, str(e)))
                    print("Falha", row.tile, e, flush=True)
                    continue
                if qual["ncc_pan"] < 0.8 or qual["ncc_mss"] < 0.6:
                    print("Checar", row.tile, qual, flush=True)
                qualidade.append(dict(tile=row.tile, reg=row.reg, **qual))
                dados = atributos(mss, pan, sid)
                assert len(dados["pixels"]) == row.segmentos
                partes.append(
                    dict(id=row.tile * 10000 + np.arange(row.segmentos), **dados)
                )
                if len(qualidade) % 100 == 0:
                    print(len(qualidade), row.tile, flush=True)
        del cenas, c
        pd.DataFrame(qualidade).to_csv(saida / "registro.csv", index=False)
    pd.DataFrame(hist).to_csv(saida / "cenas.csv", index=False)
    x = pd.DataFrame({k: np.concatenate([d[k] for d in partes]) for k in partes[0]})
    if problemas:
        x.to_parquet(saida / "parcial.parquet")
        raise ValueError(f"{len(problemas)} falhas de registro")
    # Ler os segmentos depois de liberar a memória das imagens nativas.
    campos = ["id", "tile", "sid", "reg", "pixels", "ndvi", "brilho", "bordas", "exg", "nir_g"]
    if novos:
        orig = pd.read_parquet(lotes / "out/segmentos.parquet", columns=campos)
    else:
        with ZipFile(lotes / "Dados_espaciais_R256.zip") as z:
            orig = pd.read_parquet(io.BytesIO(z.read("out/segmentos.parquet")), columns=campos)
    ver = (
        orig[orig.tile.isin(tab.tile)]
        .sort_values(["tile", "sid"])
        .reset_index(drop=True)
    )
    np.testing.assert_array_equal(ver.id, x.id)
    np.testing.assert_array_equal(ver.pixels, x.pixels)
    sub = x.set_index("id").loc[refs.id].reset_index()
    # Preserva o SHA-256 usado por reproduzir.py também em sistemas com CRLF.
    sub.to_csv(saida / "atributos.csv", index=False, lineterminator="\n")
    print("Sem bordas nas referências", sub.canny_pan.eq(0).sum())
    if todos:
        for k in ["tile", "sid", "reg", "ndvi", "brilho", "bordas", "exg", "nir_g"]:
            x[k] = ver[k]
        x.to_parquet(saida / "todos.parquet", index=False, compression="zstd")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lotes", type=Path)
    parser.add_argument("fontes", type=Path)
    parser.add_argument("--saida", type=Path, required=True, help="Nova pasta fora do projeto")
    parser.add_argument("--todos", action="store_true")
    parser.add_argument("--sensores", nargs="+", choices=REGIOES, default=list(REGIOES))
    parser.add_argument("--novos", action="store_true", help="Usar a saída de desde_imagens.py")
    args = parser.parse_args()
    processar(args.lotes, args.fontes, args.saida, args.todos, args.sensores, args.novos)
