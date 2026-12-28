"""Reconstrói a divisão fixa e as referências da Defesa. Consulte README.md."""

import argparse
from hashlib import file_digest
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from sorteio import reproduzir

AQUI = Path(__file__).resolve().parent
DADOS = AQUI.parents[1] / "dados"
ATRIBUTOS = ["exg", "nir_g", "ndvi", "brilho", "bordas"]
CHAVE = ["tile", "sid"]
COLUNAS = ["id", "reg", *CHAVE, "origem", "uso", "y", *ATRIBUTOS, "passa"]
REGIOES = ["area1_caxias", "sagrada_familia_caxias", "lomba_grande_novo_hamburgo",
           "cristo_rei_sao_leopoldo"]


def exigir(ok, mensagem):
    if not ok:
        raise ValueError(mensagem)


def ler(f):
    return pd.read_csv(f, float_precision="round_trip")


def particionar(grade):
    """Linhas da grade original. As duas faixas constam no slide 7 e em out/particoes.csv."""
    r = grade.linha
    uso = np.select([grade.reg.ne(0), r.isin([19, 23]), r.lt(19), r.lt(23)],
                    ["X", "B", "T", "V"], default="E")
    return grade.assign(uso=uso)


def conferir_grade(grade, publico):
    np.testing.assert_array_equal(grade.tile, np.arange(5698))
    exigir(not grade.duplicated(["linha", "coluna"]).any(), "Há recortes sobrepostos")
    for eixo in ("linha", "coluna"):
        np.testing.assert_array_equal(grade[eixo] - grade[eixo].min(), publico[eixo])
    for campo in ("tile", "reg", "seg", "uso"):
        np.testing.assert_array_equal(grade[campo], publico[campo], err_msg=campo)
    faixas = grade.loc[grade.uso == "B"].groupby("linha").size().to_dict()
    exigir(faixas == {19: 26, 23: 26}, "Separação diferente das duas faixas do slide 7")
    a = grade[grade.reg == 0]
    exigir(a.uso.value_counts().to_dict() == {"T": 442, "V": 78, "E": 103, "B": 52},
           "Divisão da Área 1 divergente")
    # Distância entre bordas dos quadrados, não entre seus centros.
    for ini, fim, metros in (("T", "V", 128), ("V", "E", 128), ("T", "E", 640)):
        u, v = (a.loc[a.uso == k, ["linha", "coluna"]].to_numpy() for k in [ini, fim])
        d = np.maximum(np.abs(u[:, None] - v) - 1, 0)
        exigir(128 * np.hypot(d[..., 0], d[..., 1]).min() == metros,
               f"Distância mínima divergente entre {ini} e {fim}")
    print("Área 1 • 442 treino, 78 validação, 103 teste interno e 52 separação. "
          "Distâncias mínimas T–V e V–E de 128 m, T–E de 640 m.")


def pontos(p, grade, recortes):
    """Refaz a associação do ponto à célula e ao segmento Quickshift."""
    from pyproj import Transformer
    import rasterio

    exigir(len(p) == 510 and p.fonte.eq("pesquisador").all(), "Base de pontos inválida")
    x, y = Transformer.from_crs(4674, 31982, always_xy=True).transform(p.lon, p.lat)
    exigir(np.hypot(x - p.x_utm, y - p.y_utm).max() < .01, "Coordenadas divergentes")
    area = grade[grade.regiao == REGIOES[0]]
    origem = area[(area.linha == 0) & (area.coluna == 0)].iloc[0]
    pontos = pd.DataFrame({"linha": np.floor((origem.y_max - y) / 128).astype(int),
                           "coluna": np.floor((x - origem.x_min) / 128).astype(int),
                           "x": x, "y_coord": y, "y": p.y})
    np.testing.assert_array_equal(pontos[["linha", "coluna"]], p[["linha", "coluna"]])
    a = pontos.merge(area, on=["linha", "coluna"], how="left", validate="m:1")
    descartes = a.loc[a.motivo != "aceito", "motivo"].value_counts().to_dict()
    exigir(descartes == {"fora_cobertura": 4, "borda_incompleta": 1}, "Cobertura divergente")
    np.testing.assert_array_equal(a.tile, p.tile)
    a = a.loc[a.motivo == "aceito"].copy()
    for nome, g in a.groupby("id_recorte"):
        with rasterio.open(recortes / "rotulos_qs" / (nome + ".tif")) as src:
            exigir(src.crs.to_epsg() == 31982 and src.shape == (256, 256), "Raster incompatível")
            i, j = rasterio.transform.rowcol(src.transform, g.x.to_numpy(), g.y_coord.to_numpy())
            exigir(np.isin([i, j], np.arange(256)).all(), "Ponto fora do raster")
            a.loc[g.index, "sid"] = src.read(1)[i, j]
    np.testing.assert_array_equal(a.sid, p.loc[a.index, "sid"])
    exigir(len(a) == 505 and a.groupby(CHAVE).y.nunique().eq(1).all(),
           "Vínculos de pontos com classes incompatíveis")
    a = a.drop_duplicates(CHAVE)
    exigir(len(a) == 500, "Contagem de segmentos únicos divergente")
    a = a.loc[a.uso != "B", [*CHAVE, "y"]].astype(int)
    exigir(len(a) == 480, "Contagem após excluir as faixas divergente")
    print("510 pontos • 505 vínculos verificados nos rasters, 500 segmentos únicos, "
          "480 fora das faixas de separação.")
    return a.assign(origem="pesquisador")


