"""Reconstitui os dois GeoTIFFs da Área 1 a partir de Sagrada Família e do AOI.

É uma reprodução verificada pelos produtos preservados. A entrada é a ortoimagem
já processada, anterior aos recortes da pesquisa. Nenhum TIFF-alvo é lido.
"""
import argparse
from contextlib import nullcontext
import hashlib
import math
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import zlib

import geopandas as gpd
import numpy as np
import rasterio
from pyproj import CRS
from rasterio.features import geometry_mask
from rasterio.windows import Window


# Controles obtidos das duas saídas de referência antes da reconstrução.
# Cada item contém o nome de saída e os SHA-256 da grade e dos pixels.
CONTROLES = {
    "rgb.tif": (
        "AOI_RGB_NEW.tif",
        "955dd966d9e4ada01b3e901f512fb3182743f008dec1a1e422d6a9b9e1469162",
        "6b72b36e8d752b24dc502d7fd887bb51436e13455ffd52ff45a5015b88a3e408",
    ),
    "multi.tif": (
        "AOI_NEW_MULTI.tif",
        "9552eff72dbfde2d416c0a2b73d054b1c85b93248430c2477a609fd8b26a6a76",
        "6520481253e23eed8150b838d8a84526111788d0b9927e2d41f9de88d212f695",
    ),
}


def assinatura(arquivo):
    with arquivo.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def janela(fonte, geometria):
    """Alinha o envelope para dentro na grade de cada imagem, sem reamostrar."""
    w = fonte.window(*geometria.bounds)
    x, y = math.ceil(w.col_off), math.ceil(w.row_off)
    largura = math.floor(w.col_off + w.width) - x
    altura = math.floor(w.row_off + w.height) - y
    if min(largura, altura) <= 0:
        raise ValueError("O limite não contém uma célula completa.")
    return Window(x, y, largura, altura)


def blocos(fonte, geometria, w, linhas=256):
    """Produz linhas, colunas e bandas, com zeros além da imagem ou do polígono."""
    for i in range(0, w.height, linhas):
        tira = Window(w.col_off, w.row_off + i, w.width, min(linhas, w.height - i))
        valores = fonte.read(window=tira, boundless=True, fill_value=0)
        fora = geometry_mask([geometria], valores.shape[1:], fonte.window_transform(tira))
        valores[:, fora] = 0
        yield np.ascontiguousarray(valores.transpose(1, 2, 0), dtype=valores.dtype.newbyteorder("<"))


def cabecalho(largura, transform, fonte, tamanhos):
    """Perfil GeoTIFF clássico observado nos arquivos do estudo.

    O GDAL pode escolher outra ordem de tags, grafia do CRS ou biblioteca de
    compressão. Preservamos a representação histórica para conferir o arquivo
    inteiro contra ortos.sha256, além de controlar os valores descomprimidos.
    """
    def inteiros(*valores):
        return struct.pack(f"<{len(valores)}H", *valores)

    canais = fonte.count
    multi = canais == 4
    altura = len(tamanhos)
    epsg = fonte.crs.to_epsg()
    crs = CRS.from_epsg(epsg)
    projecao = crs.to_wkt(version="WKT1_ESRI").split('"')[1] if multi else crs.name
    nome = (projecao + "|").encode("ascii")
    geografico = (crs.geodetic_crs.name + "|").encode("ascii")
    # CRS projetado, área por pixel, nomes, grau, EPSG:31982 e metro.
    chaves = inteiros(
        1, 1, 0, 7, 1024, 0, 1, 1, 1025, 0, 1, 1,
        1026, 34737, len(nome), 0, 2049, 34737, len(geografico), len(nome),
        2054, 0, 1, 9102, 3072, 0, 1, epsg, 3076, 0, 1, 9001,
    )
    # A ordem de armazenamento dos dados externos ao diretório é relevante.
    tags = {
        256: (3, inteiros(largura)), 257: (3, inteiros(altura)),
        258: (3, inteiros(*(8 * np.dtype(tipo).itemsize for tipo in fonte.dtypes))),
        259: (3, inteiros(8)), 262: (3, inteiros(2)),
        277: (3, inteiros(canais)), 278: (3, inteiros(1)),
        279: (4, struct.pack(f"<{altura}I", *tamanhos)),
        273: (4, bytes(altura * 4)),
        284: (3, inteiros(1)), 317: (3, inteiros(2)),
        339: (3, inteiros(*([1] * canais))),
    }
    if multi:
        # Campos herdados do produto fornecido. A rotina roda em Python.
        metadados = fonte.tags()
        for chave, campo in [(305, "TIFFTAG_SOFTWARE"), (315, "TIFFTAG_ARTIST")]:
            if campo in metadados:
                tags[chave] = (2, metadados[campo].encode("ascii") + bytes(1))
        tags.update({338: (3, inteiros(0)), 42113: (2, b"0\0")})
    tags.update({
        33550: (12, struct.pack("<3d", transform.a, -transform.e, 0)),
        33922: (12, struct.pack("<6d", 0, 0, 0, transform.c, transform.f, 0)),
        34735: (3, chaves), 34737: (2, nome + geografico + b"\0"),
    })
    inicio = 8 + 2 + 12 * len(tags) + 4
    primeiro = inicio + sum(len(v) for _, v in tags.values() if len(v) > 4)
    offsets = np.cumsum([primeiro, *tamanhos[:-1]], dtype=np.int64)
    tags[273] = (4, struct.pack(f"<{altura}I", *offsets))
    dados = bytearray()
    diretorio = {}
    for chave, (tipo, valor) in tags.items():
        n = len(valor) // {2: 1, 3: 2, 4: 4, 12: 8}[tipo]
        if len(valor) > 4:
            ponteiro = struct.pack("<I", inicio + len(dados))
            dados.extend(valor)
        else:
            ponteiro = valor.ljust(4, b"\0")
        diretorio[chave] = struct.pack("<HHI", chave, tipo, n) + ponteiro
    return (b"II" + struct.pack("<HIH", 42, 8, len(tags))
            + b"".join(diretorio[k] for k in sorted(tags)) + bytes(4) + dados)


