r"""Validação cruzada do TGDM por recorte, com as quatro regiões misturadas.

Na raiz do repositório, com as dependências de codigos/requirements.txt:
    python experimentos/validacao_cruzada.py --saida ../cv10
    python experimentos/validacao_cruzada.py --saida ../cv10_pan \
        --atributos-tgdi ../acervo/resultados/pan/extracao/atributos.csv

As duas chamadas incluem os quatro controles de Qian nas 1.091 referências.
A primeira reúne as tabelas públicas tgdi.csv e tgdi_complemento.csv por ID.
A segunda lê os atributos reextraídos das imagens e confere as duas tabelas.
Para recriar apenas o complemento, use --gerar-complemento em vez de --saida
e informe em --atributos-tgdi o CSV integral produzido a partir das cenas.

Dois protocolos na mesma partição:
* por_treino: percentil 1,5 recalculado no treino. Rejeições contam como erro.
* base_defesa: classificação condicional nos 1.082 selecionados pelo filtro
  histórico. Esta é uma comparação com a amostra publicada, não uma nova
  validação do filtro, que já tinha sido calibrado em parte desses dados.

Divisão: semente 42. Cada recorte entra em oito treinos, uma validação
e um teste. O protocolo completo inclui oito classificadores com
e sem NDVI, quatro variantes de Qian e a escolha entre os
sete classificadores não triviais com NDVI pelo F1-macro da validação.
A coluna ET_com_ndvi é o TGDM pré-especificado, independente dessa escolha.
A coluna y em previsoes.csv é a referência (0 gramínea, 1 árvore). Os
valores -1 representam rejeições. resumo.csv dá médias e DP amostrais das
rodadas. teste_por_regiao.csv agrega as previsões sem repetir segmentos.

Os resultados medem a classificação em novos recortes das regiões amostradas.
Não substituem o teste de transferência geográfica nem medem o desempenho em
todos os pixels não rotulados. Recortes vizinhos podem cair em grupos distintos.
"""
import argparse
import csv
from io import BytesIO, StringIO
import hashlib
import json
from pathlib import Path
import sys

# Reutiliza os estimadores e as verificações da defesa sem modificar seu pacote.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "codigos" / "medias"))
import reproduzir as m
from criterios_tgdi import macro, validar_pan
import numpy as np
import pandas as pd
import sklearn
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from threadpoolctl import threadpool_limits

SHA_COMPLEMENTO = "208be304d54a70e0e4a4492e10564cfede5de1bdc6f33424c32b0424577ac773"
SEMENTE = 42
N = 10
TGDM = "ET_com_ndvi"
SELECAO = "escolha_na_validacao"
QIAN = ["SVM_sem_tgdi", "SVM_com_tgdi", "TGDI_380", "TGDI_calibrado"]
PROTOCOLOS = ("por_treino", "base_defesa")
COLUNAS = ["acuracia", "f1_macro", "f1_arvore", "f1_graminea", "cobertura"]
CHAVES = ["protocolo", "etapa", "metodo"]


def unir_publicos():
    """Reúne as 894 linhas da comparação fixa e as outras 197 referências."""
    bruto = (m.DADOS / "tgdi_complemento.csv").read_bytes().replace(b"\r\n", b"\n")
    m.exigir(hashlib.sha256(bruto).hexdigest() == SHA_COMPLEMENTO,
             "SHA-256 do complemento TGDI divergente")
    adicional = m.ler(BytesIO(bruto))
    m.exigir(list(adicional) == m.COLUNAS_TGDI and len(adicional) == 197,
             "Complemento TGDI incompleto")
    return pd.concat([m.ler_tgdi(), adicional.set_index("id")], verify_integrity=True)


def gerar_complemento(arquivo_pan, destino):
    """Gera apenas as linhas complementares com os decimais da extração original."""
    pan = m.ler_tgdi(arquivo_pan)
    validar_pan(pan.reset_index())
    publico = m.ler_tgdi()
    pd.testing.assert_frame_equal(pan.loc[publico.index, publico.columns], publico, check_exact=True)
    saida = StringIO()
    gravar = csv.DictWriter(saida, fieldnames=m.COLUNAS_TGDI, lineterminator="\n",
                            extrasaction="ignore")
    gravar.writeheader()
    with arquivo_pan.open(encoding="utf-8", newline="") as f:
        for linha in csv.DictReader(f):
            if int(linha["id"]) not in publico.index:
                gravar.writerow(linha)
    bruto = saida.getvalue().encode("utf-8")
    m.exigir(hashlib.sha256(bruto).hexdigest() == SHA_COMPLEMENTO,
             "O complemento gerado diverge da referência")
    with destino.open("xb") as f:
        f.write(bruto)


