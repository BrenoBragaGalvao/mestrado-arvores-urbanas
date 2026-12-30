"""Reproduz e verifica os dois mosaicos de 4 × 3 recortes do slide 59."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
import pandas as pd

from individuais import comparar_desenho
from mosaico import AQUI, RAIZ, classificar

sys.path.insert(0, str(AQUI.parent))
from recortes_vistoria import MOSAICOS, conferir_mosaicos

# Região, arquivo de recortes, camada auditada, nome do PDF e número de
# segmentos com altura de 1 a 6 m na faixa de 3 m (fora das prioridades).
DADOS = {
    "3": (
        "Cristo Rei, São Leopoldo", "Recortes_256_Cristo_Rei_2.zip",
        "cristo_rei_sao_leopoldo.gpkg", "Cristo_Rei_5214.pdf", 12,
        "a92b6d360f89d72ab43bf3872cc7b02c20d79bad5be8a9612be270a6b9d03cae",
    ),
    "1": (
        "Sagrada Família, Caxias do Sul", "Recortes_256_Sagrada_Familia.zip",
        "sagrada_familia_caxias.gpkg", "Sagrada_Familia_855.pdf", 79,
        "c526f45c55d1193379b0b9ca4ebc4ced718b694c75cf3684c629fcb718736af6",
    ),
}


def selecionar(grade, reg, inicios):
    ids = [primeiro + j for primeiro in inicios for j in range(4)]
    s = grade.loc[ids].reset_index()
    assert len(s) == 12 and s.reg.eq(int(reg)).all() and s.epsg.eq(31982).all()
    assert s.resolucao_m.eq(0.5).all() and s.pixels_lado.eq(256).all()
    for campo, eixo, passo in [("x_min", "coluna", 128), ("y_max", "linha", -128)]:
        delta = np.arange(12) % 4 if eixo == "coluna" else np.arange(12) // 4
        np.testing.assert_array_equal(s[eixo] - s[eixo].iloc[0], delta)
        np.testing.assert_allclose(s[campo] - s[campo].iloc[0], passo * delta, atol=1e-5)
    return s


def preparar(args, pasta, selecao, arvores, lote, rede, assinatura):
    selecao.to_csv(pasta / "selecao.csv", index=False)
    arvores[arvores.tile.isin(selecao.tile)].to_csv(pasta / "arv8.csv", index=False)
    arquivos = {
        f"{tipo}_{t.tile}.tif": f"{tipo}/{t.id_recorte}.tif"
        for t in selecao.itertuples() for tipo in ("rgb", "rotulos_qs")
    }
    if args.novos:
        for destino, origem in arquivos.items():
            shutil.copyfile(args.dados / "recortes" / origem, pasta / destino)
        shutil.copyfile(args.dados / "redes" / rede, pasta / rede)
    else:
        with ZipFile(args.dados / lote) as z:
            for destino, origem in arquivos.items():
                (pasta / destino).write_bytes(z.read(origem))
        with ZipFile(args.dados / "Experimentos_R256.zip") as z:
            camada = z.read("auditoria_rge/resultados/redes/" + rede)
        if sha256(camada).hexdigest() != assinatura:
            raise ValueError(f"Confira a versão da rede aérea em {rede}")
        (pasta / rede).write_bytes(camada)


def desenhar(args, pasta, reg, inicios, esperado, selecao, arvores, publico):
    nome, lote, rede, pdf, baixos, assinatura = DADOS[reg]
    preparar(args, pasta, selecao, arvores, lote, rede, assinatura)

    def rodar(*comando):
        subprocess.run(comando, check=True, cwd=pasta)

    rodar("gdalbuildvrt", "-q", "-strict", "rgb.vrt", *[f"rgb_{i}.tif" for i in selecao.tile])
    rodar("gdal_translate", "-q", "-of", "PNG", "rgb.vrt", "basecarto.png")
    rodar(args.python_gdal.resolve(), AQUI / "geometrias.py", rede)
    poligonos = json.loads((pasta / "geom.json").read_text())["polys"]
    totais = Counter((p["tile"], p["r"]) for p in poligonos if p["h"] > 6)
    for tile in selecao.tile:
        assert totais[tile, 1] == publico.at[tile, "inter"]
        assert totais[tile, 2] == publico.at[tile, "lat"]
    inter, lat, _ = esperado
    trechos = ", ".join(f"{i}–{i+3}" for i in inicios)
    config = {
        "pdf": pdf,
        "titulo": f"{nome} (RS) • Recortes {trechos}",
        "descricao": (
            "Doze recortes de 256 por 256 pixels. 4 colunas e 3 linhas. "
            f"Interseção acima de 6 m em vermelho ({inter}), proximidade de até 3 m "
            f"acima de 6 m em laranja ({lat}), de 1 a 6 m em azul-claro ({baixos})."
        ),
        "contagens": [inter, lat, baixos],
    }
    rodar(sys.executable, AQUI / "cartografia.py", args.fonte.resolve(strict=True), json.dumps(config))
    comparar_desenho((pasta / pdf).read_bytes(), RAIZ / "defesa" / pdf)
    return pasta / pdf


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("dados", type=Path, help="Pasta privada com out/ e os lotes")
    cli.add_argument("saida", type=Path, help="Nova pasta fora do repositório")
    cli.add_argument("--fonte", required=True, type=Path, help="LiberationSans-Bold.ttf")
    cli.add_argument("--python-gdal", type=Path, default=Path(sys.executable))
    cli.add_argument("--novos", action="store_true", help="Usar recortes/ e redes/ de desde_imagens.py")
    args = cli.parse_args()
    if not __debug__ or args.saida.exists() or args.saida.resolve().is_relative_to(RAIZ):
        cli.error("Use Python sem -O e indique uma pasta nova fora do repositório.")
    conferir_mosaicos(RAIZ / "dados")
    publico = pd.read_csv(RAIZ / "dados/recortes.csv").set_index("tile")
    grade = pd.read_csv(args.dados / "out/mapa.csv").set_index("tile", verify_integrity=True)
    janelas = [(r, linhas, contagens, selecionar(grade, r, linhas))
               for slide, r, linhas, contagens in MOSAICOS if slide == 59]
    assert len(janelas) == len(DADOS) == 2
    arvores = classificar(args.dados, pd.concat([j[-1] for j in janelas], ignore_index=True))
    with TemporaryDirectory() as tmp:
        arquivos = []
        for reg, inicios, totais, selecao in janelas:
            pasta = Path(tmp) / reg
            pasta.mkdir()
            arquivos.append(desenhar(args, pasta, reg, inicios, totais, selecao, arvores, publico))
        args.saida.mkdir()
        for arquivo in arquivos:
            shutil.copyfile(arquivo, args.saida / arquivo.name)


if __name__ == "__main__":
    main()
