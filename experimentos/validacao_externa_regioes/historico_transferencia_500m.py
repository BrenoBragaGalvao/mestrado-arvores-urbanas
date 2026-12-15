"""Histórico, apenas para reproduzir versões anteriores. Treino na Área 1 e teste externo por blocos de 500 m.

A entrada contém somente os quatro GeoPackages de 505 segmentos. Aceita
uma pasta ou ZIP, inclusive com os GeoPackages na subpasta resultados/.
"""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

import geopandas as gpd
import joblib
import numpy as np
import pandas as pd
import shapely
import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, roc_auc_score, roc_curve
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

REGIOES = {
    "sagrada_familia_caxias": "Sagrada Família",
    "lomba_grande_novo_hamburgo": "Lomba Grande",
    "cristo_rei_sao_leopoldo": "Cristo Rei",
}
COTAS = {"arvore": 257, "grama": 248}
BASE = ["mean_intensity", "mean_edges"]
ATRIBUTOS = BASE + ["mean_ndvi"]
PRINCIPAL = "HSV + Canny + NDVI"
SEMENTE = 20261201
REPETICOES = 100
BLOCO = 500


def ler_bases(entrada):
    """Lê apenas os quatro arquivos previstos, sem depender de CSVs de outra análise."""
    arquivos = {r: f"{r}_505.gpkg" for r in ("Area1", *REGIOES)}
    bases, hashes = {}, {}
    with TemporaryDirectory() as temp:
        pasta = entrada
        if entrada.is_file():
            pasta = Path(temp)
            with zipfile.ZipFile(entrada) as pacote:
                for nome in arquivos.values():
                    candidatos = [p for p in pacote.namelist() if p in (nome, "resultados/" + nome)]
                    if len(candidatos) != 1:
                        raise ValueError(f"{nome} ausente ou duplicado no ZIP")
                    (pasta / nome).write_bytes(pacote.read(candidatos[0]))
        elif not (pasta / arquivos["Area1"]).is_file():
            pasta = pasta / "resultados"

        for regiao, nome in arquivos.items():
            caminho = pasta / nome
            hashes[nome] = hashlib.sha256(caminho.read_bytes()).hexdigest()
            bases[regiao] = gpd.read_file(caminho).to_crs(31982)
    return bases, hashes


def validar_base(dados, regiao):
    campos = {"id", "classe", *ATRIBUTOS}
    if regiao != "Area1":
        campos.update(["regiao", "segmento_id", "chm_max5", "bloco500"])
    if not campos.issubset(dados.columns):
        raise ValueError(f"{regiao} sem campos {sorted(campos - set(dados.columns))}")
    if len(dados) != sum(COTAS.values()) or dados.classe.value_counts().to_dict() != COTAS:
        raise ValueError(f"{regiao} deve conter 257 árvores e 248 gramíneas")
    if dados.id.isna().any() or not dados.id.is_unique:
        raise ValueError(f"{regiao} tem IDs ausentes ou duplicados")
    if not np.isfinite(dados[ATRIBUTOS].to_numpy(dtype=float)).all():
        raise ValueError(f"{regiao} tem atributos não finitos")
    if (dados.crs is None or dados.crs.to_epsg() != 31982 or not dados.is_valid.all()
            or dados.is_empty.any() or not dados.geom_type.isin(["Polygon", "MultiPolygon"]).all()):
        raise ValueError(f"{regiao} requer polígonos válidos em EPSG:31982")
    if regiao == "Area1":
        if "chm_max5" in dados or ("regiao" in dados and set(dados.regiao) != {"Area1"}):
            raise ValueError("A Área 1 requer rótulos originais, sem referências externas")
        return
    if set(dados.regiao) != {regiao} or not dados.segmento_id.is_unique or dados.segmento_id.isna().any():
        raise ValueError(f"{regiao} tem região inconsistente ou segmentos inválidos")
    h = dados.chm_max5
    elegivel = ((h >= 5) & (dados.classe == "arvore")) | ((h == 0) & (dados.classe == "grama"))
    if not np.isfinite(h).all() or not elegivel.all():
        raise ValueError(f"{regiao} tem referências incompatíveis com o protocolo CHMv2")


def blocos_externos(treino, teste, regiao):
    pontos = teste.geometry.representative_point()
    grupos = np.array([f"{int(x // BLOCO)}_{int(y // BLOCO)}" for x, y in zip(pontos.x, pontos.y)])
    if not np.array_equal(grupos, teste.bloco500.to_numpy()) or len(np.unique(grupos)) < 2:
        raise ValueError(f"Blocos de 500 m inválidos em {regiao}")
    indice = shapely.STRtree(treino.geometry.to_numpy())
    _, distancias = indice.query_nearest(teste.geometry.to_numpy(), return_distance=True)
    minimo = float(distancias.min())
    if minimo <= 25:
        raise ValueError(f"{regiao} tem segmento a 25 m ou menos do treino")
    return grupos, minimo


def sortear_blocos(grupos, y, semente):
    """Reutiliza os mesmos sorteios nas configurações com e sem NDVI."""
    chaves = np.unique(grupos)
    indices = {chave: np.flatnonzero(grupos == chave) for chave in chaves}
    rng = np.random.default_rng(semente)
    amostras = []
    for _ in range(REPETICOES * 100):
        sorteio = rng.choice(chaves, len(chaves), replace=True)
        idx = np.concatenate([indices[b] for b in sorteio])
        if len(np.unique(y[idx])) == 2:
            amostras.append((sorteio, idx))
            if len(amostras) == REPETICOES:
                return amostras
    raise ValueError("Não foi possível obter 100 reamostragens com ambas as classes")