def carregar(arquivo_pan):
    """Liga referências e atributos por ID, nunca pela posição no CSV."""
    r = m.ler(m.DADOS / "referencias.csv").sort_values("id").reset_index(drop=True)
    grade = m.ler(m.DADOS / "recortes.csv").sort_values("tile").reset_index(drop=True)
    # Reaproveita a verificação da base publicada e os parâmetros da defesa.
    _, _, _, params = m.preparar()
    m.exigir(len(r) == 1091 and r.tile.nunique() == 413, "Base anterior ao filtro incompleta")
    m.exigir(len(grade) == 5698 and grade.tile.is_unique, "Grade incompleta ou duplicada")
    m.exigir(r.tile.map(grade.set_index("tile").reg).eq(r.reg).all(), "Regiões divergentes")
    m.exigir(r.y.isin([0, 1]).all() and np.isfinite(
        r[m.COLUNAS + ["nir_g", "exg"]]).all().all(), "Referências inválidas")
    publico = unir_publicos()
    pan = publico
    if arquivo_pan is not None:
        pan = m.ler_tgdi(arquivo_pan)
        validar_pan(pan.reset_index())
        pd.testing.assert_frame_equal(pan.loc[publico.index, publico.columns], publico,
                                      check_exact=True)
    m.exigir(set(pan.index) == set(r.id), "Cobertura PAN incompleta")
    r = r.join(pan[m.COLUNAS_TGDI[1:]], on="id", validate="one_to_one")
    m.exigir(np.isfinite(r[m.COLUNAS_TGDI[1:]]).all().all(), "TGDI indefinido")
    return grade, r, params


def distribuir(grade, refs, semente=SEMENTE):
    """Uma linha por recorte. Sorteia por região e presença de referência, sem usar y."""
    g = grade[["tile", "reg"]].sort_values("tile").reset_index(drop=True)
    m.exigir(g.tile.is_unique and refs.tile.isin(g.tile).all(), "Chaves de recorte inválidas")
    g.insert(0, "numero", np.arange(1, len(g) + 1))
    g["regiao"] = g.reg.map(dict(enumerate(m.REGIOES)))
    g["rotulados"] = g.tile.map(refs.groupby("tile").size()).fillna(0).astype(int)
    estratos = 2 * g.reg + g.rotulados.gt(0).astype(int)
    kfold = StratifiedKFold(n_splits=N, shuffle=True, random_state=semente)
    g["grupo"] = 0
    for k, (_, teste) in enumerate(kfold.split(g, estratos), 1):
        g.loc[teste, "grupo"] = k
    m.exigir(g.grupo.between(1, N).all(), "Recorte sem grupo")
    g["rodada_teste"] = g.grupo
    g["rodada_validacao"] = (g.grupo - 2) % N + 1
    for i in range(1, N + 1):
        g[f"rodada_{i:02d}"] = np.select(
            [g.rodada_teste.eq(i), g.rodada_validacao.eq(i)], ["teste", "validacao"], "treino")
    return g


def separar(r, rodada):
    teste = r.grupo.eq(rodada)
    val = r.grupo.eq(rodada % N + 1)
    partes = [r.loc[mascara] for mascara in (~(teste | val), val, teste)]
    m.exigir(sum(p.tile.nunique() for p in partes) == r.tile.nunique(),
             "Recorte dividido entre treino, validação ou teste")
    for p in partes:
        m.exigir(p.reg.nunique() == 4 and p.y.nunique() == 2, "Partição incompleta")
    return partes


def corte_ndvi(treino):
    # Mesma fonte usada nos 316 exemplos originais do cálculo do percentil.
    fonte = treino.loc[treino.origem.eq("pesquisador"), "ndvi"]
    m.exigir(len(fonte) > 0, "Sem referências para estimar o percentil de NDVI")
    return float(fonte.quantile(.015, interpolation="linear"))


