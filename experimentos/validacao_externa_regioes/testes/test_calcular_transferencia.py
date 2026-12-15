"""Testes sintéticos do protocolo de transferência geográfica."""
import sys
from pathlib import Path
from zipfile import ZipFile

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
import shapely
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import historico_transferencia_500m as tr


def base(regiao, deslocamento):
    i = np.arange(505)
    x = 480000 + deslocamento + (i % 10) * 501
    y = 6710000 + (i // 10) * 7
    arvore = i % 2 == 0
    arvore[:8] = True
    dados = gpd.GeoDataFrame(dict(
        id=i, classe=np.where(arvore, "arvore", "grama"),
        mean_intensity=i + deslocamento, mean_edges=i % 23, mean_ndvi=arvore * .3,
    ), geometry=shapely.box(x, y, x + 2, y + 2), crs=31982)
    if regiao != "Area1":
        dados["segmento_id"] = i
        dados["regiao"] = regiao
        dados["bloco500"] = [f"{u // 500}_{v // 500}" for u, v in zip(x + 1, y + 1)]
        dados["chm_max5"] = np.where(arvore, 5., 0.)
    return dados


@pytest.mark.parametrize("comparar", [False, True])
def test_ajuste_restrito_a_area1_sem_dependencia_de_resultados(tmp_path, monkeypatch, comparar):
    pacote = tmp_path / "dados.zip"
    with ZipFile(pacote, "w") as z:
        for j, regiao in enumerate(["Area1", *tr.REGIOES]):
            arquivo = tmp_path / f"{regiao}_505.gpkg"
            base(regiao, j * 10000).to_file(arquivo)
            z.write(arquivo, arquivo.name)

    ajustes, classificadores = [], []
    fit_scaler, fit_modelo = StandardScaler.fit, LogisticRegression.fit

    def auditar_scaler(self, x, *args, **kwargs):
        np.testing.assert_array_equal(x.mean_intensity.to_numpy(), np.arange(505))
        ajustes.append(x.shape)
        return fit_scaler(self, x, *args, **kwargs)

    def auditar_modelo(self, x, y, *args, **kwargs):
        classificadores.append(x.shape)
        return fit_modelo(self, x, y, *args, **kwargs)

    monkeypatch.setattr(StandardScaler, "fit", auditar_scaler)
    monkeypatch.setattr(LogisticRegression, "fit", auditar_modelo)
    out = tmp_path / "saida"
    resumo = tr.executar(pacote, out, comparar)
    assert ajustes == classificadores == ([(505, 2), (505, 3)] if comparar else [(505, 3)])
    assert set(resumo.regiao) == set(tr.REGIOES)
    assert resumo.n.eq(100).all() and len(resumo) == 3 * (1 + comparar)
    pred = pd.read_csv(out / "predicoes_externas.csv")
    assert len(pred) == 1515 * (1 + comparar)
    assert not pred.duplicated(["regiao", "configuracao", "id"]).any()
    assert pd.read_csv(out / "resumo.csv").regiao.tolist() == list(tr.REGIOES.values())
    assert not any("regional" in p.name or "pareado" in p.name for p in out.iterdir())


def test_rejeita_vazamento_de_geometrias_ou_rotulos():
    regiao = next(iter(tr.REGIOES))
    dados = base(regiao, 0)
    with pytest.raises(ValueError, match="25 m"):
        tr.blocos_externos(base("Area1", 0), dados, regiao)
    with pytest.raises(ValueError, match="rótulos originais"):
        tr.validar_base(dados, "Area1")
    dados.loc[dados.classe == "grama", "chm_max5"] = .5
    with pytest.raises(ValueError, match="CHMv2"):
        tr.validar_base(dados, regiao)


def test_rejeita_troca_de_regiao_e_bloco():
    regiao = next(iter(tr.REGIOES))
    dados = base(regiao, 10000)
    with pytest.raises(ValueError, match="região inconsistente"):
        tr.validar_base(dados, list(tr.REGIOES)[1])
    dados.loc[0, "bloco500"] = "incorreto"
    with pytest.raises(ValueError, match="Blocos"):
        tr.blocos_externos(base("Area1", 0), dados, regiao)
