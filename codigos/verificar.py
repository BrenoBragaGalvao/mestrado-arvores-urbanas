"""Confere uma execução de controle e os totais da triagem. Para médias, use medias/reproduzir.py."""
import argparse
import json
import os
from pathlib import Path

for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier, HistGradientBoostingClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier

DADOS = Path(__file__).resolve().parents[1] / "dados"
MODELOS = dict(LR=LogisticRegression, KNN=KNeighborsClassifier, ET=ExtraTreesClassifier,
               HGB=HistGradientBoostingClassifier, SVM=SVC, NB=GaussianNB,
               RF=RandomForestClassifier, Dummy=DummyClassifier)
ATRIBUTOS = ["brilho", "bordas", "ndvi"]


def ler(nome):
    return pd.read_csv(DADOS / (nome + ".csv"), float_precision="round_trip")


def conferir(condicao, mensagem):
    if not condicao:
        raise ValueError(mensagem)


def referencias(r, tab):
    """Confere a origem, a unidade de análise e a divisão espacial do slide 9."""
    conferir(r.id.is_unique and (r.id == r.tile * 10000 + r.sid).all(),
             "Identificadores de segmentos inválidos ou repetidos")
    conferir(r.y.isin([0, 1]).all(), "Classe fora do domínio binário")
    vinculos = r.merge(tab[["reg", "tile", "uso"]], validate="many_to_one")
    conferir(len(vinculos) == len(r) == 1091, "Referências sem recorte ou com uso incorreto")
    origem = r.groupby(["origem", "passa"]).size().to_dict()
    conferir(origem == {("pesquisador", True): 471, ("pesquisador", False): 9,
                        ("IA_RGB", True): 611}, "Divergência na origem das referências")
    ativos = r[r.passa]
    grupos = ativos.groupby(["reg", "uso"])
    # Cada tripla representa recortes com referência, árvores e gramíneas.
    contagens = {chave: (b.tile.nunique(), b.y.sum(), len(b) - b.y.sum()) for chave, b in grupos}
    conferir(contagens == {(0, "T"): (167, 187, 178), (0, "V"): (37, 67, 19),
                           (0, "E"): (61, 131, 57), (1, "X"): (50, 120, 22),
                           (2, "X"): (50, 114, 56), (3, "X"): (47, 122, 9)},
             "Divergência na distribuição dos rótulos por região e uso")
    conferir((ativos.loc[ativos.uso == "X", "origem"] == "IA_RGB").all(),
             "Origem inesperada nas referências externas")
    print("1.082 referências em 412 recortes, das quais 443 em 147 recortes externos.")


def filtro(d, corte):
    return (d.ndvi >= corte) & (d.nir_g >= .80) & (d.exg >= .50)


def ajustar(k, config, treino, cols):
    params = json.loads(config)
    escala = StandardScaler() if params.pop("escala", False) else "passthrough"
    if k not in ("KNN", "NB"):
        params["random_state"] = 42
    m = Pipeline([("escala", escala), ("modelo", MODELOS[k](**params))])
    return m.fit(treino[cols].to_numpy(), treino.y)


