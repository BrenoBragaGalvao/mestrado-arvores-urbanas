"""Reconstrói os exemplos Jilin-1 sobre os pixels originais das ortoimagens."""

import csv
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from matplotlib.figure import Figure
from matplotlib.path import Path as Caminho
from matplotlib.patches import PathPatch, Rectangle
import numpy as np
from PIL import Image
import rasterio as rio
from rasterio.enums import Resampling
from rasterio.features import shapes
from rasterio.vrt import WarpedVRT
from rasterio.windows import Window
from skimage.feature import canny
from skimage.color import rgb2hsv

CODIGOS = Path(__file__).resolve().parents[1]
DEFESA = CODIGOS.parent / "defesa"
sys.path[:0] = [str(CODIGOS / "recortes"), str(CODIGOS / "tgdm"), str(CODIGOS / "segmentacao")]
from recortar_256 import Grade, TREINO, ler_regiao, segmentar
from tgdm import decision, tgdm
from introducao import exemplos, fluxo285

RGB = {84: "fig/recorte84_rgb.png", 506: "fig/exg506.png",
       529: "fig/nir529.png", 611: "recorte611.png"}


def ler_janela(imagens, grade, linha, margem):
    """Repete a mesma reamostragem e a mesma ordem de bandas de recortar_256.py."""
    reg = linha["regiao"]
    i, j = int(linha["linha"]), int(linha["coluna"])
    config = CODIGOS / "recortes/bandas_verificadas_jilin.json"
    ordem = json.loads(config.read_text(encoding="utf-8"))[reg]["ordem_R_G_B_NIR"]
    rgb, ms = ler_regiao(imagens, reg)
    with rio.open(rgb) as origem, rio.open(ms) as multi:
        i0, j0, i1, j1 = grade.extensao(origem.bounds)
        opcoes = dict(crs=origem.crs, transform=grade.transform(i0, j0), width=(j1-j0)*256,
                      height=(i1-i0)*256, resampling=Resampling.bilinear, tolerance=1e-8)
        with WarpedVRT(origem, **opcoes) as a, WarpedVRT(multi, **opcoes) as b:
            x, y = (j-j0)*256, (i-i0)*256
            janela = Window(x, y, 256, 256)
            recorte, bandas = a.read(window=janela), b.read(ordem, window=janela)
            lado = 256 + 2*margem
            fundo = a.read(window=Window(x-margem, y-margem, lado, lado))
    if sha256(recorte.tobytes() + bandas.tobytes()).hexdigest() != linha["hash_pixels"]:
        raise ValueError(f"Pixels de origem divergentes para o recorte {linha['tile']}.")
    np.testing.assert_array_equal(fundo[:, margem:margem+256, margem:margem+256], recorte)
    return recorte, bandas, fundo.transpose(1, 2, 0)


def classificar(rgb, bandas, controle):
    seg, n, atributos = segmentar(rgb, bandas)
    r, g, b, nir = bandas.astype("float32")
    fracoes = [np.bincount(seg.ravel(), weights=ok.ravel()) / n
               for ok in (nir > g, 2*g > r + b)]
    classes = np.array([decision(tgdm(*v)) for v in np.column_stack([atributos, *fracoes])])
    arv, gram = (int((classes == k).sum()) for k in ("arvore", "graminea"))
    np.testing.assert_array_equal([len(n), arv+gram, arv, gram],
                                  [int(controle[k]) for k in ("seg", "cand", "a", "g")])
    print(f"Recorte {controle['tile']} • {len(n)} segmentos, {arv} de árvore e {gram} de gramínea.")
    return seg, classes


def conferir_png(dados, relativo, destino, tolerancia=0):
    with Image.open(DEFESA / relativo) as ref:
        np.testing.assert_allclose(dados, np.asarray(ref), rtol=0, atol=tolerancia, err_msg=relativo)
    Image.fromarray(dados).save(destino / Path(relativo).name)