def candidatos(quadro, corte):
    return quadro.ndvi.ge(corte) & quadro.nir_g.ge(.8) & quadro.exg.ge(.5)


def calibrar_tgdi(treino):
    """Mesmo critério da defesa, com número variável de exemplos e empates pelo menor corte."""
    z, y = treino.tgdi.to_numpy(), treino.y.to_numpy()
    m.exigir(np.isfinite(z).all() and set(y) == {0, 1}, "Calibração inválida")
    x = np.unique(z)
    cortes = np.r_[x[0], (x[:-1] + x[1:]) / 2, np.nextafter(x[-1], np.inf)]
    # searchsorted(..., side="left") implementa estritamente TGDI < corte.
    ga = np.searchsorted(np.sort(z[y == 0]), cortes, side="left")
    aa = np.searchsorted(np.sort(z[y == 1]), cortes, side="left")
    cm = np.column_stack([(y == 0).sum() - ga, ga, (y == 1).sum() - aa, aa])
    return float(cortes[np.argmax(macro(cm))])


def ajustar(treino, params):
    """Recebe apenas o treino filtrado. Cada escala é ajustada dentro do pipeline."""
    modelos = {}
    y = treino.y.to_numpy()
    m.exigir(set(y) == {0, 1}, "O treino requer ambas as classes")
    for (codigo, ndvi), config in params.items():
        opcoes = config.copy()
        normalizar = opcoes.pop("escala", False)
        if codigo not in ("KNN", "NB"):
            opcoes["random_state"] = SEMENTE
        estimador = m.MODELOS[codigo](**opcoes)
        if normalizar:
            estimador = make_pipeline(StandardScaler(), estimador)
        cols = m.COLUNAS[:2 + ndvi]
        chave = codigo + ("_com_ndvi" if ndvi else "_sem_ndvi")
        modelos[chave] = (estimador.fit(treino[cols].to_numpy(), y), cols)
    limiar = None
    if "tgdi" in treino:
        limiar = calibrar_tgdi(treino)
        for nome, extra in zip(QIAN[:2], [[], ["tgdi"]], strict=True):
            cols = m.ATRIBUTOS_QIAN + extra
            svm = SVC(C=1_000_000, kernel="rbf", gamma=1e-5)
            modelos[nome] = (svm.fit(treino[cols].to_numpy(), y), cols)
    return modelos, limiar


def prever(quadro, corte, modelos, limiar):
    """Todos os métodos recebem os mesmos segmentos. -1 indica rejeição pelo filtro."""
    ok = candidatos(quadro, corte)
    aceitos = quadro.loc[ok]
    m.exigir(len(aceitos) > 0, "Nenhum candidato para avaliação")
    saida = pd.DataFrame(index=quadro.index)
    for nome, (modelo, cols) in modelos.items():
        saida[nome] = -1
        saida.loc[ok, nome] = modelo.predict(aceitos[cols].to_numpy())
    if limiar is not None:
        for nome, c in zip(QIAN[2:], [380., limiar], strict=True):
            saida[nome] = -1
            saida.loc[ok, nome] = aceitos.tgdi.lt(c).astype(int)
    return saida


def medir(y, p):
    """F1 das duas classes de vegetação. Rejeições entram como falsos negativos."""
    y, p = np.asarray(y), np.asarray(p)
    m.exigir(len(y) > 0 and y.shape == p.shape and np.isin(p, [-1, 0, 1]).all(),
             "Previsões inválidas")
    fg, fa = f1_score(y, p, labels=[0, 1], average=None, zero_division=0)
    return dict(n=len(y), acertos=int((p == y).sum()), rejeitados=int((p == -1).sum()),
                acuracia=accuracy_score(y, p), f1_macro=(fg + fa) / 2,
                f1_arvore=fa, f1_graminea=fg, cobertura=float((p != -1).mean()))


def escolher(v, pred):
    """Controle adicional. Escolhe só pela validação, sem mudar os métodos fixos."""
    candidatos_v = [k for k in pred if k.endswith("_com_ndvi") and k != "Dummy_com_ndvi"]
    return max(candidatos_v, key=lambda k: medir(v.y, pred[k])["f1_macro"])


