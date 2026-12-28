"""Reproduz as médias da defesa a partir dos atributos por segmento, sem rede."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path

for chave in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[chave] = "1"

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import ExtraTreesClassifier, HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

DADOS = Path(__file__).resolve().parents[2] / "dados"
MODELOS = {
    "ET": ExtraTreesClassifier, "HGB": HistGradientBoostingClassifier, "NB": GaussianNB,
    "SVM": SVC, "KNN": KNeighborsClassifier, "RF": RandomForestClassifier,
    "LR": LogisticRegression, "Dummy": DummyClassifier,
}
COLUNAS = ["brilho", "bordas", "ndvi"]
ATRIBUTOS_QIAN = ["R", "G", "B", "N", "PAN", "brilho5", "amplitude", "ndvi_q", "ndwi", "canny_pan"]
COLUNAS_TGDI = ["id", *ATRIBUTOS_QIAN, "tgdi"]
SHA_TGDI_ORIGINAL = "6d29147ca8f87b04cb9f9a686516230e1f7ddf73728e988970990b2877e1c7e1"
SHA_TGDI_PUBLICO = "6bc642c819bc956363ed828b7710bd39b3fab61683fadda9b240297a8760b9d0"
# Calculado dos três NPZ originais, sem treinar os modelos de reprodução.
SHA_PREVISOES = "6acefaebc6beff1dd0644b6ce4608396a52a1ad01971959317732bf9bb6d15ed"
REGIOES = ["Área 1", "Sagrada Família", "Lomba Grande", "Cristo Rei"]
# Controles da defesa, usados somente depois de calcular as previsões.
VALIDACAO = {
    "ET": (.8474, .8883), "HGB": (.8295, .8697), "NB": (.8516, .8390),
    "SVM": (.8605, .8106), "KNN": (.8097, .8345), "RF": (.8447, .8259),
    "LR": (.8345, .7417), "Dummy": (.4379, .4379),
}
EXTERNO = {
    "SVM": (.9300, .8930, .8826, .8877), "LR": (.9029, .8341, .9092, .8626),
    "ET": (.9150, .8734, .8503, .8610), "KNN": (.9007, .8311, .9078, .8599),
    "NB": (.9029, .8439, .8528, .8482), "HGB": (.9052, .8581, .8324, .8443),
    "RF": (.9068, .8670, .8256, .8437), "Dummy": (.8036, .4018, .5000, .4456),
}
MATRIZES = [
    (17.52, 1.48, 5.63, 61.37, .8883), (17.14, 4.86, 8.86, 111.14, .8281),
    (42.25, 13.75, .19, 113.81, .9002), (5.32, 3.68, 6.32, 115.68, .7369),
]
COMPARACAO = {
    "SVM sem TGDI": (.7674, .7032, .7743, .6598),
    "SVM com TGDI": (.6744, .6221, .7743, .6570),
    "TGDI 380": (.3605, .3562, .4334, .4315),
    "TGDI RS": (.7093, .6124, .7788, .6858),
    "Extra Trees sem NDVI": (.8838, .8474, .8933, .8341),
    "Extra Trees com NDVI": (.9173, .8883, .9150, .8610),
}


def exigir(condicao, texto):
    if not condicao:
        raise ValueError(texto)


def ler(arquivo):
    return pd.read_csv(arquivo, float_precision="round_trip")


def preparar(referencias=None):
    r = ler(referencias or DADOS / "referencias.csv")
    if referencias:
        pd.testing.assert_frame_equal(r, ler(DADOS / "referencias.csv"), check_exact=True)
    cfg = ler(DADOS / "parametros.csv")
    p = ler(DADOS / "percentis.csv")
    corte = p.loc[p.regra == .015, "corte"].item()
    exigir(round(corte, 4) == .2778, "Corte do NDVI inesperado")
    exigir(r.id.is_unique and (r.id == r.tile * 10000 + r.sid).all(), "Identificadores inválidos")
    incluir = (r.ndvi >= corte) & (r.nir_g >= .80) & (r.exg >= .50)
    np.testing.assert_array_equal(incluir, r.passa)
    r = r[incluir]
    exigir(r.y.isin([0, 1]).all() and np.isfinite(r[COLUNAS]).all().all(), "Classes ou atributos inválidos")
    grupos = {(reg, uso): (len(b), b.tile.nunique(), int(b.y.sum()))
              for (reg, uso), b in r.groupby(["reg", "uso"])}
    exigir(grupos == {(0, "T"): (365, 167, 187), (0, "V"): (86, 37, 67),
                       (0, "E"): (188, 61, 131), (1, "X"): (142, 50, 120),
                       (2, "X"): (170, 50, 114), (3, "X"): (131, 47, 122)},
           "Divisão diferente do slide 9")
    exigir(r.groupby("tile").uso.nunique().max() == 1, "Recorte associado a mais de uma partição")
    pares = {(k, j) for k in MODELOS for j in [0, 1]}
    exigir(len(cfg) == len(pares) and set(zip(cfg.k, cfg.ndvi)) == pares, "Configurações incompletas")
    params = {(linha.k, linha.ndvi): json.loads(linha.params) for linha in cfg.itertuples()}
    return r[r.uso == "T"], r[r.uso == "V"], r[r.uso == "X"], params


def lote(sementes, referencias=None):
    treino, validacao, externo, params = preparar(referencias)
    blocos = {"V": validacao, "X": externo}
    for (codigo, ndvi), config in params.items():
        cols = COLUNAS[:2 + ndvi]
        x = treino[cols].to_numpy()
        testes = {"V": blocos["V"][cols].to_numpy()}
        if ndvi or codigo == "ET":
            testes["X"] = blocos["X"][cols].to_numpy()
        for s in sementes:
            opcoes = config.copy()
            escala = opcoes.pop("escala", False)
            if codigo not in ("KNN", "NB"):
                opcoes["random_state"] = s
            modelo = MODELOS[codigo](**opcoes)
            if escala:
                modelo = make_pipeline(StandardScaler(), modelo)
            modelo.fit(x, treino.y.to_numpy())
            for g, xt in testes.items():
                yield (codigo, ndvi, s, g), modelo.predict(xt).astype(np.int8)


def executar_lote(sementes, referencias=None):
    return list(lote(sementes, referencias))


def ajustar(processos, referencias=None):
    exigir(1 <= processos <= 4, "Escolha de 1 a 4 processos")
    grupos = [range(1 + i, 101, processos) for i in range(processos)]
    if processos == 1:
        pred = dict(lote(grupos[0], referencias))
    else:
        with ProcessPoolExecutor(max_workers=processos) as pool:
            pred = {k: v for itens in pool.map(executar_lote, grupos, [referencias] * processos) for k, v in itens}
    exigir(len(pred) == 2500, "Previsões incompletas")
    return pred


def conferir_previsoes(pred, ids):
    """Verifica também trocas de previsões que preservariam as métricas agregadas."""
    h = hashlib.sha256()
    total = 0
    for chave in sorted(pred):
        codigo, ndvi, semente, grupo = chave
        ordem = np.asarray(ids[grupo], dtype="<i8")
        vetor = np.asarray(pred[chave])
        exigir(vetor.shape == ordem.shape and np.isin(vetor, [0, 1]).all(),
               f"Vetor de previsões inválido em {chave}")
        h.update(f"{codigo}|{ndvi}|{semente}|{grupo}|{len(ordem)}\n".encode("ascii"))
        h.update(ordem.tobytes())
        h.update(vetor.astype(np.int8, copy=False).tobytes())
        total += len(vetor)
    exigir(len(pred) == 2500 and total == 536300, "Conjunto de previsões incompleto")
    resumo = h.hexdigest()
    exigir(resumo == SHA_PREVISOES,
           f"As previsões individuais ou a ordem dos IDs divergem do controle, "
           f"mesmo que as médias coincidam. SHA-256 obtido {resumo}")
    print("536.300 previsões em 2.500 vetores conferidas com o SHA-256 dos controles", resumo)


def metricas(y, p):
    """Devolve acurácia, precisão macro, revocação macro, F1-macro, GG, GA, AG e AA."""
    exigir(y.shape == p.shape and np.isin(p, [0, 1]).all(), "Previsão inválida")
    gg, ga, ag, aa = [int(x) for x in np.bincount(2 * y + p, minlength=4)]

    def div(a, b):
        return a / b if b else 0.

    return np.array([(gg + aa) / len(y),
                     (div(gg, gg + ag) + div(aa, aa + ga)) / 2,
                     (div(gg, gg + ga) + div(aa, aa + ag)) / 2,
                     div(gg, 2 * gg + ga + ag) + div(aa, 2 * aa + ga + ag),
                     gg, ga, ag, aa])


def conferir(titulo, calculado, esperado, casas=4):
    arredondados = [round(float(x), casas) for x in calculado]
    exigir(arredondados == list(esperado), f"{titulo} diverge da defesa. Obtido {arredondados}")
    valores = "   ".join(f"{x:.{casas}f}".replace(".", ",") for x in calculado)
    print(f"{titulo:<26} {valores}")


def ler_tgdi(caminho=None):
    """Valida a seleção pública ou o CSV integral de uma extração das quatro áreas."""
    if caminho is None:
        # Um clone no Windows pode converter as quebras de linha do Git para CRLF.
        dados = (DADOS / "tgdi.csv").read_bytes().replace(b"\r\n", b"\n")
        esperado = SHA_TGDI_PUBLICO
    else:
        dados = caminho.read_bytes()
        esperado = SHA_TGDI_ORIGINAL
    exigir(hashlib.sha256(dados).hexdigest() == esperado, "SHA-256 dos atributos TGDI divergente")
    return ler(BytesIO(dados)).set_index("id", verify_integrity=True)


def comparar_tgdi(caminho, treino, validacao, externo):
    """Repete apenas os métodos da tabela do slide 41 aplicados ao RS."""
    atributos = ler_tgdi(caminho)
    tr, va, te = [atributos.loc[b.id] for b in (treino, validacao, externo)]
    for b in (tr, va, te):
        exigir(np.isfinite(b[ATRIBUTOS_QIAN + ["tgdi"]]).all().all(), "Atributos TGDI inválidos")
        exigir(not b.tgdi.eq(380).any(), "A tabela da defesa não atribui classe ao empate em 380")
    y = treino.y.to_numpy()
    x = np.unique(tr.tgdi)
    cortes = np.r_[x[0], (x[:-1] + x[1:]) / 2, np.nextafter(x[-1], np.inf)]
    esc = [metricas(y, (tr.tgdi.to_numpy() < c).astype(int))[3] for c in cortes]
    corte = cortes[np.argmax(esc)]
    exigir(len(cortes) == 366 and round(corte, 2) == 486.29, "A calibração do TGDI diverge da defesa")
    print(f"Slide 42 | {len(cortes)} limiares no treino da Área 1, corte {corte:.2f}".replace(".", ","))
    resultados = {}
    for nome, cols in [("SVM sem TGDI", ATRIBUTOS_QIAN), ("SVM com TGDI", ATRIBUTOS_QIAN + ["tgdi"])]:
        m = SVC(C=1_000_000, kernel="rbf", gamma=1e-5).fit(tr[cols].to_numpy(), y)
        resultados[nome] = [m.predict(b[cols].to_numpy()) for b in (va, te)]
    for nome, limiar in [("TGDI 380", 380), ("TGDI RS", corte)]:
        resultados[nome] = [(b.tgdi.to_numpy() < limiar).astype(int) for b in (va, te)]
    return resultados


def verificar(pred, atributos=None, referencias=None):
    treino, val, te, _ = preparar(referencias)

    def media(codigo, ndvi, grupo, regiao=None):
        bloco = val if grupo == "V" else te
        mask = np.ones(len(bloco), dtype=bool) if regiao is None else bloco.reg.to_numpy() == regiao
        y = bloco.y.to_numpy()[mask]
        valores = [metricas(y, pred[codigo, ndvi, s, grupo][mask]) for s in range(1, 101)]
        return np.mean(valores, axis=0)

    print("Slide 20 | F1-macro na validação, sem NDVI e com NDVI")
    for k, alvo in VALIDACAO.items():
        conferir(k, [media(k, j, "V")[3] for j in (0, 1)], alvo)
    print("Slides 21 e 22 | Acurácia, precisão macro, revocação macro e F1-macro externos")
    for k, alvo in EXTERNO.items():
        conferir(k, media(k, 1, "X")[:4], alvo)
    print("Slides 23 e 24 | GG, GA, AG, AA e F1-macro")
    for i, (nome, alvo) in enumerate(zip(REGIOES, MATRIZES)):
        m = media("ET", 1, "X", i) if i else media("ET", 1, "V")
        conferir(nome, m[4:], alvo[:4], 2)
        conferir("F1-macro", [m[3]], [alvo[4]])
    print("Slides 41 e 46 | Acurácia e F1-macro na validação e no teste externo")
    tabela = {}
    for j, nome in enumerate(["Extra Trees sem NDVI", "Extra Trees com NDVI"]):
        tabela[nome] = np.hstack([media("ET", j, g)[[0, 3]] for g in ("V", "X")])
    for nome, (v, x) in comparar_tgdi(atributos, treino, val, te).items():
        tabela[nome] = np.hstack([metricas(val.y.to_numpy(), v)[[0, 3]],
                                   metricas(te.y.to_numpy(), x)[[0, 3]]])
    for nome, linha in tabela.items():
        conferir(nome, linha, COMPARACAO[nome])
    sem = tabela["Extra Trees sem NDVI"][2]
    com = tabela["Extra Trees com NDVI"][2]
    conferir("Ganho NDVI (p.p.)", [100 * (com - sem)], [2.17], 2)
    tgdi = tabela["TGDI RS"][2]
    conferir("Ganhos sobre TGDI (p.p.)", [100 * (sem - tgdi), 100 * (com - tgdi)], [11.45, 13.62], 2)
    conferir_previsoes(pred, {"V": val.id, "X": te.id})
    print("As médias calculadas conferem nas casas exibidas pela defesa.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--processos", type=int, choices=range(1, 5), default=2)
    parser.add_argument("--atributos-tgdi", type=Path, help="Usar o atributos.csv integral no lugar de dados/tgdi.csv")
    parser.add_argument("--referencias", type=Path, help="Referências com atributos recalculados")
    args = parser.parse_args()
    verificar(ajustar(args.processos, args.referencias), args.atributos_tgdi, args.referencias)
