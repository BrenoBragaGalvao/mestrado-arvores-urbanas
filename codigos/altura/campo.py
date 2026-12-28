"""Confere as dez árvores dos slides 28, 29, 51 e 52. Ver README.md."""

import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd


PASTA = Path(__file__).resolve().parent
BASE = "PROPOSTA2_RESULTADOS_20261128/"
MEDIDAS = "fontes/alturas_10_can_chmv2_eth_manual.csv"
RASTER = "fontes/CHMv2_CANDANGA_RECONSULTA_NATIVA.tif"
TABELA = "entregas/TABELA_10_ARVORES_CHMV2_MAX5M_CAMPO.csv"
REFERENCIAS = {
    MEDIDAS: "5db7aba2308d22b2b00c62a248033b0138b898d78b292d70ce279531c5760cea",
    RASTER: "19cc2828124f9b678beee9a25b7b72cd31b2596620c3c63dff290317309c9050",
    TABELA: "72f28a02bae76fe767796ea549d8eff1f6a544b156c72e4361e4c451da2e87a3",
}


def met(y, p):
    """Métricas recuperadas de comum.py. O erro tem sinal mapa menos campo."""
    y = np.asarray(y, float)
    p = np.asarray(p, float)
    m = np.isfinite(y) & np.isfinite(p)
    e = p[m] - y[m]
    if not len(e):
        return {"n": 0, "MAE_m": None, "RMSE_m": None, "vies_m": None, "mediana_erro_absoluto_m": None}
    return {
        "n": int(len(e)),
        "MAE_m": float(np.mean(abs(e))),
        "RMSE_m": float(np.sqrt(np.mean(e * e))),
        "vies_m": float(np.mean(e)),
        "mediana_erro_absoluto_m": float(np.median(abs(e))),
        "max_erro_absoluto_m": float(np.max(abs(e))),
    }


def no_ponto(ds, pontos):
    """Reconsulta nativa recuperada de auditar_grades.py."""
    from pyproj import Transformer
    from rasterio.windows import Window

    transformar = Transformer.from_crs(4326, ds.crs, always_xy=True)
    valores = []
    for ponto in pontos.itertuples():
        xx, yy = transformar.transform(ponto.longitude, ponto.latitude)
        rr, cc = ds.index(xx, yy)
        a = ds.read(1, window=Window(cc, rr, 1, 1), masked=True)
        valores.append(float(a[0, 0]) if not np.ma.getmaskarray(a)[0, 0] else np.nan)
    return np.array(valores)


def max_radius(ds, points_xy, metric_crs, radius=5.0):
    """Núcleo de extrair_maximo_raio5m.py para o único lote de dez árvores."""
    from pyproj import Transformer
    from rasterio.transform import rowcol

    if ds.transform.b != 0 or ds.transform.d != 0:
        raise ValueError("A consulta requer o raster nativo sem rotação.")
    a = ds.read(1, masked=True)
    validmask = ~np.ma.getmaskarray(a)
    to_native = Transformer.from_crs(metric_crs, ds.crs, always_xy=True)
    to_metric = Transformer.from_crs(ds.crs, metric_crs, always_xy=True)
    xx, yy = to_native.transform(points_xy[:, 0], points_xy[:, 1])
    r, c = rowcol(ds.transform, xx, yy)

    # Janela da rotina original para o raster arquivado de aproximadamente 1 m.
    offsets = np.array([(i, j) for i in range(-8, 9) for j in range(-8, 9)], dtype=int)
    rr = np.asarray(r)[:, None] + offsets[None, :, 0]
    cc = np.asarray(c)[:, None] + offsets[None, :, 1]
    inside = (rr >= 0) & (rr < ds.height) & (cc >= 0) & (cc < ds.width)
    ir = np.clip(rr, 0, ds.height - 1)
    ic = np.clip(cc, 0, ds.width - 1)
    nx = ds.transform.c + (cc + 0.5) * ds.transform.a
    ny = ds.transform.f + (rr + 0.5) * ds.transform.e
    mx, my = to_metric.transform(nx.ravel(), ny.ravel())
    mx = np.asarray(mx).reshape(rr.shape)
    my = np.asarray(my).reshape(rr.shape)
    dist2 = (mx - points_xy[:, 0, None]) ** 2 + (my - points_xy[:, 1, None]) ** 2
    ok = inside & validmask[ir, ic] & (dist2 <= radius * radius + 1e-9)
    vv = np.where(ok, a.data[ir, ic] * ds.scales[0] + ds.offsets[0], -np.inf)
    maximum = vv.max(axis=1)
    if not np.isfinite(maximum).all():
        raise ValueError("Faltou uma estimativa de altura nas dez árvores.")
    tie = np.where(ok & (vv == maximum[:, None]), dist2, np.inf)
    chosen = tie.argmin(axis=1)
    distance = np.sqrt(dist2[np.arange(len(chosen)), chosen])
    return maximum, distance, ok.sum(axis=1)


