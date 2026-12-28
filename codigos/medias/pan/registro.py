"""Registro local das bandas PAN e MSS em relação ao recorte multiespectral ortorretificado.

Usa os RPC laterais fornecidos para cada recorte de origem. Os RPC embutidos
podem apontar para uma grade maior, anterior ao recorte do fornecedor.
As imagens da defesa só participam do registro geométrico. Os valores finais
vêm dos pixels PAN e MSS do produto L1, em uma reamostragem bilinear.
"""

from io import BytesIO
from pathlib import Path
from shutil import copyfileobj
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from hashlib import sha256
import cv2 as cv
import numpy as np
from rasterio.io import MemoryFile
from rasterio.transform import RPCTransformer
from rasterio.rpc import RPC
from rasterio.warp import transform

cv.setNumThreads(1)
cv.ipp.setUseIPP(False)


def decodificar_rpc(txt):
    d = {
        x.split(":")[0]: x.split(":")[1].strip().split()[0]
        for x in txt.splitlines()
        if ":" in x
    }
    for campo in ("LINE_NUM", "LINE_DEN", "SAMP_NUM", "SAMP_DEN"):
        k = campo + "_COEFF"
        d[k] = " ".join(d.pop(k + "_" + str(i)) for i in range(1, 21))
    return RPC.from_gdal(d)


def ler_produto(z, tipo):
    def unico(sufixo):
        arquivos = [
            n
            for n in z.namelist()
            if "_" + tipo + "_" in Path(n).name and n.lower().endswith(sufixo)
        ]
        if len(arquivos) != 1:
            raise ValueError(f"Produto {tipo} com {len(arquivos)} arquivos {sufixo}")
        # Limita a memória transitória ao descompactar os produtos L1.
        with z.open(arquivos[0]) as origem, BytesIO() as dados:
            copyfileobj(origem, dados, length=1024 * 1024)
            return dados.getvalue()

    xml = ET.fromstring(unico("_meta.xml"))
    meta = {e.tag: e.text for e in xml.findall(".//ProductInfo/*")}
    n, metodo = (1, "PAN") if tipo == "PAN" else (4, "B-G-R-NIR")
    if (
        meta["FUSMethod"] != metodo
        or int(meta["Bands"]) != n
        or meta["ProductLevel"] != "L1"
    ):
        raise ValueError("Tipo de produto inesperado")
    rpc = decodificar_rpc(unico("_rpc.txt").decode("utf-8-sig"))
    raw = unico(".tif")
    meta["sha256_tif"] = sha256(raw).hexdigest()
    with MemoryFile(raw) as mem, mem.open() as f:
        if f.count != n or set(f.dtypes) != {"uint16"}:
            raise ValueError("Tipo de dado ou número de bandas inesperado")
        img = f.read(1) if n == 1 else f.read([3, 2, 1, 4])
    return img, rpc, meta


# Pontos de projeção distribuídos no recorte e teste da aproximação afim.
XY = np.array([(x, y) for y in (0.0, 127.5, 255.0) for x in (0.0, 127.5, 255.0)])
ABC = np.c_[XY, np.ones(len(XY))]
INV = np.linalg.pinv(ABC)
UV = np.indices((256, 256), dtype=np.float32)[::-1].transpose(1, 2, 0).copy()
IDX = [(v, u) for v in range(0, 256, 32) for u in range(0, 256, 32)]
VALIDACAO = np.array([u % 64 == 0 and v % 64 == 0 for v, u in IDX])


def coordenadas(xmin, ymax):
    return transform(
        31982, 4326, xmin + (XY[:, 0] + 0.5) * 0.5, ymax - (XY[:, 1] + 0.5) * 0.5
    )


def projetar(t, ll, h):
    y, x = t.rowcol(*ll, zs=[h] * len(XY), op=lambda a: a)
    p = np.array([x, y]).T - 0.5
    A = INV @ p
    if np.max(np.abs(ABC @ A - p)) > 0.05:
        raise ValueError("Aproximação local do RPC inválida")
    return A.T.copy()


def detalhes(x):
    return cv.GaussianBlur(x, (3, 3), 0.65) - cv.GaussianBlur(x, (19, 19), 3)


def pico(R):
    _, v, _, (x, y) = cv.minMaxLoc(R)
    a, b = x, y
    if 0 < x < R.shape[1] - 1 and 0 < y < R.shape[0] - 1:

        def delta(l, p, r):
            return 0.5 * (r - l) / (2 * p - l - r + 1e-8)

        a += delta(*R[y, x - 1 : x + 2])
        b += delta(*R[y - 1 : y + 2, x])
    return np.array([a, b]), v


def penalidade():
    # Penaliza curvatura da malha e diferenças mistas, sem encolher o plano afim.
    I = np.eye(8)
    D = np.diff(I, n=2, axis=0)
    M = np.diff(I, axis=0)
    G = np.vstack([np.kron(I, D), np.kron(D, I), np.kron(M, M)])
    return 0.035 * (G.T @ G)


L = penalidade()


def regularizar(medidas, pesos):
    w = np.clip((pesos - 0.24) * 2, 0, 1)

    def ajuste(p):
        return np.linalg.solve(L + np.diag(p + 1e-6), p[:, None] * medidas)

    r = ajuste(w)
    for _ in range(2):
        erros = np.linalg.norm(medidas - r, axis=1)
        r = ajuste(w * np.minimum(1, 0.35 / (erros + 1e-6)) ** 2)
    return r


