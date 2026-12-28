"""Verificação adicional com as camadas já extraídas, sem substituir a leitura da BDGD."""

import argparse
import hashlib
import tempfile
from pathlib import Path
from zipfile import ZipFile
import pandas as pd
from geometria import conferir_rede, integridade, resultados
from recalcular import medir_todos

EXPERIMENTOS = "5ad0195368f8a40553bd59bac3c1224224e3643c14318152ce550910010dfd3d"
FINAL = "auditoria_rge/resultados/"


def abrir(entrada):
    arq = entrada / "Experimentos_R256.zip"
    with arq.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != EXPERIMENTOS:
            raise ValueError("Cópia divergente de Experimentos_R256.zip")
    return ZipFile(arq)


def camadas(z, prefixo, destino):
    arquivos = [
        p for p in z.namelist() if p.startswith(prefixo) and p.endswith(".gpkg")
    ]
    if len(set(Path(p).name for p in arquivos)) != 4:
        raise ValueError("Faltam camadas de rede")
    destino.mkdir(parents=True)
    for p in arquivos:
        (destino / Path(p).name).write_bytes(z.read(p))


def conferir(entrada, processos, fonte=None):
    """Refaz a triagem com a BDGD indicada ou com a rede final do acervo."""
    if not __debug__ or processos < 1:
        raise ValueError("Execute sem -O e com ao menos um processo.")
    integridade(entrada)
    with tempfile.TemporaryDirectory() as pasta, abrir(entrada) as z:
        tmp = Path(pasta)
        camadas(z, "prev/out/rede/", tmp / "antes")
        if fonte is None:
            redes = tmp / "final"
            camadas(z, FINAL + "redes/", redes)
        else:
            redes = conferir_rede(entrada, fonte, tmp, tmp / "antes")
        medir_todos(entrada, tmp / "antes", redes, tmp, processos)
        if fonte is not None:
            resultados(tmp)
        obtido = pd.read_parquet(tmp / "medicoes.parquet")
        original = pd.read_parquet(z.open(FINAL + "medicoes.parquet"))
        pd.testing.assert_frame_equal(obtido, original, check_exact=True)
        print("Medições idênticas ao controle arquivado em todas as colunas.")
        print(
            "Interseções e laterais",
            (obtido.p_aerea == 1).sum(),
            (obtido.p_aerea == 2).sum(),
        )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("entrada", type=Path)
    cli.add_argument("--processos", type=int, default=1)
    args = cli.parse_args()
    conferir(args.entrada.resolve(), args.processos)