def metricas(y, pred, prob):
    aa, ag, ga, gg = confusion_matrix(y, pred, labels=list(COTAS)).ravel()
    return dict(n_teste=len(y), f1_macro=f1_score(y, pred, average="macro"),
                auc=roc_auc_score(y == "arvore", prob), AA=aa, AG=ag, GA=ga, GG=gg)


def executar(entrada, saida, comparar_ndvi=False):
    bases, hashes = ler_bases(Path(entrada))
    for regiao, dados in bases.items():
        validar_base(dados, regiao)
    treino = bases["Area1"]
    externas = {r: blocos_externos(treino, bases[r], r) for r in REGIOES}

    # A única chamada a fit por configuração ocorre antes dos três testes.
    configs = {"HSV + Canny": BASE} if comparar_ndvi else {}
    configs[PRINCIPAL] = ATRIBUTOS
    modelos = {}
    for nome, colunas in configs.items():
        modelo = make_pipeline(StandardScaler(), LogisticRegression(C=0.1, max_iter=3000, random_state=42))
        modelos[nome] = modelo.fit(treino[colunas], treino.classe)

    rodadas, completos, previsoes, sorteios, auditoria, curvas = [], [], [], [], [], []
    for j, regiao in enumerate(REGIOES):
        teste = bases[regiao]
        grupos, distancia = externas[regiao]
        y = teste.classe.to_numpy()
        amostras = sortear_blocos(grupos, y, SEMENTE + j)
        auditoria.append(dict(regiao=regiao, n=len(teste), arvores=COTAS["arvore"],
                              gramineas=COTAS["grama"], blocos500=len(np.unique(grupos)),
                              distancia_minima_geometrias_treino_m=distancia))
        for k, (sorteio, _) in enumerate(amostras, 1):
            sorteios.extend(dict(regiao=regiao, reamostragem=k, ordem=i, bloco500=b)
                            for i, b in enumerate(sorteio, 1))

        for nome, modelo in modelos.items():
            chave = dict(regiao=regiao, configuracao=nome)
            x = teste[configs[nome]]
            pred = modelo.predict(x)
            prob = modelo.predict_proba(x)[:, list(modelo.classes_).index("arvore")]
            completos.append({**chave, **metricas(y, pred, prob)})
            previsoes.append(pd.DataFrame({**chave, "id": teste.id, "bloco500": grupos,
                                           "referencia": y, "predicao": pred, "prob_arvore": prob}))
            fpr, tpr, limiar = roc_curve(y == "arvore", prob)
            curvas.append(pd.DataFrame({**chave, "fpr": fpr, "tpr": tpr, "limiar": limiar}))
            for k, (sorteio, idx) in enumerate(amostras, 1):
                rodadas.append({**chave, "reamostragem": k, "n_blocos_unicos": len(np.unique(sorteio)),
                                **metricas(y[idx], pred[idx], prob[idx])})

    saida = Path(saida)
    saida.mkdir(parents=True, exist_ok=True)
    for nome, modelo in modelos.items():
        variante = "com_ndvi" if nome == PRINCIPAL else "sem_ndvi"
        joblib.dump(modelo, saida / f"modelo_area1_{variante}.joblib")
    df = pd.DataFrame(rodadas)
    resumo = df.groupby(["regiao", "configuracao"], sort=False, as_index=False).agg(
        n=("f1_macro", "size"), f1_medio=("f1_macro", "mean"), dp_f1=("f1_macro", "std"),
        auc_medio=("auc", "mean"), dp_auc=("auc", "std"), n_teste_medio=("n_teste", "mean"))
    principal = resumo.loc[resumo.configuracao == PRINCIPAL].copy()
    principal["regiao"] = principal.regiao.map(REGIOES)
    principal["segmentos"] = principal.regiao.map({nome: len(bases[r]) for r, nome in REGIOES.items()})
    principal.rename(columns={"n": "reamostragens"}, inplace=True)
    principal[["regiao", "segmentos", "reamostragens", "f1_medio", "dp_f1", "auc_medio", "dp_auc"]].to_csv(
        saida / "resumo.csv", index=False, float_format="%.4f")
    for nome, dados in (("reamostragens_externas", df), ("teste_externo_completo", pd.DataFrame(completos)),
                        ("predicoes_externas", pd.concat(previsoes)), ("blocos_sorteados", pd.DataFrame(sorteios)),
                        ("auditoria_geografica", pd.DataFrame(auditoria)), ("curvas_roc_externas", pd.concat(curvas)),
                        ("resumo_transferencia_externa", resumo)):
        dados.to_csv(saida / f"{nome}.csv", index=False)
    manifesto = dict(treino="Area1", n_treino=len(treino), testes=list(REGIOES), arquivos_sha256=hashes,
                     modelo="StandardScaler + LogisticRegression L2 C=0.1 max_iter=3000 random_state=42",
                     configuracoes=configs, principal=PRINCIPAL, sklearn=sklearn.__version__,
                     semente_inicial=SEMENTE, blocos_m=BLOCO, reamostragens=REPETICOES,
                     metodo="Um ajuste na Área 1 por configuração. Reamostragem de blocos com reposição e previsões fixas.",
                     referencia="Concordância com pseudo-rótulos CHMv2 sem verificação humana independente.")
    (saida / "manifesto.json").write_text(json.dumps(manifesto, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return resumo


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path, help="Pasta ou ZIP com os quatro arquivos *_505.gpkg")
    parser.add_argument("saida", type=Path, help="Diretório dos resultados")
    parser.add_argument("--comparar-ndvi", action="store_true", help="Acrescentar a referência sem NDVI")
    args = parser.parse_args()
    print(executar(args.entrada, args.saida, args.comparar_ndvi).to_string(index=False))