def processar(fonte, geometria, w, destino=None):
    """DEFLATE por linha, com diferença horizontal por banda (preditor 2)."""
    transform = fonte.window_transform(w)
    grade = hashlib.sha256(struct.pack("<6d", *transform[:6])).hexdigest()
    pixels = hashlib.sha256()
    saida = destino.open("xb") if destino else None
    try:
        if saida:
            saida.seek(len(cabecalho(w.width, transform, fonte, [0] * w.height)))
            tamanhos = []
        for bloco in blocos(fonte, geometria, w):
            pixels.update(bloco)
            if saida:
                bloco[:, 1:] -= bloco[:, :-1]
                for linha in bloco:
                    tamanhos.append(saida.write(zlib.compress(linha, level=9)))
        if saida:
            saida.seek(0)
            saida.write(cabecalho(w.width, transform, fonte, tamanhos))
    finally:
        if saida:
            saida.close()
    return grade, pixels.hexdigest()


def instalar(temporaria, destino):
    """Só liga os arquivos após validar o par. A criação dos nomes é exclusiva."""
    novos = []
    try:
        for nome, _, _ in CONTROLES.values():
            fonte, alvo = temporaria / nome, destino / nome
            fonte.chmod(0o600)
            alvo.hardlink_to(fonte)
            novos.append((fonte, alvo))
    except BaseException:
        # Se o segundo nome já existir, retire apenas o primeiro criado aqui.
        for fonte, alvo in novos:
            if not alvo.is_symlink() and alvo.exists() and alvo.samefile(fonte):
                alvo.unlink()
        raise


def reconstruir(imagens, saida=None, *, completar=False):
    lista = Path(__file__).with_name("ortos.sha256")
    hashes = {nome: sha for sha, nome in (l.split() for l in lista.read_text().splitlines())}
    origem = "sagrada_familia_caxias"
    entradas = [f"{origem}/{nome}" for nome in CONTROLES]
    entradas += [f"area1/AOI_new.{ext}" for ext in ("cpg", "dbf", "prj", "shp", "shx")]
    if completar:
        if saida is not None:
            raise ValueError("Escolha apenas uma opção de gravação.")
        saida = imagens / "area1"
        if imagens.is_symlink() or saida.is_symlink() or not saida.is_dir():
            raise ValueError("Use pastas reais em imagens/ e imagens/area1/.")
        for nome, _, _ in CONTROLES.values():
            alvo = saida / nome
            if alvo.exists() or alvo.is_symlink():
                raise FileExistsError(f"{nome} já existe. Para comparar, use --saida em outra pasta.")
    elif saida is not None and (saida.exists() or saida.is_symlink()):
        raise FileExistsError("Escolha uma nova pasta para as duas imagens.")
    for rel in entradas:
        if assinatura(imagens / rel) != hashes[rel]:
            raise ValueError(f"Entrada diferente do inventário em {rel}")
    geom = gpd.read_file(imagens / "area1/AOI_new.shp").to_crs(31982).geometry.union_all()
    if geom.is_empty or not geom.is_valid:
        raise ValueError("Limite inválido da Área 1.")
    if saida is not None and not completar:
        saida.mkdir(parents=True, mode=0o700)
    with (TemporaryDirectory(dir=saida) if saida else nullcontext()) as tmp:
        gerar(imagens / origem, geom, hashes, Path(tmp) if tmp else None)
        if saida:
            instalar(Path(tmp), saida)


def gerar(origem, geom, hashes, saida):
    for origem_tif, (nome, grade, pixels) in CONTROLES.items():
        alvo = saida / nome if saida else None
        with rasterio.open(origem / origem_tif) as ds:
            w = janela(ds, geom)
            if ds.crs.to_epsg() != 31982 or (w.width, w.height) != (6942, 7294):
                raise ValueError(f"Grade incompatível em {nome}")
            if processar(ds, geom, w, alvo) != (grade, pixels):
                raise ValueError(f"Transformação ou pixels divergentes em {nome}")
        print(nome, "• grade e pixels conferidos", flush=True)
        if alvo:
            if assinatura(alvo) != hashes[f"area1/{nome}"]:
                raise ValueError(f"Arquivo divergente em {nome}. Confira a versão da zlib.")
            print(nome, "• SHA-256 do arquivo integral conferido", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("imagens", type=Path, help="Pasta com sagrada_familia_caxias e o limite em area1")
    modo = cli.add_mutually_exclusive_group()
    modo.add_argument("--saida", type=Path, help="Nova pasta privada para gravar os dois GeoTIFFs")
    modo.add_argument("--completar", action="store_true",
                      help="Criar os dois GeoTIFFs em imagens/area1 somente se ambos estiverem ausentes")
    args = cli.parse_args()
    reconstruir(args.imagens, args.saida, completar=args.completar)
