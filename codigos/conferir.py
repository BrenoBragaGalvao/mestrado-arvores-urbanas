"""Reproduz as métricas a partir das tabelas públicas. Para os dados de origem, veja acervo.py."""

import argparse
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--processos", type=int, choices=range(1, 5), default=2)
    cli.add_argument(
        "--segmentos", type=Path, help="out/segmentos.parquet do acervo restrito"
    )
    args = cli.parse_args()
    if not __debug__:
        cli.error("Execute sem -O.")
    extras = []
    if args.segmentos:
        extras = ["--segmentos", str(args.segmentos.resolve(strict=True))]

    def executar(nome, *opcoes):
        print(f"\n=== {nome} ===", flush=True)
        subprocess.run(
            [sys.executable, "-u", f"codigos/{nome}.py", *opcoes], cwd=RAIZ, check=True
        )

    print("Etapas públicas da defesa • tabelas por segmento e por recorte", flush=True)
    print("As imagens de origem e a rede bruta são verificadas em codigos/acervo.py.", flush=True)
    executar("amostras/reconstruir", *extras)
    if extras:
        executar("exemplos", *extras)
    executar("tgdm/verificar")
    executar("tgdm/reproduzir")
    executar("tgdm/sensibilidade", *extras)
    executar("tgdm/escores")
    executar("altura/campo")
    executar("altura/alometria")
    executar("mapas/conferir", *extras)
    executar("rge/auditar")
    executar("recortes_vistoria")
    executar("verificar", *extras)
    print("\nAs médias a seguir usam as 100 execuções, separadas do modelo fixo.", flush=True)
    executar("medias/reproduzir", "--processos", str(args.processos))
    print(
        "\nConferências concluídas com",
        "a matriz de segmentos." if extras else "os dados públicos.",
    )


if __name__ == "__main__":
    main()