def comparar(r, params):
    base = r[(r.uso == "T") & (r.origem == "pesquisador")]
    conferir(len(base) == 316, "Base incorreta para estimar os percentis")
    config = params.query("k == 'ET' and ndvi == 1").params.item()
    notas = []
    percentis = ler("percentis")
    np.testing.assert_array_equal(sorted(percentis.regra), [.01, .015, .025, .03, .05, .10])
    for h in percentis.itertuples():
        corte = base.ndvi.quantile(float(h.regra), interpolation="linear")
        ok = filtro(r, corte)
        tr = r[ok & (r.uso == "T")]
        val = r[r.uso == "V"]
        m = ajustar("ET", config, tr, ATRIBUTOS)
        sel = ok.loc[val.index].to_numpy()
        pred = np.full(len(val), -1)  # omissão antes do classificador
        pred[sel] = m.predict(val.loc[sel, ATRIBUTOS].to_numpy())
        macro = f1_score(val.y, pred, labels=[0, 1], average="macro")
        cond = f1_score(val.y[sel], pred[sel], average="macro")
        np.testing.assert_allclose(
            [corte, filtro(base, corte).sum(), len(tr), len(val), sel.sum(),
             (pred == val.y).sum(), cond, macro],
            [h.corte, h.preservados, h.treino, h.n, h.selecionados,
             h.acertos, h.condicional, h.macro], rtol=0, atol=1e-12)
        notas.append((macro, float(h.regra), corte))
    macro, pct, corte = max(notas)
    conferir(pct == .015 and round(macro, 4) == .9055, "Percentil escolhido divergente")
    np.testing.assert_array_equal(filtro(r, corte), r.passa)
    print(f"6 percentis. Melhor na validação: {pct:.1%}, NDVI {corte:.4f}.")
    return corte


def avaliar(r, params):
    ref = r[r.passa]
    treino = ref[ref.uso == "T"]
    dados = {g: ref[ref.uso == g] for g in ["V", "E", "X"]}
    dados.update({str(i): ref[ref.reg == i] for i in [1, 2, 3]})
    campos = ["n", "tn", "fp", "fn", "tp", "acc", "pr", "rc", "f1", "f0", "macro",
              "pr_macro", "rc_macro"]
    controle = ler("classificacao").set_index(["k", "j", "grupo"])[campos].sort_index()
    conferir(controle.index.is_unique and len(controle) == 96, "Métricas duplicadas ou ausentes")
    pares = set(zip(params.k, params.ndvi))
    conferir(len(params) == 16 and pares == {(k, j) for k in MODELOS for j in (0, 1)},
             "São esperadas duas variantes por classificador")
    for h in params.itertuples():
        cols = ATRIBUTOS[:2+h.ndvi]
        m = ajustar(h.k, h.params, treino, cols)
        if h.k == "ET" and h.ndvi:
            escolhido = m
        for g, bloco in dados.items():
            y = bloco.y
            p = m.predict(bloco[cols].to_numpy())
            med = [len(y), *confusion_matrix(y, p, labels=[0, 1]).ravel(),
                   (p == y).mean(), precision_score(y, p, zero_division=0),
                   recall_score(y, p), f1_score(y, p), f1_score(y, p, pos_label=0),
                   f1_score(y, p, average="macro"),
                   precision_score(y, p, average="macro", zero_division=0),
                   recall_score(y, p, average="macro", zero_division=0)]
            np.testing.assert_allclose(med, controle.loc[(h.k, h.ndvi, g)].values,
                                       rtol=0, atol=1e-12, err_msg=f"{h.k}/{h.ndvi}/{g}")
    val = controle.xs("V", level="grupo").macro.groupby("k").mean()
    conferir(val.idxmax() == "ET" and round(val["ET"], 4) == .8764,
             "Seleção do classificador divergente")
    et = controle.loc[("ET", 1)]
    colunas = ["n", "tn", "fp", "fn", "tp"]
    np.testing.assert_array_equal(et.loc[["1", "2", "3"], colunas].sum(), et.loc["X", colunas])
    np.testing.assert_array_equal(et.loc["X", colunas], [443, 72, 15, 16, 340])
    rotulos = {"acc": "Acurácia global", "pr_macro": "Precisão macro",
               "rc_macro": "Revocação macro", "macro": "F1-macro"}

    def quatro_casas(valor):
        return f"{valor:.4f}".replace(".", ",")

    print("16 configurações × 6 conjuntos. Extra Trees com NDVI")
    print(et[["n", "macro"]].rename(columns=rotulos).to_string(float_format=quatro_casas))
    print("Teste externo conjunto com NDVI nos 443 segmentos")
    nomes = params[params.ndvi == 1].set_index("k").modelo.to_dict()
    nomes.update(NB="Bayes gaussiano", Dummy="Dummy (maioria)")
    externo = controle.xs((1, "X"), level=("j", "grupo")).loc[val.sort_values(ascending=False).index]
    tabela = externo[list(rotulos)].rename(index=nomes, columns=rotulos).rename_axis("Classificador")
    print(tabela.reset_index().to_string(index=False, float_format=quatro_casas))
    return escolhido


