"""Gera os mapas dos slides 33–36 e 55 e compara os cinco PDFs com a defesa."""

import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
FIGURAS = [RAIZ / "defesa" / "fig" / f"prioridades{i}.pdf" for i in range(4)]
FIGURAS.append(RAIZ / "defesa" / "triagem2238.pdf")


def comparar_desenho(produto, ref):
    """Permite reordenar apenas traços de reta adjacentes sob o mesmo estilo.

    A inclusão de linhas rurais no índice espacial pode mudar a ordem de
    consulta mesmo em uma janela com exatamente as mesmas geometrias.
    """
    import pymupdf

    def normalizar(pagina):
        reta = rb"n [-.0-9]+ [-.0-9]+ m [-.0-9]+ [-.0-9]+ l\nS\n"
        def ordenar(m):
            return b"".join(sorted(re.findall(reta, m[0])))
        return re.sub(rb"(?m)^(?:" + reta + rb"){2,}", ordenar, pagina.read_contents())

    with pymupdf.open(ref) as esperado, pymupdf.open(stream=produto, filetype="pdf") as novo:
        for a, b in zip(esperado, novo, strict=True):
            if a.rect != b.rect or normalizar(a) != normalizar(b):
                raise ValueError(f"Comandos vetoriais divergentes em {ref.name}")
            for dpi in (72, 144, 288):
                if a.get_pixmap(dpi=dpi).samples != b.get_pixmap(dpi=dpi).samples:
                    raise ValueError(f"Pixels divergentes em {ref.name} a {dpi} dpi")
    print(ref.name, "comandos equivalentes e pixels iguais a 72, 144 e 288 dpi.")


def executar():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "dados",
        type=Path,
        help="Diretório privado com out/, prev/ e os ZIPs das imagens",
    )
    cli.add_argument(
        "--lato",
        required=True,
        type=Path,
        help="Pasta com Lato_400Regular.ttf e Lato_700Bold.ttf",
    )
    cli.add_argument(
        "--python-gdal",
        type=Path,
        default=Path(sys.executable),
        help="Python com osgeo e NumPy instalados",
    )
    cli.add_argument(
        "--saida",
        type=Path,
        help="Opcional. Nova pasta para os cinco PDFs fora do repositório",
    )
    cli.add_argument("--novos", action="store_true", help="Usar a saída de desde_imagens.py")
    args = cli.parse_args()
    if not __debug__:
        cli.error("Execute sem otimizar para manter as verificações.")
    dados = args.dados.resolve(strict=True)
    fontes = args.lato.resolve(strict=True)
    if args.saida:
        saida = args.saida.resolve()
        if saida.exists() or saida.is_relative_to(RAIZ):
            cli.error("Informe uma nova pasta fora do repositório ou omita --saida.")

    with TemporaryDirectory() as pasta:
        tmp = Path(pasta)
        (tmp / "conclusao/qa").mkdir(parents=True)
        # O ReportLab usa o caminho relativo da imagem para identificar o objeto PDF.
        comandos = [
            [args.python_gdal.resolve(), AQUI / "rastros.py", dados, *(["--novos"] if args.novos else [])],
            [sys.executable, AQUI / "vetores.py", dados],
            [
                "gdal_translate",
                "-q",
                "-of",
                "PNG",
                "rgb_2238.tif",
                "conclusao/qa/lomba2238.png",
            ],
            [sys.executable, AQUI / "triagem2238.py", fontes],
            [sys.executable, AQUI / "prioridades.py", fontes],
            ["node", AQUI / "prioridades.js"],
        ]
        for cmd in comandos:
            subprocess.run(cmd, cwd=tmp, check=True)

        for ref in FIGURAS:
            produto = (tmp / ref.name).read_bytes()
            if produto == ref.read_bytes():
                print(ref.name, "SHA-256 confirmado", hashlib.sha256(produto).hexdigest())
            elif args.novos and ref.name == "prioridades2.pdf":
                comparar_desenho(produto, ref)
            else:
                raise ValueError(
                    f"{ref.name} difere da defesa. Confira entradas, versões e fontes."
                )
        if args.saida:
            saida.mkdir(mode=0o700)
            for ref in FIGURAS:
                with (saida / ref.name).open("xb") as f:
                    f.write((tmp / ref.name).read_bytes())


if __name__ == "__main__":
    executar()
