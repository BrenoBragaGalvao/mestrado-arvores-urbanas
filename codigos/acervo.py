"""Verifica os insumos externos e executa as etapas numéricas da defesa.

O diretório contém lotes/ e nativos/. Acrescente imagens/ para começar pelas
ortoimagens. Sem --etapa, verifica apenas os arquivos. Para a análise pública,
use conferir.py.
"""

import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

AQUI = Path(__file__).resolve().parent
ETAPAS = ("recortes", "segmentacao", "pan", "controles", "altura", "rede")


def inventario():
    lotes, nativos = {}, {}
    for arquivo, base in [(AQUI / "rge/LOTES.sha256", "lotes"), (AQUI / "fontes.sha256", "")]:
        for linha in arquivo.read_text(encoding="utf-8").splitlines():
            sha, nome = linha.split(maxsplit=1)
            relativo = Path(base) / nome
            if len(relativo.parts) != 2 or relativo.parts[0] not in {"lotes", "nativos"}:
                raise ValueError(f"Caminho inválido no inventário de {arquivo.name}")
            grupo = lotes if relativo.parts[0] == "lotes" else nativos
            grupo[relativo.name] = sha
    if len(lotes) != 12 or len(nativos) != 7:
        raise ValueError("Inventário de insumos incompleto")
    return lotes, nativos


def necessarios(etapa):
    lotes, nativos = inventario()
    if etapa == "originais":
        return {}, nativos
    if etapa in ("todas", "inventario"):
        return lotes, nativos
    grupos = {
        "recortes": (("Recortes_", "Dados_"), ()),
        "segmentacao": (("Recortes_", "Dados_"), ()),
        "pan": (("Recortes_", "Dados_", "TGDI_"), ("JL1",)),
        "controles": (("Dados_", "Calculos_", "TGDI_"), ()),
        "altura": (("Recortes_", "Dados_", "Experimentos_", "PACOTE_"), ("2103",)),
        "rede": (("Recortes_", "Dados_", "Experimentos_"), ("RGE_",)),
    }
    pacotes, cenas = grupos[etapa]
    return (
        {k: v for k, v in lotes.items() if k.startswith(pacotes)},
        {k: v for k, v in nativos.items() if k.startswith(cenas)},
    )


def desde_ortos(raiz, etapa):
    return etapa in {"recortes", "originais"} or (
        etapa in {"todas", "inventario"} and (raiz / "imagens").exists()
    )


def conferir(raiz, etapa):
    problemas = []
    total = 0
    lotes, nativos = necessarios(etapa)
    grupos = {"lotes": lotes, "nativos": nativos}
    if desde_ortos(raiz, etapa):
        imagens = {}
        for linha in (AQUI / "recortes/ortos.sha256").read_text(encoding="utf-8").splitlines():
            sha, nome = linha.split(maxsplit=1)
            if Path(nome).is_absolute() or ".." in Path(nome).parts or nome in imagens:
                raise ValueError("Caminho inválido ou duplicado no inventário de imagens")
            imagens[nome] = sha
        if len(imagens) != 13:
            raise ValueError("Esperados oito TIFFs e cinco componentes da Área 1")
        grupos["imagens"] = imagens
    elif etapa in {"todas", "inventario"}:
        print("Sem imagens/. A segmentação começa nos sete lotes de recortes.")
    for pasta, registros in grupos.items():
        for nome, esperado in registros.items():
            p = raiz / pasta / nome
            if not p.is_file():
                problemas.append("Ausente  " + str(p.relative_to(raiz)))
                continue
            with p.open("rb") as fp:
                if hashlib.file_digest(fp, "sha256").hexdigest() != esperado:
                    problemas.append("Divergente  " + str(p.relative_to(raiz)))
                    continue
            print("OK", pasta, nome, flush=True)
            total += 1
    if problemas:
        raise SystemExit("\n".join(problemas) + "\nConsulte codigos/README.md para os insumos.")
    print(total, "arquivos externos conferidos por SHA-256.", flush=True)


def executar(etapa, raiz, tmp, processos):
    lotes, nativos = raiz / "lotes", raiz / "nativos"
    pan = lotes / "TGDI_RS_PAN_codigo_e_resultados.zip"
    experimento = lotes / "Experimentos_R256.zip"
    paralelo = ["--processos", str(processos)]

    def chamar(nome, *opcoes):
        cmd = [sys.executable, "-u", AQUI / f"{nome}.py", *opcoes]
        print(f"\n=== {nome} ===", flush=True)
        subprocess.run(cmd, cwd=AQUI.parent, check=True)

    if etapa == "recortes":
        saida = tmp / "recortes"
        chamar("recortes/recortar_256", raiz / "imagens", saida, *paralelo)
        chamar("recortes/conferir", saida, lotes, *paralelo)
    elif etapa == "segmentacao":
        chamar("segmentacao/executar", lotes, "--todos", *paralelo)
    elif etapa == "pan":
        saida, bandas = tmp / "extracao", tmp / "bandas.csv"
        chamar("medias/pan/extrair", lotes, nativos, "--saida", saida, "--todos")
        chamar("medias/pan/controle_bandas", lotes, nativos, "--saida", bandas)
        chamar("medias/pan/testes_pan", "--pan", pan, "--extracao", saida, "--bandas", bandas)
        chamar("medias/preparar_tgdi", saida / "atributos.csv")
    elif etapa == "controles":
        matriz = tmp / "segmentos.parquet"
        with ZipFile(lotes / "Dados_espaciais_R256.zip") as z:
            with z.open("out/segmentos.parquet") as src, matriz.open("xb") as dst:
                shutil.copyfileobj(src, dst)
        for nome in ("tgdm/sensibilidade", "mapas/conferir", "exemplos", "verificar"):
            chamar(nome, "--segmentos", matriz)
        chamar("medias/comparar_controles", lotes / "Calculos_teste_externo_100_execucoes.zip",
               "--pan", pan, *paralelo)
    elif etapa == "altura":
        chamar("altura/campo", "--pacote", lotes / "PACOTE_PROPOSTA2_RESULTADOS_MAX5M_20261128.zip")
        chamar("altura/alometria", "--pacote", experimento)
        chamar("altura/rs", lotes, "--chm", nativos, *paralelo)
    elif etapa == "rede":
        nome = next(n for n in inventario()[1] if n.endswith(".gdb.zip"))
        chamar("rge/bdgd", nativos / nome, "--lotes", lotes, *paralelo)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pasta", type=Path, help="Pasta com lotes/, nativos/ e, para recortar, imagens/")
    cli.add_argument("--etapa", choices=("inventario", *ETAPAS, "todas"), default="inventario")
    cli.add_argument("--processos", type=int, choices=range(1, 5), default=2)
    args = cli.parse_args()
    if not __debug__:
        cli.error("Execute sem -O.")
    raiz = args.pasta.resolve()
    conferir(raiz, args.etapa)
    if args.etapa == "inventario":
        return
    etapas = [args.etapa]
    if args.etapa == "todas":
        inicio = "recortes" if desde_ortos(raiz, args.etapa) else "segmentacao"
        etapas = [inicio, "pan", "controles", "altura", "rede"]
    for etapa in etapas:
        with TemporaryDirectory() as d:
            executar(etapa, raiz, Path(d), args.processos)
        print("Etapa concluída •", etapa, flush=True)


if __name__ == "__main__":
    main()
