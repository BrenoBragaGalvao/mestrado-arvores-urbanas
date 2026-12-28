"""Gera figuras em pasta nova e confere as referências da Defesa sem sobrescrevê-las."""

import argparse
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
import re
from zipfile import ZipFile

from matplotlib.figure import Figure
from matplotlib import font_manager
import numpy as np
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parents[2]
DEFESA = RAIZ / "defesa"
AZUL, VERDE = "#193950", "#087553"


def grafico(saida):
    """O próprio slide sobrepõe os números em TikZ ao gráfico de fundo."""
    with (RAIZ / "dados/campo.csv").open(encoding="utf-8-sig") as f:
        dados = list(csv.DictReader(f))
    if [r["arvore"] for r in dados] != [f"CAN-{i:02d}" for i in range(1, 11)]:
        raise ValueError("A série CAN-01 a CAN-10 está incompleta ou fora de ordem.")
    campo = np.array([float(r["manual_informado_m"]) for r in dados])
    mapa = np.array([float(r["r5"]) for r in dados])
    if not (np.isfinite([campo, mapa]).all() and
            np.min([campo, mapa]) >= 0 and np.max([campo, mapa]) <= 25):
        raise ValueError("A medição não cabe na escala do slide 29.")

    # Posições do gráfico da Defesa em frações da largura e da altura do PNG.
    fig = Figure(figsize=(7.2, 4), dpi=220)
    ax = fig.add_axes([.0771, .186, .9088, .60], xlim=(-.55, 9.55), ylim=(0, 25))
    x = np.arange(len(campo))
    ax.plot([x - .11, x + .11], [campo, mapa], color="#94aab5", lw=2.0)
    ax.scatter(x - .11, campo, s=100, color=AZUL, zorder=3, label="Campo")
    ax.scatter(x + .11, mapa, s=81, color=VERDE, marker="s", zorder=3,
               label="CHMv2 (máximo em 5 m)")
    ax.set_xticks(x, [r["arvore"][-2:] for r in dados])
    ax.set_xlabel("Árvore medida (CAN)", color=AZUL, fontsize=12)
    ax.set_title("Altura por árvore (m)", weight="bold", color=AZUL, fontsize=15, pad=42)
    ax.tick_params(length=0, colors=AZUL, labelsize=12)
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#dfe7eb", lw=.8)
    ax.legend(loc="lower center", bbox_to_anchor=(.5, 1.02), ncol=2,
              labelcolor=AZUL, fontsize=12, handletextpad=.25, frameon=False)
    png = saida / "campo.png"
    fig.savefig(png)
    fig.clear()

    tex = (DEFESA / "main.tex").read_text(encoding="utf-8")
    marcas = re.findall(
        r"\\node\[altura,[^\]]+\] at \(([.\d]+),([.\d]+)\) \{([,\d]+)\};", tex
    )
    if len(marcas) != 20:
        raise ValueError("Esperados vinte rótulos no slide 29.")
    # Verifica as duas versões do gráfico contra as dez medições e os dez máximos.
    for arquivo in (png, DEFESA / "r256/campo.png"):
        with Image.open(arquivo) as im:
            for i, (u, v, texto) in enumerate(marcas):
                valor = (campo, mapa)[i % 2][i // 2]
                if float(texto.replace(",", ".")) != valor or abs(float(v) - (.186 + .024 * valor)) > 1e-6:
                    raise ValueError(f"Altura divergente no rótulo {i + 1}.")
                centro = round(float(u) * im.width), round((1 - float(v)) * im.height)
                cor = (AZUL, VERDE)[i % 2]
                if bytes(im.getpixel(centro)[:3]).hex() != cor[1:]:
                    raise ValueError(f"Marcador deslocado no rótulo {i + 1} em {arquivo.name}.")
    print("Slide 29 • Vinte medições e estimativas conferidas no gráfico e no TeX.")


def localizar(acervo, saida):
    """Gera um novo enquadramento de CAN-03 com a posição medida e o raster Esri."""
    from pyproj import Transformer
    from rasterio.io import MemoryFile
    from rasterio.windows import Window

    pacote = acervo / "lotes/PACOTE_PROPOSTA2_RESULTADOS_MAX5M_20261128.zip"

    def ler(arquivo, nome, digest):
        bruto = arquivo.read("PROPOSTA2_RESULTADOS_20261128/fontes/" + nome)
        if sha256(bruto).hexdigest() != digest:
            raise ValueError(f"Versão divergente de {nome}.")
        return bruto

    with ZipFile(pacote) as z:
        csv_can = ler(z, "alturas_10_can_chmv2_eth_manual.csv",
                      "5db7aba2308d22b2b00c62a248033b0138b898d78b292d70ce279531c5760cea")
        raster = ler(z, "Candanga_RGB_Esri.tif",
                     "dd700b825d63efe8485e24d45cc3ebdb3f50e1ea95c9122f1412b79afbcf40cb")
    pontos = csv.DictReader(StringIO(csv_can.decode("utf-8-sig")), delimiter=";")
    ponto, = [p for p in pontos if p["arvore"] == "CAN-03"]
    with MemoryFile(raster) as mem, mem.open() as ds:
        x, y = Transformer.from_crs(4326, ds.crs, always_xy=True).transform(
            float(ponto["longitude"]), float(ponto["latitude"])
        )
        linha, coluna = ds.index(x, y)
        # Janela nova em UTM, centrada no pixel da árvore. Não usa os pixels do slide.
        janela = Window(coluna - 328, linha - 404, 656, 808)
        rgb = ds.read([1, 2, 3], window=janela)
        u, v = ~ds.window_transform(janela) * (x, y)
    if rgb.shape != (3, 808, 656) or not (328 <= u < 329 and 404 <= v < 405):
        raise ValueError("Ponto de campo fora do centro do recorte Esri.")
    mapa = Image.fromarray(rgb.transpose(1, 2, 0))
    draw = ImageDraw.Draw(mapa)
    fonte = ImageFont.truetype(font_manager.findfont(
        font_manager.FontProperties(family="DejaVu Sans", weight="bold")
    ), size=37)
    draw.rounded_rectangle((u-50, v-83, u+148, v-16), radius=9, outline="white",
                           fill="#18628d", width=3)
    draw.text((u+49, v-50), "CAN-03", fill="white", font=fonte, anchor="mm")
    draw.ellipse((u-13, v-13, u+13, v+13), fill="#05405b", outline="white", width=4)
    mapa.resize((320, 394), Image.Resampling.LANCZOS).save(saida / "mapa_can03.png")
    print("Slide 28 • CAN-03 localizada em nova janela Esri. A ilustração é um arquivo editorial.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--saida", type=Path, required=True, help="Pasta nova fora da Defesa")
    cli.add_argument("--acervo", type=Path, help="Diretório que contém imagens/ e lotes/")
    cli.add_argument("--grade", type=Path, help="grade.csv nova no lugar de out/mapa.csv do acervo")
    cli.add_argument("--redes", type=Path, help="Pasta com os GeoPackages para o slide 12")
    cli.add_argument("--sem-mapa-df", action="store_true", help="Dispensa o pacote Esri da CAN-03")
    args = cli.parse_args()
    if (args.grade or args.sem_mapa_df or args.redes) and not args.acervo:
        cli.error("Informe --acervo para os exemplos das imagens.")
    destino = args.saida.resolve()
    if (destino.is_relative_to(RAIZ) or destino.exists() or args.saida.is_symlink() or
            (args.acervo and destino.is_relative_to(args.acervo.resolve()))):
        cli.error("Escolha uma pasta inexistente fora do projeto e do acervo.")
    if not (DEFESA / "main.tex").is_file():
        cli.error("Use o clone completo, incluindo defesa/main.tex e as figuras de referência.")
    destino.mkdir(parents=True, mode=0o700)
    grafico(destino)
    if args.acervo:
        from recortes_defesa import gerar
        if not args.sem_mapa_df:
            localizar(args.acervo, destino)
        gerar(args.acervo, destino, args.grade, args.redes)


if __name__ == "__main__":
    main()
