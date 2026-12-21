"""Sensibilidade do F1-macro externo à seleção dos recortes de teste.

Execute python analise/incerteza.py --csv resultados.csv. Cada linha informa
uma estimativa ou diferença de F1-macro. Os dois contrastes subtraem da
pontuação do Extra Trees com NDVI a da SVM RBF com NDVI ou a do Extra Trees
sem NDVI como atributo. O filtro de vegetação é o mesmo nas três variantes.

O bootstrap mantém os modelos e as três regiões fixos. Descreve a variação
ao sortear recortes dentro de cada destino. Não inclui a incerteza de treino,
dos rótulos ou da transferência para regiões novas. Recortes vizinhos podem
permanecer correlacionados.
"""
import argparse
from pathlib import Path

if __package__:
    from . import verificar as v
else:
    import verificar as v

import numpy as np
import pandas as pd

SEMENTE = 2026
REPLICAS = 10_000
REGIOES = {1: "Sagrada Família", 2: "Lomba Grande", 3: "Cristo Rei"}
MODELOS = (("ET", 1), ("SVM", 1), ("ET", 0))
INDICADORES = ("F1_ET_NDVI", "ET_NDVI_menos_SVM_NDVI", "ET_NDVI_menos_ET_sem_NDVI")


def prever():
    """Ajusta cada configuração uma só vez e confere as matrizes publicadas."""
    r = v.ler("referencias")
    v.referencias(r, v.ler("recortes"))
    treino = r[r.passa & (r.uso == "T")]
    teste = r[r.passa & (r.uso == "X")].copy()
    parametros = v.ler("parametros").set_index(["k", "ndvi"])
    controle = v.ler("classificacao").set_index(["k", "j", "grupo"])
    previsoes = []
    for k, j in MODELOS:
        cols = v.ATRIBUTOS[:2+j]
        modelo = v.ajustar(k, parametros.loc[(k, j), "params"], treino, cols)
        p = modelo.predict(teste[cols].to_numpy())
        previsoes.append(p)
        for g in [*REGIOES, "X"]:
            sel = (teste.uso == "X") if g == "X" else (teste.reg == g)
            matriz = np.bincount(2 * teste.y[sel].to_numpy() + p[sel], minlength=4)
            esperado = controle.loc[(k, j, str(g)), ["tn", "fp", "fn", "tp"]]
            np.testing.assert_array_equal(matriz, esperado, err_msg=f"{k}/{j}/{g}")
    return teste, np.column_stack(previsoes)


def por_recorte(teste, previsoes):
    """Codifica cada segmento como TN, FP, FN ou TP para os três modelos."""
    recortes, indice = np.unique(teste.tile, return_inverse=True)
    matrizes = np.zeros((len(recortes), len(MODELOS), 4), dtype=np.int64)
    for i, p in enumerate(previsoes.T):
        np.add.at(matrizes[:, i], (indice, 2 * teste.y.to_numpy() + p), 1)
    return matrizes


def sortear(matrizes, rng):
    """Cada recorte sorteado contribui com todos os segmentos em todos os modelos."""
    n = len(matrizes)
    indices = rng.integers(n, size=(REPLICAS, n))
    # O peso de um recorte é o número de vezes em que aparece na réplica.
    pesos = np.zeros_like(indices)
    np.add.at(pesos, (np.arange(REPLICAS)[:, None], indices), 1)
    return (pesos @ matrizes.reshape(n, -1)).reshape(REPLICAS, len(MODELOS), 4)


def medidas(matrizes):
    """Calcula o F1-macro de cada modelo e as duas diferenças pareadas."""
    tn, fp, fn, tp = matrizes.transpose(2, 0, 1)
    # A validade depende só dos rótulos. Aplica-se a mesma máscara aos três modelos.
    ambas = ((tn + fp)[:, 0] > 0) & ((tp + fn)[:, 0] > 0)
    tn, fp, fn, tp = matrizes[ambas].transpose(2, 0, 1)
    f1_g = 2 * tn / (2 * tn + fp + fn)
    f1_a = 2 * tp / (2 * tp + fp + fn)
    et, svm, sem_ndvi = ((f1_g + f1_a) / 2).T
    return np.column_stack((et, et - svm, et - sem_ndvi))


