"""Recria e confere a seleção pública dos atributos do TGDI a partir do CSV integral."""

import argparse
import csv
from io import StringIO
from pathlib import Path

import reproduzir as m
from criterios_tgdi import validar_pan
import numpy as np
import pandas as pd


def selecionar(origem, grupos):
    completo = m.ler_tgdi(origem)
    validar_pan(completo.reset_index())
    ids = pd.concat([grupo.id for grupo in grupos], ignore_index=True)
    m.exigir(len(ids) == 894 and ids.is_unique, "Partições diferentes da defesa")
    esperado = completo.loc[ids, m.COLUNAS_TGDI[1:]]

    # Mantém cada decimal como foi escrito na extração, sem arredondar na saída.
    with origem.open(encoding="utf-8", newline="") as arquivo:
        linhas = {int(item["id"]): item for item in csv.DictReader(arquivo)}
    saida = StringIO()
    escritor = csv.writer(saida, lineterminator="\n")
    escritor.writerow(m.COLUNAS_TGDI)
    for chave in ids:
        escritor.writerow([linhas[chave][col] for col in m.COLUNAS_TGDI])
    texto = saida.getvalue()
    gerado = m.ler(StringIO(texto)).set_index("id", verify_integrity=True)
    pd.testing.assert_frame_equal(gerado, esperado, check_exact=True)
    return texto.encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origem", type=Path, help="atributos.csv das quatro regiões")
    parser.add_argument("--saida", type=Path, help="Gravar em um arquivo novo em vez de comparar")
    args = parser.parse_args()
    grupos = m.preparar()[:3]
    dados = selecionar(args.origem, grupos)
    if args.saida:
        with args.saida.open("xb") as arquivo:
            arquivo.write(dados)
        print("Gravada a seleção de 894 referências em", args.saida)
        return

    publico = (m.DADOS / "tgdi.csv").read_bytes().replace(b"\r\n", b"\n")
    m.exigir(dados == publico, "A seleção difere de dados/tgdi.csv")
    integrais = m.comparar_tgdi(args.origem, *grupos)
    reduzidas = m.comparar_tgdi(None, *grupos)
    total = 0
    for metodo in integrais:
        for original, atual in zip(integrais[metodo], reduzidas[metodo], strict=True):
            np.testing.assert_array_equal(original, atual)
            total += len(atual)
    m.exigir(total == 2116, "Quantidade de previsões divergente")
    print("As 894 linhas públicas e as 2.116 previsões conferem com os dados integrais.")


if __name__ == "__main__":
    main()