def atributos84(bandas, destino):
    """O contraste e a paleta afetam somente a visualização."""
    r, _, _, nir = bandas.astype("float32")
    ndvi = (nir-r) / (nir+r+1e-8)
    brilho = rgb2hsv(bandas[:3].transpose(1, 2, 0))[..., 2]
    bordas = canny(nir/10000., sigma=1)
    conferir_png(bordas.astype("uint8") * 255, "fig/canny84.png", destino)
    # Escala e interpolação aproximadas a partir dos PNGs da Defesa.
    intensidade = (brilho*65535 - 351) * (255 / (1600-351))
    conferir_png(intensidade.clip(0, 255).round().astype("uint8"), "fig/brilho84.png", destino, 1)
    cortes = [-.2, .06, .20, .32, .44, .57, .74, 1]
    cores = np.array([[61, 17, 3], [179, 99, 39], [234, 187, 112], [252, 246, 190],
                      [167, 217, 113], [48, 163, 90], [0, 90, 57], [0, 52, 36]])
    cor = np.stack([np.interp(ndvi, cortes, canal) for canal in cores.T], axis=-1)
    conferir_png(cor.round().astype("uint8"), "fig/ndvi84.png", destino, 1)
    print("Recorte 84 • Canny idêntico. Brilho e NDVI com diferença visual máxima de 1 em 255.")


def mascara26(aneis, destino):
    """Mesmos caminhos, transparências e cores do PDF do slide 26."""
    caminho = " ".join(
        " ".join(f"{int(x)} {int(y)} {'l' if i else 'm'}"
                 for i, (x, y) in enumerate(anel[:-1])) + " h" for anel in aneis
    )
    # Assinatura dos operadores vetoriais da seleção, sem data e metadados do PDF.
    if sha256(caminho.encode("ascii")).hexdigest() != (
        "052c456ab01d6ae32bda492faa1892d59f5e11b2d38f4132083c94bf64c36bc2"
    ):
        raise ValueError("Os contornos arbóreos diferem dos vetores do slide 26.")
    tex = r"""\catcode123=1 \catcode125=2
\pdfoutput=1 \pdfminorversion=7
\pdfpagewidth=256bp \pdfpageheight=256bp \pdfhorigin=0pt \pdfvorigin=0pt
\pdfpageresources{ /ExtGState << /Terreno << /ca 0.91 >> /Arvore << /ca 0.9 >> >>}
\shipout\hbox{\pdfliteral direct{q 1 0 0 -1 0 256 cm
/Terreno gs 0.921569 0.941176 0.964706 rg 0 0 256 256 re CAMINHO f*
/Arvore gs 0 0.411765 0.286275 rg 0.52549 0.89412 0.71765 RG 0.8 w 1 J 1 j CAMINHO B*
1 1 1 RG 1.6 w 0 0 256 256 re S Q}}
\end
"""
    nome = "arvores_recorte84"
    with TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path / f"{nome}.tex").write_text(tex.replace("CAMINHO", caminho), encoding="ascii")
        subprocess.run(["pdftex", "-ini", "-no-shell-escape", "-interaction=nonstopmode",
                        "-halt-on-error", nome + ".tex"], check=True, cwd=tmp,
                       stdout=subprocess.DEVNULL)
        pdf = path / f"{nome}.pdf"

        def renderizar(origem):
            return subprocess.check_output(["pdftoppm", "-singlefile", "-r", "144", origem])

        if renderizar(pdf) != renderizar(DEFESA / pdf.name):
            raise ValueError("A renderização da máscara difere do slide 26.")
        (destino / pdf.name).write_bytes(pdf.read_bytes())
    print(f"Slide 26 • {len(aneis)} contornos. Máscara vetorial e renderização conferidas.")


