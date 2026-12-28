"""Refaz o processamento do RS desde as ortoimagens e os produtos PAN/MSS.

A execução padrão não usa os lotes anteriores. --auditar acrescenta as
leituras de origem e os controles históricos. Ver codigos/REPRODUCAO.md.
"""
import argparse
import os
from pathlib import Path
import subprocess
import sys

import acervo

AQUI = Path(__file__).resolve().parent
ETAPAS = ("recortes", "rede", "medidas", "amostras", "triagem", "pan", "medias", "controles")


def executar(raiz, pasta, etapa, processos, auditar):
    lotes, nativos = raiz / "lotes", raiz / "nativos"
    rec = pasta / "recortes"
    seg = pasta / "out/segmentos.parquet"
    amostras = pasta / "amostras"
    pan = pasta / "pan"
    paralelo = ("--processos", str(processos))

    def rodar(nome, *args):
        print("\n===", nome, "===", flush=True)
        subprocess.run([sys.executable, "-u", AQUI / (nome + ".py"), *args],
                       cwd=AQUI.parent, check=True)

    if etapa == "recortes":
        rodar("recortes/recortar_256", raiz / "imagens", rec, *paralelo)
    elif etapa == "rede":
        rodar("recortes/rede", raiz, pasta / "redes")
    elif etapa == "medidas":
        rodar("recortes/medir", pasta, nativos, *paralelo)
    elif etapa == "amostras":
        origem = ("--experimentos", lotes / "Experimentos_R256.zip")
        rodar("amostras/reconstruir", "--segmentos", seg, "--recortes", rec, "--saida", amostras,
              *(origem if auditar else ()))
        if auditar:
            rodar("amostras/estratos", *origem, "--segmentos", seg,
                  "--saida", amostras / "estratos.csv")
        rodar("amostras/mapas", "--amostras", amostras, "--recortes", rec,
              "--segmentos", seg, "--saida", pasta / "mapas_amostras")
    elif etapa == "triagem":
        rodar("recortes/triagem", pasta)
        rodar("tgdm/sensibilidade", "--segmentos", seg)
        rodar("exemplos", "--segmentos", seg, "--recortes", rec)
        rodar("mapas/conferir", "--segmentos", seg)
        rodar("verificar", "--segmentos", seg)
    elif etapa == "pan":
        rodar("medias/pan/extrair", pasta, nativos, "--novos", "--todos", "--saida", pan)
        rodar("medias/pan/controle_bandas", pasta, nativos, "--novos", "--saida", pasta / "bandas.csv")
        rodar("medias/preparar_tgdi", pan / "atributos.csv")
    elif etapa == "medias":
        rodar("medias/reproduzir", "--atributos-tgdi", pan / "atributos.csv",
              "--referencias", amostras / "referencias.csv", *paralelo)
    elif etapa == "controles":
        rodar("recortes/comparar", pasta, lotes)
        rodar("recortes/conferir", rec, lotes, *paralelo)
        controle = lotes / "TGDI_RS_PAN_codigo_e_resultados.zip"
        rodar("medias/pan/testes_pan", "--pan", controle, "--extracao", pan,
              "--bandas", pasta / "bandas.csv")
        rodar("medias/comparar_controles", lotes / "Calculos_teste_externo_100_execucoes.zip",
              "--pan", controle, *paralelo)
        rodar("altura/campo", "--pacote", lotes / "PACOTE_PROPOSTA2_RESULTADOS_MAX5M_20261128.zip")
        rodar("altura/alometria", "--pacote", lotes / "Experimentos_R256.zip")
    else:
        raise ValueError(etapa)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("acervo", type=Path)
    cli.add_argument("saida", type=Path, help="Diretório privado fora do projeto e dos insumos")
    cli.add_argument("--auditar", action="store_true", help="Acrescentar os 12 ZIPs históricos")
    cli.add_argument("--etapa", choices=("todas", *ETAPAS), default="todas")
    cli.add_argument("--processos", type=int, choices=range(1, 5), default=2)
    args = cli.parse_args()
    if not __debug__ or args.etapa == "controles" and not args.auditar:
        cli.error("Use Python sem -O. A etapa controles exige --auditar.")
    raiz, pasta = args.acervo.resolve(), args.saida.resolve()
    if (pasta.is_relative_to(AQUI.parent) or pasta.is_relative_to(raiz)
            or raiz.is_relative_to(pasta) or args.saida.is_symlink()):
        cli.error("Separe a saída do projeto e do acervo de origem.")
    if args.etapa == "todas" and pasta.exists():
        cli.error("Indique uma nova pasta para preservar os resultados anteriores.")
    for nome in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[nome] = "1"
    if not (raiz / "imagens").is_dir():
        cli.error("Falta a pasta imagens/ com as ortoimagens e o limite da Área 1.")
    acervo.conferir(raiz, "inventario" if args.auditar else "originais")
    pasta.mkdir(mode=0o700, parents=True, exist_ok=True)
    etapas = ETAPAS if args.auditar else ETAPAS[:-1]
    for etapa in etapas if args.etapa == "todas" else (args.etapa,):
        executar(raiz, pasta, etapa, args.processos, args.auditar)
        print("Etapa concluída •", etapa, flush=True)


if __name__ == "__main__":
    main()