def mapear(arquivo, modelo, corte, tab, r):
    """Opcional. Usa a matriz local com atributos e relações espaciais pré-calculadas."""
    atributos = ATRIBUTOS + ["nir_g", "exg"]
    campos = atributos + ["reg", "tile", "sid", "h5", "dist_ate3"]
    if arquivo.suffix.lower() == ".parquet":
        d = pd.read_parquet(arquivo, columns=campos, engine="pyarrow").reset_index(drop=True)
    else:
        with np.load(arquivo, allow_pickle=False) as raw:
            d = pd.DataFrame({k: raw[k] for k in campos})
    ids = pd.Index(d.tile.astype("int64") * 10000 + d.sid)
    pos = ids.get_indexer(r.id)
    conferir((pos >= 0).all(), "Referência ausente na matriz de segmentos")
    np.testing.assert_array_equal(d.reg, tab.set_index("tile").reg.loc[d.tile])
    np.testing.assert_allclose(d.loc[pos, atributos], r[atributos], rtol=0, atol=1e-12)
    conferir(len(d) == tab.seg.sum() and d.dist_ate3.ge(0).all() and d.h5.ge(0).all(),
             "Tamanho, distâncias ou alturas inválidos")
    ok = filtro(d, corte)
    arv = np.zeros(len(d), dtype=bool)
    for ix in np.array_split(d.index[ok], 20):
        if len(ix):
            arv[ix] = modelo.predict(d.loc[ix, ATRIBUTOS].to_numpy())
    alto = arv & (d.h5 > 6)
    if __package__:
        from .rge.auditar import atualizar_distancias
    else:
        from rge.auditar import atualizar_distancias
    dist = atualizar_distancias(d, arv)
    campos = dict(seg=d.tile.ge(0), cand=ok, g=ok & ~arv, a=arv, nula=arv & (d.h5 <= 0),
                  baixa=arv & (d.h5 > 0) & (d.h5 <= 6), alta=alto,
                  inter=alto & (dist == 0), lat=alto & (dist > 0) & (dist <= 3))
    for k, cond in campos.items():
        cont = np.bincount(d.tile[cond].astype(int), minlength=len(tab))
        np.testing.assert_array_equal(cont[tab.tile], tab[k], err_msg=k)
    print("1.179.357 segmentos reprocessados. Contagens conferidas nos 5.698 recortes.")