def conferir_raster(pacote, dados):
    """Lê somente os arquivos privados necessários, em memória."""
    from pyproj import Transformer
    from rasterio.io import MemoryFile

    with ZipFile(pacote) as arquivo:
        bruto = {nome: arquivo.read(BASE + nome) for nome in REFERENCIAS}
    for nome, referencia in REFERENCIAS.items():
        if sha256(bruto[nome]).hexdigest() != referencia:
            raise ValueError(f"Versão inesperada de {nome}.")

    pontos = pd.read_csv(
        BytesIO(bruto[MEDIDAS]), sep=";", encoding="utf-8-sig", dtype={"manual_informado_m": str}
    ).set_index("arvore")
    referencia = pd.read_csv(BytesIO(bruto[TABELA]), sep=";", index_col="arvore")
    campo = pontos.manual_informado_m.str.replace(",", ".", regex=False).astype(float)
    np.testing.assert_array_equal(pontos.index, dados.index)
    np.testing.assert_array_equal(referencia.index, dados.index)
    np.testing.assert_array_equal(campo, dados.manual_informado_m)
    np.testing.assert_array_equal(campo, referencia.campo_HeightCzech_m)
    xy = np.array(Transformer.from_crs(4326, 31983, always_xy=True).transform(
        pontos.longitude, pontos.latitude
    )).T

    with MemoryFile(bruto[RASTER]) as memoria, memoria.open() as ds:
        np.testing.assert_array_equal(no_ponto(ds, pontos), dados.r0)
        for raio in range(1, 6):
            alturas, distancias, contagens = max_radius(ds, xy, 31983, raio)
            np.testing.assert_array_equal(alturas, dados[f"r{raio}"], err_msg=f"Raio de {raio} m")

    np.testing.assert_array_equal(alturas, referencia.CHMv2_max5m_m)
    np.testing.assert_array_equal(contagens, referencia.n_pixels_validos_raio5m)
    np.testing.assert_allclose(
        distancias, referencia.distancia_pixel_max_ao_centro_m, atol=1e-6, rtol=0
    )
    distancia = distancias[dados.index.get_loc("CAN-07")]
    valor = f"{distancia:.2f}".replace(".", ",")
    print(f"Grade nativa conferida. Na CAN-07, o máximo fica a {valor} m do ponto.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--pacote", type=Path, help="Caminho privado para PACOTE_PROPOSTA2_RESULTADOS_MAX5M_20261128.zip"
    )
    args = parser.parse_args()
    dados = pd.read_csv(PASTA.parents[1] / "dados/campo.csv", index_col="arvore")
    np.testing.assert_array_equal(dados.index, [f"CAN-{i:02d}" for i in range(1, 11)])
    if not np.isfinite(dados.to_numpy()).all():
        raise ValueError("Medições ausentes ou não finitas.")
    if args.pacote:
        conferir_raster(args.pacote, dados)

    campo = dados.manual_informado_m
    ponto = met(campo, dados.r0)
    raio = met(campo, dados.r5)
    print("Árvore    Campo (m)    Ponto (m)    Máximo em 5 m (m)")
    for arvore, row in dados.iterrows():
        print(f"{arvore} {row.manual_informado_m:11.2f} {row.r0:12.2f} {row.r5:19.2f}".replace(".", ","))
    indicadores = [ponto["MAE_m"], raio["MAE_m"], raio["RMSE_m"], raio["vies_m"]]
    # Conferências com os valores mostrados nos slides 28, 29, 51 e 52.
    np.testing.assert_array_equal(dados.loc["CAN-03", ["manual_informado_m", "r5"]], [15.5, 15])
    np.testing.assert_array_equal(dados.loc["CAN-07", ["manual_informado_m", "r0", "r5"]], [9.5, 6, 10])
    np.testing.assert_array_equal(np.round(indicadores, 2), [2.06, 1.60, 1.99, 0.14])
    for nome, valor in zip(("MAE no ponto", "MAE em 5 m", "RMSE em 5 m", "Viés em 5 m"), indicadores):
        print(f"{nome} {valor:.2f} m".replace(".", ","))


if __name__ == "__main__":
    main()
