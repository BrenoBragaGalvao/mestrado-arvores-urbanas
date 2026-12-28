"""Sensibilidade do filtro (slide 18). Adaptação do ensaio arquivado."""

from collections import Counter
from pathlib import Path
import argparse
import csv
from tgdm import classify, MODEL

DADOS = Path(__file__).resolve().parents[2] / "dados"


def ler(nome):
    with (DADOS / nome).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def validacao(segmentos):
    import pandas as pd

    tiles = {int(r["tile"]) for r in ler("recortes.csv") if r["uso"] == "V"}
    tabela = pd.read_parquet(segmentos, columns=["tile", "id", "ndvi", "nir_g", "exg"])
    area = tabela[tabela.tile.isin(tiles)].copy()
    assert len(tiles) == area.tile.nunique() == 78 and len(area) == 14424
    area["id"] = area.id.astype(str)
    return area.to_dict("records")


NIR = (0.7, 0.8, 0.9)
EXG = (0.4, 0.5, 0.6)


def agrupar(area):
    """Guarda só a quantidade por combinação dos limites atingidos."""
    return Counter(
        (
            int(r["ndvi"] >= MODEL["ndvi_min"]),
            sum(r["nir_g"] >= limiar for limiar in NIR),
            sum(r["exg"] >= limiar for limiar in EXG),
        )
        for r in area
    )


def contagens(area):
    grupos = {}
    for r in ler("filtro_validacao.csv"):
        chave = tuple(int(r[k]) for k in ("ndvi_ok", "n_nir", "n_exg"))
        assert chave not in grupos and int(r["segmentos"]) > 0
        assert chave[0] in (0, 1) and all(0 <= n <= 3 for n in chave[1:])
        grupos[chave] = int(r["segmentos"])
    assert sum(grupos.values()) == 14424
    if area is not None:
        assert agrupar(area) == grupos
    return grupos


def passou(r, nir, exg):
    return (
        float(r["ndvi"]) >= MODEL["ndvi_min"]
        and float(r["nir_g"]) >= nir
        and float(r["exg"]) >= exg
    )


def f1(y, p, classe):
    acertos = sum(a == b == classe for a, b in zip(y, p))
    return 2 * acertos / (y.count(classe) + p.count(classe))


def medir(area=None):
    refs = [
        r for r in ler("referencias.csv") if r["reg"] == "0" and r["uso"] in ("T", "V")
    ]
    treino = [r for r in refs if r["uso"] == "T"]
    val = [r for r in refs if r["uso"] == "V"]
    assert (len(treino), len(val)) == (370, 86)
    if area is not None:
        assert len(area) == 14424
        por_id = {r["id"]: r for r in area}
        assert len(por_id) == len(area)
        assert all(
            abs(float(r[c]) - float(por_id[r["id"]][c])) < 1e-12
            for r in val
            for c in ("ndvi", "nir_g", "exg")
        )
    base = {r["id"] for r in treino if passou(r, 0.8, 0.5)}
    assert len(base) == 365
    assert all(passou(r, 0.8, 0.5) for r in val)
    # Todas as referências de validação passam na regra original. As variantes
    # podem retirar exemplos, mantendo o mesmo modelo nas referências restantes.
    classes = [classify(r)[1] for r in val]
    assert set(classes) == {"arvore", "graminea"}
    y = ["arvore" if r["y"] == "1" else "graminea" for r in val]
    grupos = contagens(area)
    for i, nir in enumerate(NIR, 1):
        for j, exg in enumerate(EXG, 1):
            candidatos = sum(
                n for (ok, a, b), n in grupos.items() if ok and a >= i and b >= j
            )
            if area is not None:
                assert candidatos == sum(passou(r, nir, exg) for r in area)
            assert base == {r["id"] for r in treino if passou(r, nir, exg)}
            p = [c if passou(r, nir, exg) else "excluido" for c, r in zip(classes, val)]
            n = sum(a == b for a, b in zip(y, p))
            macro = (f1(y, p, "arvore") + f1(y, p, "graminea")) / 2
            yield [
                nir,
                exg,
                len(base),
                candidatos,
                len(y) - p.count("excluido"),
                n,
                round(n / len(y), 6),
                round(macro, 6),
                " ".join(r["id"] for r, c in zip(val, p) if c == "excluido"),
            ]


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O.")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--segmentos",
        type=Path,
        help="out/segmentos.parquet de Dados_espaciais_R256.zip",
    )
    args = cli.parse_args()
    tabela = list(medir(validacao(args.segmentos) if args.segmentos else None))
    print("NIR ExG treino candidatos referências acertos acurácia F1-macro excluída")
    for row in tabela:
        print(*row)
    assert len(tabela) == 9
    assert [r[5] for r in tabela] == [80, 80, 79] * 3
    assert tabela[3][3] - tabela[4][3] == 32