def leituras(previa, sequencia, controle):
    """Usa os códigos A/G/U/X na ordem das 1.200 posições originalmente registradas."""
    a = previa.sort_values("numero", ignore_index=True).copy()
    c = controle.sort_values("numero", ignore_index=True)
    np.testing.assert_array_equal(a.numero, np.arange(1, 1201))
    np.testing.assert_array_equal(a.id, a.tile * 10000 + a.sid)
    exigir(a.id.is_unique and c.fonte.eq("IA_RGB").all(), "Identidade da leitura divergente")
    for k in ["numero", "id", "reg", "fase"]:
        np.testing.assert_array_equal(a[k], c[k])
    a["leitura"] = list("".join(sequencia.split()))
    np.testing.assert_array_equal(a.leitura, c.leitura)
    exigir(a.leitura.isin(list("AGUX")).all(), "Código visual inválido")
    a["y"] = a.leitura.map({"A": 1, "G": 0})
    np.testing.assert_array_equal(a.y, c.y)
    a = a.dropna(subset=["y"])
    # Regra de uso2 do arquivo histórico src/modelar.py.
    a = a.loc[~((a.reg != 0) & (a.fase == "ampliacao")), [*CHAVE, "y"]].astype(int)
    exigir(len(a) == 611, "Contagem de leituras divergente")
    print("1.200 leituras RGB • 611 classificadas e incluídas segundo a partição E2.")
    return a.assign(origem="IA_RGB")


def grade_espacial(recortes, publico):
    if recortes is None:
        # A grade publicada desloca o mínimo original (-12, 1) para (0, 0).
        return None, particionar(publico.assign(linha=publico.linha - 12, coluna=publico.coluna + 1))
    g = ler(recortes / "grade.csv")
    aceitos = g.motivo.eq("aceito")
    g.loc[aceitos, "tile"] = np.arange(aceitos.sum())
    g["reg"] = g.regiao.map({nome: i for i, nome in enumerate(REGIOES)})
    g = particionar(g.rename(columns={"segmentos": "seg"}))
    grade = g.loc[aceitos].reset_index(drop=True).astype({"tile": int})
    exigir(grade.epsg.eq(31982).all(), "Grade fora do SIRGAS 2000 / UTM 22S")
    return g, grade


def acervo(arquivo, recortes, g, grade, segmentos):
    linhas = (AQUI.parent / "fontes.sha256").read_text(encoding="utf-8").splitlines()
    sha = next(s.split()[0] for s in linhas if s.endswith("lotes/Experimentos_R256.zip"))
    with arquivo.open("rb") as f:
        exigir(file_digest(f, "sha256").hexdigest() == sha, "Experimentos_R256.zip divergente")
    with ZipFile(arquivo) as z:
        def csv(nome):
            with z.open(f"out/{nome}.csv") as f:
                return ler(f)
        original = csv("particoes")
        for k in ["tile", "reg", "linha", "coluna", "id_recorte"]:
            np.testing.assert_array_equal(grade[k], original[k], err_msg=k)
        np.testing.assert_array_equal(grade.uso, original.E2)
        p = pontos(csv("rastreio"), g, recortes)
        previa = reproduzir(grade, p, segmentos, arquivo)
        rgb = leituras(previa, z.read("suporte/leitura_rgb.txt").decode(),
                       csv("leitura_visual"))
    return pd.concat([p, rgb], ignore_index=True), previa


