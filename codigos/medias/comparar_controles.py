"""Compara o recálculo com as previsões privadas do experimento, segmento a segmento.

Adaptação de comparar_controles_100.py da auditoria da defesa. Os dois
arquivos de entrada permanecem fora do projeto. Nenhum código do ZIP é executado.
"""
import argparse
from hashlib import file_digest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import reproduzir as m
from criterios_tgdi import calibrar, validar_pan
import numpy as np
import pandas as pd

CALCULOS = "ef2c8f49371a23dfb18d5f76238373ecf5c2694f85f11d9016d337c5ae5df499"
PAN = "b665918040c800e37094d5548efa69b010a9ac4575095a24b3efa12b75e67f2e"
METODOS = {"SVM sem TGDI": "M1", "SVM com TGDI": "M2", "TGDI 380": "M3_380", "TGDI RS": "M3_RS"}


def conferir_arquivo(pacote, esperado):
    with pacote.open("rb") as arq:
        m.exigir(file_digest(arq, "sha256").hexdigest() == esperado, "ZIP diferente do acervo verificado")


def ler_controles(arquivo, va, te):
    previsoes = {}
    ids = {}
    for nome, grupo, tab in [("validacao", "V", va), ("et0", "X", te), ("externo", "X", te)]:
        dados = arquivo.read(f"reproducao/controles/{nome}.npz")
        with np.load(BytesIO(dados), allow_pickle=False) as z:
            np.testing.assert_array_equal(z["id"], tab.id)
            np.testing.assert_array_equal(z["y"], tab.y)
            ids[grupo] = z["id"]
            controles = z["pred"]
            for i, prev in enumerate(controles):
                if nome == "validacao":
                    chave = z["codigo"][i], z["ndvi"][i], z["semente"][i], grupo
                elif nome == "et0":
                    chave = "ET", 0, i + 1, grupo
                else:
                    chave = z["codigo"][i], 1, z["semente"][i], grupo
                m.exigir(chave not in previsoes, "Previsão de controle repetida")
                previsoes[chave] = prev
            print(nome, controles.shape, controles.size, "previsões de controle")
    m.conferir_previsoes(previsoes, ids)
    return previsoes


def comparar_qian(arquivo, entrada, bloco, estimativas, indice):
    dados = pd.read_csv(arquivo.open(entrada), na_values=["omitido"]).set_index("id", verify_integrity=True)
    ctrl = dados.loc[bloco.id]
    for coluna in ["uso", "y", "reg"]:
        np.testing.assert_array_equal(ctrl[coluna], bloco[coluna])
    for metodo, coluna in METODOS.items():
        np.testing.assert_array_equal(estimativas[metodo][indice], ctrl[coluna].to_numpy(dtype=int))
    print(entrada, "•", len(bloco), "segmentos •", len(METODOS), "métodos conferidos")


def executar(pacote, pan, processos, somente_assinatura=False):
    conferir_arquivo(pacote, CALCULOS)
    if pan:
        conferir_arquivo(pan, PAN)
    tr, va, te, _ = m.preparar()
    with ZipFile(pacote) as arquivo, TemporaryDirectory() as tmp:
        controles = ler_controles(arquivo, va, te)
        if somente_assinatura:
            return
        dados = arquivo.read("reproducao/tgdi/atributos.csv")
        atrib = Path(tmp) / "atributos.csv"
        atrib.write_bytes(dados)
        tabela = m.ler(atrib)
        validar_pan(tabela)
        corte, grade = calibrar(tr.merge(tabela[["id", "tgdi"]], on="id", validate="one_to_one"))
        m.exigir(round(corte, 2) == 486.29, "A calibração original diverge da defesa")
        print(len(grade), "limiares avaliados no treino • melhor F1-macro com", corte)
        comp = m.comparar_tgdi(atrib, tr, va, te)
        comparar_qian(arquivo, "reproducao/controles/previsoes.csv", te, comp, 1)
        if pan:
            with ZipFile(pan) as arq:
                m.exigir(arq.read("dados/atributos.csv") == dados, "Os arquivos de atributos diferem")
                referencia = m.ler(arq.open("resultados/limiares_treino.csv"))
                pd.testing.assert_frame_equal(grade, referencia, check_exact=True)
                print("Todos os limiares e valores de F1-macro conferem com o arquivo PAN")
                for i, bloco in enumerate([va, te]):
                    comparar_qian(arq, "resultados/previsoes.csv", bloco, comp, i)
        pred = m.ajustar(processos)
        m.exigir(controles.keys() == pred.keys(), "O conjunto de previsões diverge dos controles")
        for chave, prev in controles.items():
            np.testing.assert_array_equal(prev, pred[chave], err_msg=str(chave))
        m.verificar(pred, atrib)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pacote", type=Path, help="Calculos_teste_externo_100_execucoes.zip")
    parser.add_argument("--pan", type=Path, help="TGDI_RS_PAN_codigo_e_resultados.zip")
    parser.add_argument("--processos", type=int, choices=range(1, 5), default=2)
    parser.add_argument("--somente-assinatura", action="store_true",
                        help="Conferir o SHA-256 diretamente dos três NPZ sem treinar os modelos")
    op = parser.parse_args()
    executar(op.pacote, op.pan, op.processos, op.somente_assinatura)
