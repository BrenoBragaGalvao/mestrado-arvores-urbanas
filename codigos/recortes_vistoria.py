"""Triagem por região dos slides 37, 53 e 54. Ver codigos/README.md."""

import argparse
import csv
from collections import Counter
from pathlib import Path

REGIOES = {
    "0": "Área 1",
    "1": "Sagrada Família",
    "2": "Lomba Grande",
    "3": "Cristo Rei",
}
DADOS = Path(__file__).resolve().parents[1] / "dados"
CAMPOS = ("seg", "cand", "g", "a", "nula", "baixa", "alta", "inter", "lat")


def conferir(condicao, mensagem):
    if not condicao:
        raise ValueError(mensagem)


def ler(arquivo, campos):
    with arquivo.open(encoding="utf-8-sig", newline="") as entrada:
        linhas = csv.DictReader(entrada)
        conferir(
            set(campos).issubset(linhas.fieldnames or []),
            f"Colunas ausentes em {arquivo}",
        )
        for numero, linha in enumerate(linhas, 2):
            try:
                valores = {c: int(linha[c]) for c in campos if c != "reg"}
            except (TypeError, ValueError) as erro:
                raise ValueError(
                    f"Contagem ou índice inválido em {arquivo}, linha {numero}"
                ) from erro
            conferir(
                min(valores.values()) >= 0,
                f"Valor negativo em {arquivo}, linha {numero}",
            )
            yield linha["reg"], valores


def resumir(dados):
    grupos = {reg: Counter() for reg in REGIOES}
    ids, posicoes = set(), set()
    for reg, r in ler(
        dados / "recortes.csv", ("reg", "tile", "linha", "coluna", *CAMPOS)
    ):
        tile = r["tile"]
        posicao = r["linha"], r["coluna"]
        conferir(reg in grupos, f"Região inválida no recorte {tile}")
        conferir(
            tile not in ids and posicao not in posicoes,
            f"Recorte ou posição repetida em {tile}",
        )
        ids.add(tile)
        posicoes.add(posicao)
        conferir(
            r["g"] + r["a"] == r["cand"] <= r["seg"],
            f"Candidatos inconsistentes em {tile}",
        )
        conferir(
            r["nula"] + r["baixa"] + r["alta"] == r["a"],
            f"Porte inconsistente em {tile}",
        )
        conferir(r["inter"] + r["lat"] <= r["alta"], f"Triagem inconsistente em {tile}")

        grupo = grupos[reg]
        grupo.update({c: r[c] for c in CAMPOS})
        grupo["pri"] += r["inter"] + r["lat"]
        tem_i, tem_l = r["inter"] > 0, r["lat"] > 0
        grupo["grade"] += 1
        grupo["base"] += tem_i
        grupo["ambas"] += tem_i and tem_l
        grupo["so_i"] += tem_i and not tem_l
        grupo["novos"] += tem_l and not tem_i
        grupo["uniao"] += tem_i or tem_l
        grupo["lat_base" if tem_i else "lat_novos"] += r["lat"]
        grupo["novos_unitarios"] += not tem_i and r["lat"] == 1

    conferir(ids == set(range(5698)), "A grade deve conter os recortes 0 a 5697")
    grupos["total"] = sum(grupos.values(), Counter())
    conferidas = set()
    for reg, referencia in ler(dados / "triagem.csv", ("reg", *CAMPOS, "pri")):
        conferir(
            reg in grupos and reg not in conferidas,
            f"Região inválida ou repetida em triagem.csv: {reg}",
        )
        conferidas.add(reg)
        g = grupos[reg]
        for campo, esperado in referencia.items():
            conferir(
                g[campo] == esperado,
                f"Divergência em triagem.csv, região {reg}, coluna {campo}",
            )
        conferir(g["so_i"] + g["ambas"] == g["base"], f"Base inconsistente em {reg}")
        conferir(
            g["base"] + g["novos"] == g["uniao"] <= g["grade"],
            f"União inconsistente em {reg}",
        )
        conferir(
            g["lat_base"] + g["lat_novos"] == g["lat"],
            f"Faixa lateral inconsistente em {reg}",
        )
    conferir(conferidas == set(grupos), "Faltam regiões ou o total em triagem.csv")
    return grupos


def percentual(n, d):
    return f"{100 * n / d:.2f}%".replace(".", ",") if d else "—"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dados", type=Path, default=DADOS, help="Diretório com os dois CSV"
    )
    grupos = resumir(parser.parse_args().dados)
    print(
        "Região | Interseções | Laterais | Prioritários | % dos arbóreos acima de 6 m"
    )
    for reg, nome in REGIOES.items():
        g = grupos[reg]
        print(
            nome,
            g["inter"],
            g["lat"],
            g["pri"],
            percentual(g["pri"], g["alta"]),
            sep=" | ",
        )
    total = grupos["total"]
    conferir(
        (total["inter"], total["lat"], total["pri"]) == (7374, 4290, 11664),
        "Confira os totais do slide 53",
    )
    proporcao = 100 * total["lat"] / total["pri"]
    print(f"Parcela lateral entre os prioritários {proporcao:.1f}%".replace(".", ","))