def triagem(tab):
    np.testing.assert_array_equal(sorted(tab.tile), np.arange(5698))
    conferir(tab.groupby(["reg", "uso"]).size().to_dict() == {
        (0, "T"): 442, (0, "V"): 78, (0, "E"): 103, (0, "B"): 52,
        (1, "X"): 816, (2, "X"): 2686, (3, "X"): 1521,
    }, "Partição espacial divergente")
    # Posições inteiras na mesma grade de quadrados de 128 m.
    celulas = {(p.linha, p.coluna): p.uso for p in tab.itertuples()}
    conferir(len(celulas) == 5698, "Há recortes sobrepostos")
    conferir(len(celulas) * 128**2 == 93356032, "Área incorreta")
    for (i, j), uso in celulas.items():
        if uso == "B":
            continue
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                vizinho = celulas.get((i + di, j + dj))
                conferir(vizinho in (None, "B", uso), "Conjuntos separados por menos de 128 m")
    print("Grade de 93,356032 km² sem sobreposição. Separação mínima de 128 m respeitada.")
    conferir((tab.drop(columns="uso") >= 0).all().all(), "Contagem negativa")
    conferir((tab.cand == tab.g + tab.a).all() and (tab.seg >= tab.cand).all(),
             "Classes e candidatos incompatíveis")
    conferir((tab.a == tab.nula + tab.baixa + tab.alta).all(), "Soma de portes inválida")
    tab = tab.assign(pri=tab.inter + tab.lat)
    conferir((tab.pri <= tab.alta).all(), "Mais prioritários que segmentos altos")
    esperado = ler("triagem").set_index("reg")
    calc = tab.groupby("reg")[esperado.columns].sum()
    calc.index = calc.index.astype(str)
    calc.loc["total"] = calc.sum()
    pd.testing.assert_frame_equal(calc, esperado, check_dtype=False)
    np.testing.assert_array_equal(calc.loc["total"], [
        1179357, 866513, 215844, 650669, 150401, 127301, 372967, 7374, 4290, 11664,
    ])
    np.testing.assert_array_equal((100 * calc.pri / calc.alta).round(2),
                                  [13.94, 3.44, 2.02, 3.31, 3.13])
    exemplos = tab.set_index("tile")
    np.testing.assert_array_equal(exemplos.loc[[84, 3379], ["seg", "cand", "a", "g"]],
                                  [[191, 115, 70, 45], [203, 170, 55, 115]])
    np.testing.assert_array_equal(exemplos.loc[232, ["inter", "lat"]], [3, 5])
    print(calc.to_string())


def alturas():
    c = ler("campo")
    conferir(len(c) == 10 and c.arvore.is_unique, "Amostra de campo incorreta")
    e = c.r5 - c.manual_informado_m
    np.testing.assert_allclose([e.abs().mean(), round(np.sqrt((e**2).mean()), 2), e.mean()],
                               [1.60, 1.99, .14], atol=1e-10)
    np.testing.assert_allclose((c.r0 - c.manual_informado_m).abs().mean(), 2.06, atol=1e-10)
    conferir((c.manual_informado_m > 6).all() and c.loc[c.r5 <= 6, "arvore"].tolist() == ["CAN-08"],
             "Classificação de porte divergente no DF")
    a = ler("alometria")
    conferir(len(a) == 257 and a.ponto_id.is_unique, "Amostra alométrica incorreta")
    ponto = a.set_index("ponto_id").loc[37]
    np.testing.assert_array_equal(ponto[["altura_meta_pixel_m", "altura_meta_max_5m_m"]], [22, 28])
    previsoes = ponto.filter(regex="^raio5_250m_").drop("raio5_250m_Controle_constante")
    np.testing.assert_array_equal(previsoes.round(3), [
        6.221, 6.220, 6.201, 6.197, 6.152, 6.225, 6.222, 6.204, 6.221, 6.222, 6.222,
    ])
    for n in [250, 500]:
        erro = a.filter(regex=f"^raio5_{n}m_").sub(a.altura_meta_max_5m_m, axis=0).abs().mean()
        controle = erro.pop(f"raio5_{n}m_Controle_constante")
        conferir(len(erro) == 11 and erro.min() > controle, "Comparação alométrica divergente")
        print(f"Blocos de {n} m. MAE do controle {controle:.4f} m. Menor MAE das equações {erro.min():.4f} m.")
    print("10 árvores do DF. MAE 1,60 m, RMSE 1,99 m, viés +0,14 m.")


if __name__ == "__main__":
    print("Controle técnico com semente 42. Para as médias da defesa, execute codigos/medias/reproduzir.py.")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--segmentos", type=Path, help="Matriz privada em Parquet ou NPZ com atributos de todos os segmentos")
    args = cli.parse_args()
    r, params, tab = ler("referencias"), ler("parametros"), ler("recortes")
    referencias(r, tab)
    corte = comparar(r, params)
    modelo = avaliar(r, params)
    alturas()
    triagem(tab)
    if args.segmentos:
        mapear(args.segmentos, modelo, corte, tab, r)