def resumir(nome, matrizes, sorteios, erros, omissoes=None):
    """Resume o bootstrap e as exclusões, sempre com os mesmos modelos fixos."""
    total = matrizes.sum(axis=0)
    observado = medidas(total[None])[0]
    amostras = medidas(sorteios)
    validas = len(amostras)
    p025, p975 = np.percentile(amostras, [2.5, 97.5], axis=0, method="linear")
    sem_recorte = medidas(total - matrizes)
    v.conferir(len(sem_recorte) == len(matrizes), "Exclusão deixou só uma classe")
    et, svm = erros[:, :2].T
    resultado = pd.DataFrame({
        "regiao": nome, "indicador": INDICADORES, "estimativa": observado,
        "p025": p025, "p975": p975, "recortes": len(matrizes), "segmentos": len(erros),
        "replicas": REPLICAS, "validas": validas, "sem_duas_classes": REPLICAS - validas,
        "fracao_sem_duas_classes": (REPLICAS - validas) / REPLICAS,
        "min_sem_um_recorte": sem_recorte.min(axis=0),
        "max_sem_um_recorte": sem_recorte.max(axis=0),
        "inversoes_de_sinal_sem_um_recorte": ((sem_recorte * observado) < 0).sum(axis=0),
        "recortes_com_gramineas": (matrizes[:, 0, :2].sum(axis=1) > 0).sum(),
        "recortes_com_arvores": (matrizes[:, 0, 2:].sum(axis=1) > 0).sum(),
        "acertos_comuns_et_svm": (~et & ~svm).sum(),
        "erros_comuns_et_svm": (et & svm).sum(),
        "erros_so_et": (et & ~svm).sum(), "erros_so_svm": (~et & svm).sum(),
        "semente": SEMENTE,
    })
    if omissoes is not None:
        for coluna, omitida in zip(("sem_sagrada_familia", "sem_lomba_grande", "sem_cristo_rei"),
                                    omissoes, strict=True):
            resultado[coluna] = medidas((total - omitida)[None])[0]
    return resultado


def analisar():
    teste, previsoes = prever()
    erros = previsoes != teste.y.to_numpy()[:, None]
    rng = np.random.Generator(np.random.PCG64(SEMENTE))
    matrizes, sorteios, regioes = [], [], []
    for reg, nome in REGIOES.items():
        sel = (teste.reg == reg).to_numpy()
        m = por_recorte(teste[sel], previsoes[sel])
        s = sortear(m, rng)
        regioes.append(resumir(nome, m, s, erros[sel]))
        matrizes.append(m)
        sorteios.append(s)
    # Somamos as matrizes antes de calcular F1. Uma réplica de uma só classe
    # em uma região ainda contribui para o conjunto se este contiver ambas.
    conjunto = resumir("Conjunto", np.concatenate(matrizes), sum(sorteios), erros,
                       [m.sum(axis=0) for m in matrizes])
    return pd.concat([conjunto, *regioes], ignore_index=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--csv", type=Path, help="Caminho para a tabela completa em CSV")
    args = cli.parse_args()
    tabela = analisar()
    print(f"Bootstrap pareado por recorte e região. {REPLICAS} réplicas, semente {SEMENTE}.")
    print("Percentis de 2,5% e 97,5% entre as réplicas com ambas as classes de referência.")
    print(tabela[["regiao", "indicador", "estimativa", "p025", "p975", "sem_duas_classes",
                  "min_sem_um_recorte", "max_sem_um_recorte"]].to_string(index=False, float_format="%.6f"))
    print(tabela.loc[tabela.regiao == "Conjunto",
                     ["indicador", "sem_sagrada_familia", "sem_lomba_grande", "sem_cristo_rei",
                      "inversoes_de_sinal_sem_um_recorte"]]
          .to_string(index=False, float_format="%.6f"))
    print(tabela.loc[tabela.indicador == "F1_ET_NDVI",
                     ["regiao", "recortes_com_gramineas", "recortes_com_arvores",
                      "acertos_comuns_et_svm", "erros_comuns_et_svm",
                      "erros_so_et", "erros_so_svm"]].to_string(index=False))
    if args.csv:
        tabela.to_csv(args.csv, index=False)


if __name__ == "__main__":
    main()