def rodar(r, params, protocolo, rodada, historico):
    m.exigir(protocolo in PROTOCOLOS, "Protocolo desconhecido")
    base = r if protocolo == "por_treino" else r.loc[r.passa]
    treino, val, teste = separar(base, rodada)
    corte = corte_ndvi(treino) if protocolo == "por_treino" else historico
    aptos = treino.loc[candidatos(treino, corte)]
    modelos, limiar = ajustar(aptos, params)
    val_pred = prever(val, corte, modelos, limiar)
    vencedor = escolher(val, val_pred)
    teste_pred = prever(teste, corte, modelos, limiar)
    registro = dict(protocolo=protocolo, rodada=rodada, grupo_validacao=rodada % N + 1,
                    grupo_teste=rodada, ndvi_min=corte, limiar_tgdi=limiar,
                    n_ajuste=len(aptos), escolha_na_validacao=vencedor)
    for etapa, q in (("treino", treino), ("validacao", val), ("teste", teste)):
        registro[etapa + "_recortes"] = q.tile.nunique()
        registro[etapa + "_segmentos"] = len(q)
        registro[etapa + "_arvores"] = int(q.y.sum())
    blocos = []
    for etapa, q, prev in (("validacao", val, val_pred), ("teste", teste, teste_pred)):
        prev[SELECAO] = prev[vencedor]
        info = q[["id", "tile", "reg", "y"]].assign(protocolo=protocolo,
                                                     rodada=rodada, etapa=etapa)
        blocos.append(info.join(prev))
    return registro, pd.concat(blocos, ignore_index=True)


def resumir(p):
    por_rodada, reunidas = [], []
    metodos = p.columns.difference(["id", "tile", "reg", "y", "protocolo", "rodada", "etapa"],
                                  sort=False)
    for (prot, etapa), b in p.groupby(["protocolo", "etapa"]):
        m.exigir(b.id.is_unique and b.rodada.nunique() == N, "Cobertura de teste ou validação")
        for nome in metodos:
            chave = dict(protocolo=prot, etapa=etapa, metodo=nome)
            for rodada, q in b.groupby("rodada"):
                por_rodada.append(dict(**chave, rodada=rodada, **medir(q.y, q[nome])))
            if etapa == "teste":
                for zona, q in [("Todas", b)] + [(m.REGIOES[i], g) for i, g in b.groupby("reg")]:
                    reunidas.append(dict(**chave, regiao=zona, recortes=q.tile.nunique(),
                                         **medir(q.y, q[nome])))
    tabela = pd.DataFrame(por_rodada)
    # Média aritmética e desvio-padrão amostral dos dez resultados. As métricas
    # reunidas são calculadas separadamente, sem tirar média das regiões.
    resumo = tabela.groupby(CHAVES)[COLUNAS].agg(["mean", "std"])
    resumo.columns = [c + ("_media" if fun == "mean" else "_dp") for c, fun in resumo.columns]
    return tabela, resumo.reset_index(), pd.DataFrame(reunidas)


def relatorio_defesa(previsoes):
    """Confere os slides 47 a 50 a partir das previsões individuais de teste."""
    teste = previsoes.loc[previsoes.protocolo.eq("por_treino") & previsoes.etapa.eq("teste")]
    m.exigir(teste.id.is_unique and len(teste) == 1091 and teste.tile.nunique() == 413,
             "Amostra da validação cruzada incompleta")
    pares = []
    for _, parte in teste.groupby("rodada"):
        pares.append((medir(parte.y, parte[TGDM]), medir(parte.y, parte["TGDI_calibrado"])))
    m.exigir(len(pares) == N and sum(a["rejeitados"] for a, _ in pares) == 11,
             "Confira as rodadas e as rejeições do filtro")
    limites = [a["n"] for a, _ in pares]
    m.exigir((min(limites), max(limites)) == (98, 119), "Tamanhos de teste divergentes")
    vantagens = [a["acuracia"] - b["acuracia"] for a, b in pares]
    m.exigir(min(vantagens) > 0 and round(np.mean(vantagens) * 100, 2) == 9.78,
             "Diferença de acurácia divergente")
    # As previsões externas são reunidas por ID, sem médias de grupos nem de regiões.
    ids = m.preparar()[2].id
    ext = teste.loc[teste.id.isin(ids)]
    m.exigir(set(ext.id) == set(ids) and len(ext) == 443 and ext.reg.ne(0).all(),
             "Referências externas divergentes")
    reunido = medir(ext.y, ext[TGDM])
    m.exigir((reunido["acertos"], round(reunido["acuracia"], 4),
              round(reunido["f1_macro"], 4)) == (405, .9142, .8717),
             "Resultado divergente nos 443 segmentos externos")
    return reunido