def atributos(arquivo, grade, rotulos):
    """Lê em blocos e seleciona os cinco atributos recalculados, sem consultar a classe."""
    from pyarrow.parquet import ParquetFile

    fim = grade.seg.to_numpy().cumsum()
    inicio = fim - grade.seg.to_numpy()
    pos = inicio[rotulos.tile] + rotulos.sid.to_numpy()
    exigir((rotulos.sid.ge(0) & rotulos.sid.lt(grade.seg.to_numpy()[rotulos.tile])).all(),
           "Índice de segmento inválido")
    partes, contagem = [], 0
    for lote in ParquetFile(arquivo).iter_batches(columns=[*CHAVE, *ATRIBUTOS], use_threads=False):
        d = lote.to_pandas()
        idx = np.arange(contagem, contagem + len(d))
        tile = np.searchsorted(fim, idx, side="right")
        np.testing.assert_array_equal(tile, d.tile)
        np.testing.assert_array_equal(idx - inicio[tile], d.sid)
        sub = pos[(pos >= contagem) & (pos < contagem + len(d))] - contagem
        if len(sub):
            partes.append(d.iloc[sub].copy())
        contagem += len(d)
    exigir(contagem == fim[-1] == 1179357, "Matriz de segmentos incompleta")
    print("Atributos extraídos da matriz de", contagem, "segmentos.")
    return pd.concat(partes, ignore_index=True)


def montar(grade, rotulos, valores):
    exigir(rotulos.y.isin([0, 1]).all(), "Rótulo inválido")
    r = rotulos.merge(grade[["tile", "reg", "uso"]], on="tile", validate="m:1")
    r = r.merge(valores, on=CHAVE, validate="1:1")
    exigir(len(r) == len(rotulos) == 1091 and not r.uso.eq("B").any(),
           "Referência perdida ou dentro da faixa de separação")
    r["id"] = r.tile * 10000 + r.sid
    base = r.loc[(r.origem == "pesquisador") & (r.uso == "T"), "ndvi"]
    exigir(len(base) == 316, "Treino incorreto para estimar o limite de NDVI")
    corte = base.quantile(.015, interpolation="linear")
    r["passa"] = (r.ndvi >= corte) & (r.nir_g >= .80) & (r.exg >= .50)
    exigir(r.passa.sum() == 1082, "Quantidade de referências elegíveis divergente")
    print(f"NDVI mínimo {corte:.17g} • 1.091 referências antes do filtro, 1.082 após o filtro.")
    return r[COLUNAS].sort_values("id", ignore_index=True)


def executar(experimentos=None, recortes=None, segmentos=None, saida=None):
    publico = ler(DADOS / "recortes.csv").sort_values("tile", ignore_index=True)
    controle = ler(DADOS / "referencias.csv")
    g, grade = grade_espacial(recortes, publico)
    conferir_grade(grade, publico)
    if experimentos:
        rotulos, previa = acervo(experimentos, recortes, g, grade, segmentos)
    else:
        p = controle.loc[controle.origem == "pesquisador", CHAVE]
        previa = reproduzir(grade, p, segmentos)
        rotulos = controle[[*CHAVE, "y", "origem"]]
        print("Usando a identificação e as classes das referências públicas.")
    rgb = rotulos.loc[rotulos.origem == "IA_RGB", CHAVE]
    exigir(len(rgb) == 611 and (rgb.tile * 10000 + rgb.sid).isin(previa.id).all(),
           "Referência RGB ausente do sorteio")
    valores = (atributos(segmentos, grade, rotulos) if segmentos
               else controle[[*CHAVE, *ATRIBUTOS]])
    r = montar(grade, rotulos, valores)
    pd.testing.assert_frame_equal(r, controle, check_exact=True)
    ativos = r.loc[r.passa]
    resumo = ativos.groupby(["reg", "uso"]).agg(recortes=("tile", "nunique"),
                                                arvores=("y", "sum"), total=("y", "size"))
    resumo["gramineas"] = resumo.total - resumo.arvores
    np.testing.assert_array_equal(resumo.sum(), [412, 741, 1082, 341])
    print(resumo[["recortes", "arvores", "gramineas", "total"]].to_string())
    if saida:
        saida.mkdir(exist_ok=True, parents=True)
        produtos = {"amostra_previa.csv": previa, "referencias.csv": r, "resumo.csv": resumo.reset_index(),
                    "particoes.csv": grade[["tile", "reg", "uso"]]}
        exigir(not any((saida / f).exists() for f in produtos), "Arquivo de saída já existe")
        for nome, quadro in produtos.items():
            quadro.to_csv(saida / nome, index=False, mode="x", lineterminator="\n")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--experimentos", type=Path, help="Experimentos_R256.zip")
    cli.add_argument("--recortes", type=Path, help="Pasta de saída de recortar_256.py")
    cli.add_argument("--segmentos", type=Path, help="Parquet em ordem de tile e sid")
    cli.add_argument("--saida", type=Path, help="Diretório para os quatro CSVs da auditoria")
    args = cli.parse_args()
    if args.experimentos and not args.recortes:
        cli.error("A opção --experimentos exige --recortes.")
    executar(**vars(args))
