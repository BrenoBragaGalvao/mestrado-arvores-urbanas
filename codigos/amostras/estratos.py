"""Confere a elegibilidade das posições registradas na amostra visual histórica."""

from argparse import ArgumentParser
from hashlib import file_digest
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from pyarrow.parquet import ParquetFile

from reconstruir import AQUI, CHAVE, exigir, ler
from sorteio import plano_amostral


def registros(arquivo):
    manifesto = (AQUI.parent / "fontes.sha256").read_text(encoding="utf-8")
    sha = next(s.split()[0] for s in manifesto.splitlines() if s.endswith("lotes/Experimentos_R256.zip"))
    with arquivo.open("rb") as f:
        exigir(file_digest(f, "sha256").hexdigest() == sha, "Experimentos_R256.zip divergente")
    with ZipFile(arquivo) as z:
        def csv(nome):
            with z.open(f"out/{nome}.csv") as f:
                return ler(f)
        grade = csv("particoes")
        amostra = csv("amostra_previa")
        pontos = csv("rastreio").dropna(subset=CHAVE).drop_duplicates(CHAVE)
    np.testing.assert_array_equal(grade.tile, np.arange(5698))
    np.testing.assert_array_equal(amostra.id, amostra.tile * 10000 + amostra.sid)
    exigir(len(amostra) == 1200 and amostra.id.is_unique and amostra.candidato.all(),
           "Amostra visual inválida")
    for k in ("reg", "E1", "bloco"):
        np.testing.assert_array_equal(amostra[k], grade.loc[amostra.tile, k], err_msg=k)
    exigir(len(pontos) == 500, "Quantidade incorreta de segmentos dos pontos de origem")
    return grade, amostra, pontos


def disponiveis(arquivo, grade, amostra, pontos):
    # O protocolo da leitura RGB antecede a comparação de percentis da Defesa.
    base = pontos.loc[pontos.E2 == "T", "ndvi"]
    exigir(len(base) == 316, "Treino dos pontos originais divergente")
    corte = base.quantile(.025, interpolation="linear")
    conhecidos = (10000 * pontos.tile + pontos.sid).astype(int)
    fim = np.cumsum(grade.segmentos.to_numpy())
    inicio = fim - grade.segmentos.to_numpy()
    candidatos = np.zeros(len(grade), dtype=int)
    livres = np.zeros_like(candidatos)
    conferidos = []
    pos = 0
    for parte in ParquetFile(arquivo).iter_batches(columns=[*CHAVE, "ndvi", "nir_g", "exg"],
                                                  use_threads=False):
        d = parte.to_pandas()
        seq = np.arange(pos, pos + len(d))
        tile = np.searchsorted(fim, seq, side="right")
        np.testing.assert_array_equal(tile, d.tile)
        np.testing.assert_array_equal(seq - inicio[tile], d.sid)
        pos += len(d)
        ids = d.tile * 10000 + d.sid
        passa = (d.ndvi >= corte) & (d.nir_g >= .80) & (d.exg >= .50)
        elegivel = passa & ~ids.isin(conhecidos)
        candidatos += np.bincount(tile[passa], minlength=len(grade))
        livres += np.bincount(tile[elegivel], minlength=len(grade))
        conferidos.extend(ids[elegivel & ids.isin(amostra.id)])
    exigir(pos == fim[-1] == 1179357, "Matriz de segmentos incompleta")
    np.testing.assert_array_equal(candidatos, grade.candidatos)
    np.testing.assert_array_equal(np.sort(conferidos), np.sort(amostra.id))
    np.testing.assert_array_equal(livres[amostra.tile], amostra.pool)
    return grade.assign(livres=livres)


def conferir_estratos(grade, amostra):
    # Metas de out/protocolo.md e número de objetos por recorte na amostra registrada.
    plano = plano_amostral()
    grupos = amostra.groupby(["reg", "fase", "E1"])
    exigir(set(grupos.groups) == set(plano), "Estratos diferentes do protocolo")
    exigir(amostra.groupby("tile").fase.nunique().eq(1).all(), "Recorte usado em duas fases")
    ampliacao = amostra.loc[amostra.fase == "ampliacao", "tile"]
    linhas = []
    for chave, d in grupos:
        reg, fase, uso = chave
        meta, por_recorte = plano[chave]
        exige = (grade.reg == reg) & (grade.E1 == uso) & (grade.livres >= por_recorte)
        if fase == "externa":
            exige &= ~grade.tile.isin(ampliacao)
        universo = grade.tile[exige]
        exigir(len(d) == meta and d.groupby("tile").size().eq(por_recorte).all(),
               f"Tamanho incorreto no estrato {chave}")
        exigir(d.tile.isin(universo).all() and d.universo_tiles.eq(len(universo)).all(),
               f"Conjunto de recortes elegíveis divergente em {chave}")
        np.testing.assert_allclose(d.peso, len(universo) * d.pool / meta, rtol=0, atol=1e-11)
        linhas.append([reg, fase, uso, len(universo), d.tile.nunique(), por_recorte, len(d)])
    return pd.DataFrame(linhas, columns=["reg", "fase", "E1", "elegiveis", "recortes",
                                         "por_recorte", "posicoes"])


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--experimentos", type=Path, required=True, help="Experimentos_R256.zip")
    cli.add_argument("--segmentos", type=Path, required=True, help="Matriz em ordem de tile e sid")
    cli.add_argument("--saida", type=Path, help="Arquivo CSV novo para o resumo dos estratos")
    args = cli.parse_args()
    grade, amostra, pontos = registros(args.experimentos)
    grade = disponiveis(args.segmentos, grade, amostra, pontos)
    resumo = conferir_estratos(grade, amostra)
    print(resumo.to_string(index=False))
    print(f"Leitura RGB histórica • {len(resumo)} estratos, {resumo.recortes.sum()} recortes, "
          f"{resumo.posicoes.sum()} posições elegíveis confirmadas na seleção registrada.")
    if args.saida:
        resumo.to_csv(args.saida, index=False, mode="x", lineterminator="\n")
