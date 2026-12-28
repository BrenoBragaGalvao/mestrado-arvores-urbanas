"""Reconstitui o sorteio da leitura RGB sem consultar a lista de posições escolhidas."""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

DADOS = Path(__file__).resolve().parents[2] / "dados"
# out/registro_previo.sha256, entrada out/amostra_previa.csv, anterior à leitura RGB.
HISTORICO = "999c245f1950dd52e16f36a600ad8a447aa6db2bdacbca2d41ea78834e408526"
SELECAO, ORDEM = 341927, 42  # Inferidas e validadas pelo arquivo completo.


def plano_amostral():
    """Região, fase, partição E1 -> posições na fase, segmentos por recorte."""
    plano = {}
    for reg in range(4):
        plano[reg, "ampliacao", "T"] = (80, 2)
        plano[reg, "ampliacao", "V"] = (40, 2)
        plano[reg, "nucleo", "E"] = (120, 4)
        if reg != 0:
            for uso, meta in (("T", 56), ("V", 16), ("B", 8)):
                plano[reg, "externa", uso] = (meta, 4)
    return plano


def estratificar(grade):
    """Partição da leitura (E1), na grade original, antes da transferência (E2)."""
    np.testing.assert_array_equal(grade.tile, np.arange(5698))
    if grade.seg.sum() != 1179357 or not grade.reg.isin(range(4)).all():
        raise ValueError("Grade de segmentos inválida")
    r, c = grade.linha, grade.coluna
    e1 = np.choose(grade.reg.astype(int), [
        grade.uso.to_numpy(dtype="U1"),
        np.select([c <= 11, c.isin([12, 24]), c <= 23], ["E", "B", "V"], default="T"),
        np.select([r <= 493, r.isin([494, 530]), r <= 529], ["V", "B", "T"], default="E"),
        np.select([c <= 10, c.isin([11, 18]), c <= 17], ["V", "B", "E"], default="T"),
    ])
    bloco = grade.reg.astype(int).astype(str) + "_" + (r // 2).astype(int).astype(str)
    return grade.assign(E1=e1, bloco=bloco + "_" + (c // 2).astype(int).astype(str))


def codificar(grade, mascara):
    """Uma linha por recorte. O bit menos significativo do primeiro byte é o sid 0."""
    fim = grade.seg.to_numpy(dtype=int).cumsum()
    if len(mascara) != fim[-1]:
        raise ValueError("Máscara incompleta")
    bits = [np.packbits(b, bitorder="little").tobytes().hex()
            for b in np.split(mascara, fim[:-1])]
    return pd.DataFrame({"tile": grade.tile, "bits": bits})


def decodificar(grade, tabela):
    np.testing.assert_array_equal(tabela.tile, grade.tile)
    grupos = []
    for n, valor in zip(grade.seg, tabela.bits, strict=True):
        b = np.frombuffer(bytes.fromhex(valor), dtype=np.uint8)
        bits = np.unpackbits(b, bitorder="little")
        if len(b) != (n + 7) // 8 or bits[n:].any():
            raise ValueError("Indicadores de elegibilidade inválidos")
        grupos.append(np.flatnonzero(bits[:n]))
    return grupos


def elegibilidade(grade, pontos, segmentos):
    """Calcula os candidatos disponíveis sem usar as classes nem as leituras RGB."""
    d = pd.read_parquet(segmentos, columns=["tile", "sid", "ndvi", "nir_g", "exg"])
    n = grade.seg.to_numpy(dtype=int)
    tile = np.repeat(np.arange(len(n)), n)
    np.testing.assert_array_equal(d.tile, tile)
    inicio = n.cumsum() - n
    np.testing.assert_array_equal(d.sid, np.arange(len(d)) - inicio[tile])
    t, s = pontos.tile.to_numpy(dtype=int), pontos.sid.to_numpy(dtype=int)
    if (len(t) != 480 or pontos.duplicated(["tile", "sid"]).any()
            or not ((0 <= t) & (t < len(n))).all() or not ((0 <= s) & (s < n[t])).all()
            or (grade.reg.to_numpy()[t] != 0).any() or (grade.uso.to_numpy()[t] == "B").any()):
        raise ValueError("Vínculos dos pontos do pesquisador inválidos")
    pos = inicio[t] + s
    treino = pos[grade.uso.to_numpy()[t] == "T"]
    if len(treino) != 316:
        raise ValueError("Número de referências de treino divergente")
    corte = d.ndvi.iloc[treino].quantile(.025, interpolation="linear")
    livres = ((d.ndvi >= corte) & (d.nir_g >= .80) & (d.exg >= .50)).to_numpy()
    livres[pos] = False
    # As 20 associações adicionais ficam nas faixas B da Área 1, fora do plano.
    livres[grade.uso.to_numpy()[tile] == "B"] = False
    print(f"Sorteio RGB • percentil 2,5 do NDVI de treino = {corte:.17g}")
    return codificar(grade, livres)


def sortear(grade, grupos, selecao=SELECAO, ordem=ORDEM):
    rng = np.random.default_rng(selecao)
    livres = np.array([len(g) for g in grupos])
    usados = np.zeros(len(grade), dtype=bool)
    linhas = []
    for (reg, fase, uso), (meta, k) in plano_amostral().items():
        n = meta // k
        filtro = (grade.reg == reg) & (grade.E1 == uso) & (livres >= k) & ~usados
        universo = grade.tile[filtro].to_numpy()
        if len(universo) < n:
            raise ValueError(f"Recortes insuficientes em {reg}, {fase}, {uso}")
        for tile in rng.choice(universo, n, replace=False):
            usados[tile] = True
            grupo = grupos[tile]
            peso = len(universo) / n * len(grupo) / k
            for sid in rng.choice(grupo, k, replace=False):
                linhas.append((int(tile), int(sid), int(tile) * 10000 + int(sid), reg, uso,
                               grade.bloco.iat[tile], True, fase, peso, len(universo), len(grupo)))
    colunas = "tile sid id reg E1 bloco candidato fase peso universo_tiles pool".split()
    a = pd.DataFrame(linhas, columns=colunas).sample(frac=1, random_state=ordem)
    return a.reset_index(drop=True).assign(numero=np.arange(1, len(a) + 1))


def validar(a, experimentos=None):
    csv = a.to_csv(index=False, lineterminator="\n").encode("utf-8")
    if (len(a) != 1200 or not a.id.is_unique or a.tile.nunique() != 420
            or sha256(csv).hexdigest() != HISTORICO):
        raise ValueError("A lista gerada diverge do registro prévio")
    if experimentos:
        with ZipFile(experimentos) as z:
            manifesto = z.read("out/registro_previo.sha256").decode().splitlines()
            if (HISTORICO + "  out/amostra_previa.csv" not in manifesto
                    or csv != z.read("out/amostra_previa.csv")):
                raise ValueError("Lista ou manifesto do arquivo histórico divergente")
        print("CSV idêntico ao arquivo prévio do acervo, byte a byte.")
    return csv


def reproduzir(grade, pontos=None, segmentos=None, experimentos=None, saida=None):
    g = estratificar(grade)
    publica = pd.read_csv(DADOS / "elegibilidade.csv", dtype={"bits": str})
    if segmentos is not None:
        tabela = elegibilidade(g, pontos, segmentos)
        pd.testing.assert_frame_equal(tabela, publica, check_exact=True, check_dtype=False)
    else:
        tabela = publica
    a = sortear(g, decodificar(g, tabela))
    csv = validar(a, experimentos)
    if saida:
        with saida.open("xb") as f:
            f.write(csv)
    print(f"Sorteio • 21 estratos, 420 recortes, 1.200 posições • SHA-256 {HISTORICO}")
    return a


if __name__ == "__main__":
    from reconstruir import grade_espacial, ler

    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--segmentos", type=Path, help="Recalcular a elegibilidade a partir do Parquet")
    cli.add_argument("--experimentos", type=Path, help="Comparar também com Experimentos_R256.zip")
    cli.add_argument("--saida", type=Path, help="Novo CSV para a lista gerada")
    args = cli.parse_args()
    _, grade = grade_espacial(None, ler(DADOS / "recortes.csv"))
    pontos = None
    if args.segmentos:
        refs = pd.read_csv(DADOS / "referencias.csv", usecols=["tile", "sid", "origem"])
        pontos = refs.loc[refs.origem == "pesquisador", ["tile", "sid"]]
    reproduzir(grade, pontos, **vars(args))
