"""Compara a seleção por interseção com a inclusão da faixa lateral de até 3 m.

Use python analise/recortes_vistoria.py a partir do repositório. O argumento
opcional --dados aponta para outra pasta com recortes.csv e triagem.csv.
Os segmentos já passaram pelo corte de altura (> 6 m) em inter e lat.
Cada recorte de 128 x 128 m conta uma vez, mesmo que reúna várias indicações.
"""
import argparse
import csv
from collections import Counter
from pathlib import Path

REGIOES = {"0": "Área 1", "1": "Sagrada Família", "2": "Lomba Grande", "3": "Cristo Rei"}
DADOS = Path(__file__).resolve().parents[1] / "dados"
CAMPOS = ("seg", "cand", "g", "a", "nula", "baixa", "alta", "inter", "lat")


def conferir(condicao, mensagem):
    if not condicao:
        raise ValueError(mensagem)


def ler(arquivo, campos):
    with arquivo.open(encoding="utf-8-sig", newline="") as entrada:
        linhas = csv.DictReader(entrada)
        conferir(set(campos).issubset(linhas.fieldnames or []), f"Colunas ausentes em {arquivo}")
        for numero, linha in enumerate(linhas, 2):
            try:
                valores = {c: int(linha[c]) for c in campos if c != "reg"}
            except (TypeError, ValueError) as erro:
                raise ValueError(f"Contagem ou índice inválido em {arquivo}, linha {numero}") from erro
            conferir(min(valores.values()) >= 0, f"Valor negativo em {arquivo}, linha {numero}")
            yield linha["reg"], valores


def resumir(dados):
    grupos = {reg: Counter() for reg in REGIOES}
    ids, posicoes = set(), set()
    for reg, r in ler(dados / "recortes.csv", ("reg", "tile", "linha", "coluna", *CAMPOS)):
        tile = r["tile"]
        posicao = r["linha"], r["coluna"]
        conferir(reg in grupos, f"Região inválida no recorte {tile}")
        conferir(tile not in ids and posicao not in posicoes, f"Recorte ou posição repetida em {tile}")
        ids.add(tile)
        posicoes.add(posicao)
        conferir(r["g"] + r["a"] == r["cand"] <= r["seg"], f"Candidatos inconsistentes em {tile}")
        conferir(r["nula"] + r["baixa"] + r["alta"] == r["a"], f"Porte inconsistente em {tile}")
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
        conferir(reg in grupos and reg not in conferidas, f"Região inválida ou repetida em triagem.csv: {reg}")
        conferidas.add(reg)
        g = grupos[reg]
        for campo, esperado in referencia.items():
            conferir(g[campo] == esperado, f"Divergência em triagem.csv, região {reg}, coluna {campo}")
        conferir(g["so_i"] + g["ambas"] == g["base"], f"Base inconsistente em {reg}")
        conferir(g["base"] + g["novos"] == g["uniao"] <= g["grade"], f"União inconsistente em {reg}")
        conferir(g["lat_base"] + g["lat_novos"] == g["lat"], f"Faixa lateral inconsistente em {reg}")
    conferir(conferidas == set(grupos), "Faltam regiões ou o total em triagem.csv")
    return grupos


def percentual(n, d):
    return f"{100*n/d:.2f}%".replace(".", ",") if d else "—"


def exibir(grupos):
    nomes = {**REGIOES, "total": "Total"}
    print("Recortes de 128 x 128 m. A base inclui os recortes com ambos os tipos de indicação.")
    print(f"{'Região':17} {'Grade':>6} {'Só inter.':>10} {'Ambas':>7} {'Base':>6} "
          f"{'Só lat.':>8} {'União':>7} {'Acréscimo':>10} {'Só lat./união':>14}")
    for reg, g in grupos.items():
        print(f"{nomes[reg]:17} {g['grade']:6} {g['so_i']:10} {g['ambas']:7} {g['base']:6} "
              f"{g['novos']:8} {g['uniao']:7} {percentual(g['novos'], g['base']):>10} "
              f"{percentual(g['novos'], g['uniao']):>14}")
    print("Só lat. indica o acréscimo absoluto. O acréscimo percentual usa a base como denominador.")
    print("\nSegmentos acima de 6 m. As duas últimas colunas repartem os segmentos laterais.")
    print(f"{'Região':17} {'Inter.':>7} {'Lat.':>6} {'Total':>7} {'Acréscimo':>10} "
          f"{'Na base':>10} {'Em novos recortes':>18}")
    for reg, g in grupos.items():
        print(f"{nomes[reg]:17} {g['inter']:7} {g['lat']:6} {g['pri']:7} "
              f"{percentual(g['lat'], g['inter']):>10} {g['lat_base']:10} {g['lat_novos']:18}")
    total = grupos["total"]
    print(f"Dos {total['novos']} novos recortes, {total['novos_unitarios']} contêm uma única indicação.")
    print(f"Dos segmentos laterais, {percentual(total['lat_base'], total['lat'])} estão na base.")


def escalas(dados):
    """Agrupa a grade em blocos por região e considera todas as origens inteiras."""
    celulas = list(ler(dados / "recortes.csv", ("reg", "linha", "coluna", "inter", "lat")))
    for k in (1, 2, 4):
        for dy in range(k):
            for dx in range(k):
                base, laterais = set(), set()
                for reg, r in celulas:
                    bloco = (reg, (r["linha"] + dy) // k, (r["coluna"] + dx) // k)
                    if r["inter"]:
                        base.add(bloco)
                    if r["lat"]:
                        laterais.add(bloco)
                yield 128*k, dx, dy, len(base), len(laterais - base)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dados", type=Path, default=DADOS, help="Diretório com os dois CSV")
    dados = parser.parse_args().dados
    grupos = resumir(dados)
    exibir(grupos)
    print("\nLado (m), deslocamento em colunas e linhas, base, adicionais, aumento")
    for lado, dx, dy, base, novos in escalas(dados):
        if lado == 128:
            conferir((base, novos) == (grupos["total"]["base"], grupos["total"]["novos"]),
                     "A escala nativa deve reproduzir os totais por recorte")
        print(lado, dx, dy, base, novos, percentual(novos, base))
