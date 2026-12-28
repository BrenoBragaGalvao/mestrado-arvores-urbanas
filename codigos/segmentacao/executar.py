"""Prepara os lotes em diretórios temporários para o verificador histórico."""

import argparse
import csv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "rge"))
from arquivada import abrir, camadas, integridade


def preparar(entrada, temporario, partes, rede):
    integridade(entrada)
    with zipfile.ZipFile(entrada / "Dados_espaciais_R256.zip") as z:
        with z.open("out/mapa.csv") as fp:
            linhas = list(csv.DictReader(fp.read().decode("utf-8-sig").splitlines()))
        with z.open("out/segmentos.parquet") as fp:
            tabela = pq.read_table(fp, use_threads=False)
    assert len(linhas) == len({r["tile"] for r in linhas}) == 5698
    assert len(tabela) == 1179357
    for r in linhas:
        r["arquivo"] = str(entrada / Path(r["arquivo"]).name)
    if rede:
        with abrir(entrada) as z:
            camadas(z, "prev/out/rede/", temporario / "prev/out/rede")
    total = 0
    tarefas = []
    for i in range(partes):
        itens = linhas[i::partes]
        dest = temporario / str(i)
        (dest / "out").mkdir(parents=True)
        if rede:
            for camada in (temporario / "prev/out/rede").glob("*.gpkg"):
                copia = dest / "prev/out/rede" / camada.name
                copia.parent.mkdir(parents=True, exist_ok=True)
                copia.write_bytes(camada.read_bytes())
        with (dest / "out/mapa.csv").open("w", encoding="utf-8", newline="") as arq:
            w = csv.DictWriter(arq, fieldnames=itens[0].keys())
            w.writeheader()
            w.writerows(itens)
        ids = pa.array([int(r["tile"]) for r in itens], type=tabela["tile"].type)
        sub = tabela.filter(pc.is_in(tabela["tile"], value_set=ids))
        assert len(sub) == sum(int(r["segmentos"]) for r in itens)
        total += len(sub)
        pq.write_table(sub, dest / "out/segmentos.parquet", compression="zstd")
        tarefas.append(dest)
    assert total == len(tabela)
    return tarefas


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "entrada", type=Path, help="Pasta com os ZIPs verificados em LOTES.sha256"
    )
    cli.add_argument("--todos", action="store_true")
    cli.add_argument(
        "--rede", action="store_true", help="Somente a rede anterior à revisão"
    )
    cli.add_argument(
        "--chm", type=Path, help="Pasta com os dois GeoTIFFs de dossel do RS"
    )
    cli.add_argument("--processos", type=int, default=1)
    args = cli.parse_args()
    if not __debug__:
        cli.error("Execute sem -O.")
    if not 1 <= args.processos <= 5698 or (args.processos > 1 and not args.todos):
        cli.error(
            "Use um processo para a amostra. Para todos, limite ao número de recortes."
        )
    comando = [sys.executable, "-u", str(AQUI / "segmentacao.py")]
    if args.todos:
        comando.append("--todos")
    if args.rede:
        comando.append("--rede")
    if args.chm:
        comando.extend(["--chm", str(args.chm.resolve())])

    def rodar(pasta):
        subprocess.run(comando, cwd=pasta, check=True)

    with tempfile.TemporaryDirectory() as d:
        tarefas = preparar(args.entrada.resolve(), Path(d), args.processos, args.rede)
        with ThreadPoolExecutor(args.processos) as pool:
            list(pool.map(rodar, tarefas))


if __name__ == "__main__":
    main()
