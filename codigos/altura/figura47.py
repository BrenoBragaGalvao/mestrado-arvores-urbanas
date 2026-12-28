"""Restaura o recorte CAN-07 de ed47foto/preparar.py. Requer GDAL e pdfimages."""

import argparse
import csv
from hashlib import sha256
from math import hypot, isclose
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from osgeo import gdal, ogr


RAIZ = Path(__file__).resolve().parents[2]
BASE = "PROPOSTA2_RESULTADOS_20261128/"
FONTES = {
    "fontes/Candanga_RGB_Esri.tif": "dd700b825d63efe8485e24d45cc3ebdb3f50e1ea95c9122f1412b79afbcf40cb",
    "entregas/CANDANGA_VALIDACAO.gpkg": "81d0e057397b8708dd5abc40caedaec0ea4566f0b66e493173e577d4042514c8",
}
PNG = "ea59fbde89463ace22d59b6dda5df692ffd15c177d320d673a0bf02489c3c589"


def conferir(ok, mensagem):
    if not ok:
        raise ValueError(mensagem)


def recortar():
    ds = ogr.Open("/vsimem/CANDANGA_VALIDACAO.gpkg")
    layer = ds.GetLayerByName("pixels_maximos_raio5m")
    layer.SetAttributeFilter("arvore='CAN-07'")
    conferir(layer.GetFeatureCount() == 1, "CAN-07 ausente ou ambígua.")
    f = next(iter(layer)).Clone()
    x, y = f["UTM23S_E_m"], f["UTM23S_N_m"]
    u, v = f.GetGeometryRef().GetPoint_2D(0)
    distancia = hypot(u - x, v - y)
    conferir(distancia < 5 and round(distancia, 2) == 3.63, "Distância A–B divergente.")
    conferir(isclose(distancia, f["distancia_pixel_max_ao_centro_m"]), "Geometria divergente.")
    with (RAIZ / "dados/campo.csv").open(encoding="utf-8-sig") as arquivo:
        linha = next(r for r in csv.DictReader(arquivo) if r["arvore"] == "CAN-07")
    for chave, coluna in [("campo_HeightCzech_m", "manual_informado_m"), ("CHMv2_m", "r0"), ("CHMv2_max5m_m", "r5")]:
        conferir(f[chave] == float(linha[coluna]), f"Divergência na CAN-07 em {coluna}.")

    # Escala, dimensões e deslocamento no sistema da figura TikZ, em bp.
    scale, width, height, ox, oy = 4.8, 124, 104, 7, 5
    bounds = (
        x - (width / 2 + ox) / scale, y - (height / 2 + oy) / scale,
        x + (width / 2 - ox) / scale, y + (height / 2 - oy) / scale,
    )
    w = gdal.Warp(
        "/vsimem/can07.tif", "/vsimem/Candanga_RGB_Esri.tif",
        format="GTiff", outputBounds=bounds, width=width * 5, height=height * 5,
        resampleAlg="cubic", dstSRS="EPSG:31983",
    )
    gdal.Translate("/vsimem/can07.png", w, format="PNG").FlushCache()
    g = w.GetGeoTransform()
    conferir(abs((x - g[0]) / g[1] - (width / 2 + ox) * 5) < 0.001, "Coluna de A divergente.")
    conferir(abs((y - g[3]) / g[5] - (height / 2 - oy) * 5) < 0.001, "Linha de A divergente.")

    # Os valores relativos usam a mesma precisão decimal do desenho na defesa.
    a = f"({ox},{oy + 4})"
    b = f"({(u - x) * scale + ox:.4f},{(v - y) * scale + oy + 4:.3f})"
    tex = (RAIZ / "defesa/main.tex").read_text(encoding="utf-8")
    marcas = [f"{a} circle ({5 * scale:g}bp)", f"{a}--{b}", f"shift={{{b}}}"]
    conferir(all(marca in tex for marca in marcas), "Marcações de A, B ou do raio divergentes.")
    imagem = bytes(gdal.VSIGetMemFileBuffer_unsafe("/vsimem/can07.png"))
    conferir(sha256(imagem).hexdigest() == PNG, "O PNG gerado difere do arquivo de referência.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pacote", required=True, type=Path)
    args = parser.parse_args()
    ogr.UseExceptions()
    gdal.UseExceptions()
    arquivos = ["/vsimem/can07.png", "/vsimem/can07.tif"]
    try:
        with ZipFile(args.pacote) as pacote:
            for nome, digest in FONTES.items():
                bruto = pacote.read(BASE + nome)
                conferir(sha256(bruto).hexdigest() == digest, f"Versão divergente de {nome}.")
                destino = "/vsimem/" + Path(nome).name
                gdal.FileFromMemBuffer(destino, bruto)
                arquivos.append(destino)
        recortar()
        png = RAIZ / "defesa/can07.png"
        conferir(sha256(png.read_bytes()).hexdigest() == PNG, "O PNG da defesa diverge do original.")
        # O slide 51 aparece na página 57 após os seis retornos ao índice.
        with TemporaryDirectory() as tmp:
            pdf = RAIZ / "docs/arquivos/defesa.pdf"
            subprocess.run(["pdfimages", "-f", "57", "-l", "57", pdf, "imagem"], cwd=tmp, check=True)
            pagina = gdal.Open(str(Path(tmp) / "imagem-000.ppm"))
            conferir(pagina.ReadRaster() == gdal.Open(str(png)).ReadRaster(), "Imagem RGB divergente no PDF.")
        print("Slide 51 conferido. Recorte CAN-07, marcas A e B, raio de 5 m e pixels do PDF coincidem.")
    finally:
        for nome in arquivos:
            if gdal.VSIStatL(nome) is not None:
                gdal.Unlink(nome)


if __name__ == "__main__":
    main()