def executar(destino, arquivo_pan=None):
    m.exigir(not destino.exists(), "Escolha uma pasta nova para a saída")
    grade, r, params = carregar(arquivo_pan)
    g = distribuir(grade, r)
    r = r.join(g.set_index("tile").grupo, on="tile", validate="many_to_one")
    historico = m.ler(m.DADOS / "percentis.csv").set_index("regra").loc[.015, "corte"]
    registros, blocos = [], []
    for prot in PROTOCOLOS:
        for i in range(1, N + 1):
            registro, bloco = rodar(r, params, prot, i, historico)
            registros.append(registro)
            blocos.append(bloco)
    p = pd.concat(blocos, ignore_index=True)
    m.exigir(set(p.etapa) == {"teste", "validacao"} and set(p.protocolo) == set(PROTOCOLOS),
             "Conjuntos de avaliação incompletos")
    for (prot, etapa), b in p.groupby(["protocolo", "etapa"]):
        esperado = r if prot == "por_treino" else r.loc[r.passa]
        m.exigir(set(b.id) == set(esperado.id), "Faltam previsões de segmentos")
        ordem = g.set_index("tile")["rodada_" + etapa]
        m.exigir(b.tile.map(ordem).eq(b.rodada).all(), "Recorte avaliado na rodada errada")
    tabela, resumo, reunidas = resumir(p)
    externo = relatorio_defesa(p)
    print(f"TGDM na validação cruzada, mesmos 443 IDs externos: {externo['acertos']}/{externo['n']}, "
          f"acurácia {externo['acuracia']:.2%}, F1-macro {externo['f1_macro']:.4f}".replace(".", ","))
    dados = [m.DADOS / nome for nome in ("referencias.csv", "recortes.csv", "parametros.csv",
                                          "percentis.csv")]
    dados.extend([m.DADOS / "tgdi.csv", m.DADOS / "tgdi_complemento.csv"])
    assinaturas = {a.name: hashlib.sha256(a.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
                   for a in dados}
    if arquivo_pan is not None:
        assinaturas["atributos.csv"] = m.SHA_TGDI_ORIGINAL
    config = dict(grupos=N, semente_grupos=SEMENTE, semente_modelos=SEMENTE,
                  sklearn=sklearn.__version__, numpy=np.__version__, pandas=pd.__version__,
                  incluiu_qian=True,
                  sha256=assinaturas)
    destino.mkdir(parents=True, exist_ok=False)
    (destino / "configuracao.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    for nome, quadro in (("recortes", g), ("rodadas", pd.DataFrame(registros)), ("previsoes", p),
                         ("metricas", tabela), ("resumo", resumo), ("teste_por_regiao", reunidas)):
        quadro.to_csv(destino / (nome + ".csv"), index=False, encoding="utf-8-sig", float_format="%.17g")
    return resumo


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    acao = cli.add_mutually_exclusive_group(required=True)
    acao.add_argument("--saida", type=Path, help="Diretório novo, fora dos resultados antigos")
    acao.add_argument("--gerar-complemento", type=Path, help="Gravar as 197 linhas em novo CSV")
    cli.add_argument("--atributos-tgdi", type=Path, help="atributos.csv completo com 1.091 IDs")
    op = cli.parse_args()
    if op.gerar_complemento is not None:
        if op.atributos_tgdi is None:
            cli.error("--gerar-complemento exige --atributos-tgdi")
        gerar_complemento(op.atributos_tgdi, op.gerar_complemento)
        print("Complemento de 197 referências conferido e gravado em", op.gerar_complemento)
        sys.exit(0)
    with threadpool_limits(limits=1):
        medias = executar(op.saida, op.atributos_tgdi)
    print(f"TGDM = {TGDM}. Acurácia em fração. DP amostral de dez rodadas.")
    print(medias.loc[medias.etapa.eq("teste"), CHAVES + [
        "acuracia_media", "acuracia_dp", "f1_macro_media", "f1_macro_dp"]].to_string(index=False))
