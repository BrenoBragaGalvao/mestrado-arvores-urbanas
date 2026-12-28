"""Confere a BDGD da RGE de 31/12/2025 e, com os lotes, refaz a triagem."""

import argparse
import hashlib
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import pyogrio

from arquivada import conferir
from rede_rge import NIVEIS, localizar_gdb

EDICAO = "RGE_396_2025-12-31_V11_20260821-0032.gdb"
SHA256 = "48b86175c59683f5639dd013e1708a2ef64648ede7771bf91302d7d40f000c68"
CAMADAS = (*NIVEIS, "PONNOT")


def extrair(arquivo, destino):
    """Lê o catálogo FileGDB e extrai só as quatro tabelas e seus índices."""
    pasta = destino / EDICAO
    with arquivo.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA256:
            raise ValueError(f"SHA-256 divergente. Confira a edição {EDICAO}.zip")
        print("SHA-256 confirmado para a BDGD da RGE de 31/12/2025, V11.")
        f.seek(0)
        with ZipFile(f) as z:
            pasta.mkdir()

            def tabela(fid):
                for ext in ("gdbtable", "gdbtablx", "spx"):
                    nome = f"a{fid:08x}.{ext}"
                    origem = f"{EDICAO}/{nome}"
                    if ext == "spx" and origem not in z.namelist():
                        continue
                    with z.open(origem) as src, (pasta / nome).open("xb") as dst:
                        shutil.copyfileobj(src, dst, 1024**2)

            # Tabelas de sistema desta edição, incluindo o catálogo.
            for fid in range(1, 8):
                tabela(fid)
            catalogo = pyogrio.read_dataframe(pasta / "a00000001.gdbtable", fid_as_index=True)
            for camada in CAMADAS:
                ids = catalogo.index[catalogo.Name.eq(camada)]
                if len(ids) != 1:
                    raise ValueError(f"Entrada ausente ou duplicada no catálogo para {camada}")
                tabela(int(ids[0]))
    return localizar_gdb(pasta)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("arquivo", type=Path, help=f"ZIP original {EDICAO}.zip")
    cli.add_argument("--lotes", type=Path, help="Pasta com os oito lotes e Experimentos_R256.zip")
    cli.add_argument("--processos", type=int, default=1, help="Processos para as distâncias")
    args = cli.parse_args()
    if not __debug__ or args.processos < 1:
        cli.error("Execute sem -O e com pelo menos um processo.")
    if not args.arquivo.is_file():
        cli.error(f"ZIP da RGE ausente em {args.arquivo}")
    if args.lotes is not None and not args.lotes.is_dir():
        cli.error(f"Pasta de lotes ausente em {args.lotes}")
    with TemporaryDirectory() as tmp:
        fonte = extrair(args.arquivo, Path(tmp))
        for camada in CAMADAS:
            dados = pyogrio.read_info(fonte, layer=camada)
            print(camada, dados["crs"], dados["features"], flush=True)
        if args.lotes is None:
            print("Base conferida. Para refazer as distâncias, informe --lotes.")
        else:
            conferir(args.lotes.resolve(), args.processos, fonte=fonte)


if __name__ == "__main__":
    main()