def painel(tile, fundo, margem, poligonos, destino):
    """Novo desenho dos painéis. O entorno fica fora da janela de classificação."""
    extra = tile == 3379
    n, largura, altura = (4, 1287, 306) if extra else (3, 1265.25, 341.25)
    fig = Figure(figsize=(largura/72, altura/72))
    # Na prancha 84, 12 pixels de entorno ficam visíveis de cada lado.
    # Assim, os 256 pixels selecionados ocupam 256/280 da moldura do slide 26.
    visivel = 32 if extra else 12
    lado = 256 + 2 * visivel
    excluidos, grama, arvore = [poligonos[c] for c in ("excluido", "graminea", "arvore")]

    def camada(aneis, cor, borda, alpha):
        # Os segmentos 96 e 173 do recorte 84 contêm anéis internos.
        # Preservar a orientação dos anéis evita preencher essas lacunas.
        trajeto = Caminho.make_compound_path(*(Caminho(a, closed=True) for a in aneis))
        ax.add_patch(PathPatch(trajeto, facecolor=cor, edgecolor=borda,
                               lw=.85, alpha=alpha, joinstyle="round"))

    for i in range(n):
        left = i * (largura-altura) / (n-1)
        ax = fig.add_axes([left/largura, 0, altura/largura, 1])
        fim = 256 + margem
        ax.imshow(fundo, extent=(-margem, fim, fim, -margem), interpolation="none")
        ax.set_axis_off()
        if extra and i == 1:
            camada(excluidos + grama + arvore, "none", "#ffec82", .95)
        elif i == n-2:
            camada(excluidos, "#ebf0f6", "none", .91)
            camada(grama + arvore, "#0ac284", "#b7ffde", .83)
        elif i == n-1:
            if not extra:
                camada(excluidos, "#ebf0f6", "none", .91)
            camada(grama, "#bce256", "#f4ffd7", .85)
            camada(arvore, "#0094ff" if extra else "#006949",
                   "#89eaff" if extra else "#86e4b7", .9)
        ax.add_patch(Rectangle((0, 0), 256, 256, fill=False, ec="white", lw=1.6))
        ax.set(xlim=(-visivel, lado-visivel), ylim=(lado-visivel, -visivel))
    fig.savefig(destino / f"tgdm{tile}.pdf", metadata={"CreationDate": None, "ModDate": None})
    fig.clear()


def indices(acervo, arquivo):
    if arquivo:
        with arquivo.open(encoding="utf-8-sig", newline="") as f:
            registros = (r for r in csv.DictReader(f) if r["motivo"] == "aceito")
            posicoes = {i: dict(r, tile=i) for i, r in enumerate(registros)}
    else:
        with ZipFile(acervo / "lotes/Dados_espaciais_R256.zip") as z:
            registros = csv.DictReader(z.read("out/mapa.csv").decode("utf-8-sig").splitlines())
            posicoes = {int(r["tile"]): r for r in registros}
    if set(posicoes) != set(range(5698)):
        raise ValueError("A grade deve conter os 5.698 recortes aceitos.")
    return posicoes


def gerar(acervo, destino, arquivo_grade=None, redes=None):
    imagens = acervo / "imagens"
    with rio.open(ler_regiao(imagens, TREINO)[0]) as rgb:
        grade = Grade(rgb.bounds.left, rgb.bounds.top)
    posicoes = indices(acervo, arquivo_grade)
    with (CODIGOS.parent / "dados/recortes.csv").open(encoding="utf-8-sig") as f:
        publico = {int(r["tile"]): r for r in csv.DictReader(f)}

    def ler(tile, margem=0):
        return ler_janela(imagens, grade, posicoes[tile], margem)

    exemplos(ler, destino)
    rgb, bandas, _ = ler(285)
    seg, classes = classificar(rgb, bandas, publico[285])
    fluxo285(acervo, posicoes[285], rgb, seg, classes, destino, redes)
    for tile in [*RGB, 3379]:
        margem = {84: 20, 3379: 32}.get(tile, 0)
        rgb, bandas, fundo = ler(tile, margem)
        if tile in RGB:
            conferir_png(rgb.transpose(1, 2, 0), RGB[tile], destino)
        if tile not in (84, 3379):
            continue
        seg, classes = classificar(rgb, bandas, publico[tile])
        poligonos = {c: [] for c in ("arvore", "graminea", "excluido")}
        for geom, sid in shapes(seg):
            poligonos[classes[int(sid)]].extend(geom["coordinates"])
        if tile == 84:
            atributos84(bandas, destino)
            mascara26(poligonos["arvore"], destino)
        painel(tile, fundo, margem, poligonos, destino)
    print("Recortes 84, 506, 529 e 611 • RGB idênticos aos PNGs da Defesa.")