def deslocamento(x, y, margem, dir_altura):
    a = cv.resize(x, None, fx=0.5, fy=0.5, interpolation=cv.INTER_AREA)
    b = cv.resize(y, None, fx=0.5, fy=0.5, interpolation=cv.INTER_AREA)
    corr = cv.matchTemplate(a, b, cv.TM_CCOEFF_NORMED)
    # O erro da altura de projeção ocorre predominantemente na direção de
    # observação. Limita ambiguidades em áreas de baixa textura e em telhados.
    v, u = np.ogrid[: corr.shape[0], : corr.shape[1]]
    perp = abs((v * 2 - margem) * dir_altura[0] - (u * 2 - margem) * dir_altura[1])
    if np.linalg.norm(dir_altura) > 1e-6:
        corr[perp > 25] = -1
    corr[:7, :] = corr[-7:, :] = corr[:, :7] = corr[:, -7:] = -1
    pos, p = pico(corr)
    return np.rint(pos * 2).astype(int), p


def estimar_malha(x, y, pos):
    medidas = []
    escores = []
    for v, u in IDX:
        a, b = pos[0] + u - 12, pos[1] + v - 12
        r = cv.matchTemplate(
            x[b : b + 56, a : a + 56], y[v : v + 32, u : u + 32], cv.TM_CCOEFF_NORMED
        )
        d, s = pico(r)
        medidas.append(d - 12)
        escores.append(s)
    return np.array(medidas), np.array(escores)


def interpolar(malha):
    # Extrapolação linear de uma célula para cada lado do domínio.
    a = malha.reshape(8, 8, 2)
    a = np.concatenate([2 * a[:1] - a[1:2], a, 2 * a[-1:] - a[-2:-1]], axis=0)
    a = np.concatenate(
        [2 * a[:, :1] - a[:, 1:2], a, 2 * a[:, -1:] - a[:, -2:-1]], axis=1
    )
    return cv.resize(a.astype("f4"), (320, 320), interpolation=cv.INTER_CUBIC)[
        32:-32, 32:-32
    ]


class Cena:
    def __init__(self, arquivo):
        with ZipFile(arquivo) as z:
            self.pan, self.rpc_pan, self.meta_pan = ler_produto(z, "PAN")
            self.mss, self.rpc_mss, self.meta_mss = ler_produto(z, "MSS")
        self.id = self.meta_pan["SceneID"]
        if self.id != self.meta_mss["SceneID"]:
            raise ValueError("PAN e MSS de cenas diferentes")
        self.tpan = RPCTransformer(self.rpc_pan)
        self.tmss = RPCTransformer(self.rpc_mss)
        self.h = self.rpc_pan.height_off

    def fechar(self):
        self.tpan.close()
        self.tmss.close()

    def alinhar(self, xmin, ymax, referencia, margem=170):
        """Retorna PAN, MSS em ordem R,G,B,NIR e diagnóstico por recorte.

        A referência é a imagem em quatro bandas da grade original da defesa.
        Os deslocamentos são estimados sem rótulos e aplicados às duas fontes.
        """
        ll = coordenadas(xmin, ymax)
        H = projetar(self.tpan, ll, self.h)
        M = projetar(self.tmss, ll, self.h)
        J = H.copy()
        J[:, 2] -= H[:, :2] @ np.array([margem, margem])
        elevado = projetar(self.tpan, ll, self.h + 200)
        direcao = np.linalg.solve(H[:, :2], (elevado - H) @ [127.5, 127.5, 1])
        direcao /= max(np.linalg.norm(direcao), 1e-7)
        p = cv.warpAffine(
            self.pan,
            J,
            (256 + margem * 2,) * 2,
            flags=cv.INTER_LINEAR | cv.WARP_INVERSE_MAP,
        ).astype("f4")
        x = detalhes(p)
        alvo = np.mean(referencia, axis=0, dtype="f4")
        y = detalhes(alvo)
        pos, g0 = deslocamento(x, y, margem, direcao)
        d, s = estimar_malha(x, y, pos)
        if np.sum(s > 0.4) < 12:
            raise ValueError("Poucos blocos com correlação suficiente")
        er = np.linalg.norm(d - regularizar(d, np.where(VALIDACAO, 0, s)), axis=1)
        drift = regularizar(d, s)
        uv = interpolar(drift) + UV + (pos - margem).astype("f4")
        pp = cv.transform(uv, H)
        pm = cv.transform(uv, M)

        def coberta(mesh, shape):
            mn = np.array([mesh[:, :, i].min() for i in (0, 1)])
            mx = np.array([mesh[:, :, i].max() for i in (0, 1)])
            return np.all(mn >= 0) and np.all(mx <= np.array(shape[-2:][::-1]) - 1)

        if not coberta(pp, self.pan.shape) or not coberta(pm, self.mss.shape):
            raise ValueError("Recorte incompleto na cena")
        pan = cv.remap(self.pan, pp, None, interpolation=cv.INTER_LINEAR)
        mss = np.stack(
            [cv.remap(b, pm, None, interpolation=cv.INTER_LINEAR) for b in self.mss]
        )
        out = detalhes(pan.astype("f4"))
        dot = float(cv.matchTemplate(out, y, cv.TM_CCOEFF_NORMED)[0, 0])
        em = er[VALIDACAO]
        info = dict(
            cena=self.id,
            dx=float(pos[0] - margem),
            dy=float(pos[1] - margem),
            ncc_inicial=g0,
            ncc_pan=dot,
            blocos=int((s > 0.4).sum()),
            erro_med_px=float(np.median(em)),
            erro_p95_px=float(np.quantile(em, 0.95)),
        )
        return pan, mss, info
