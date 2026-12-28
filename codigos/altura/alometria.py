"""Refaz as regressões do slide 30. Origem e adaptações em README.md."""

import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from sklearn.model_selection import GroupKFold


PASTA = Path(__file__).resolve().parent
BLOCOS = (250, 500)

# Funções recuperadas de historico_alometria.py. A escala de x é 10 m.
# O limite de 40 m é um parâmetro numérico do ajuste histórico.
MODEL_NAMES = [
    'Linear', 'Logaritmico', 'Inverso', 'Quadratico', 'Cubico', 'Potencial',
    'Composto', 'Curva_S', 'Logistico', 'Crescimento', 'Exponencial',
]
U = 40.0


def predict(name, x, p):
    x = np.asarray(x, float)
    p = np.asarray(p, float)
    if name == 'Linear':
        v = p[0] + p[1] * x
    elif name == 'Logaritmico':
        v = p[0] + p[1] * np.log(x)
    elif name == 'Inverso':
        v = p[0] - p[1] / x
    elif name == 'Quadratico':
        v = p[0] + p[1] * x + p[2] * x * x
    elif name == 'Cubico':
        v = p[0] + p[1] * x + p[2] * x * x + p[3] * x * x * x
    elif name == 'Potencial':
        v = p[0] * x ** p[1]
    elif name == 'Composto':
        v = p[0] * np.exp(np.log(p[1]) * x)
    elif name == 'Curva_S':
        v = np.exp(np.clip(p[0] - p[1] / x, -20, 5))
    elif name == 'Logistico':
        v = 1 / (1 / U + p[0] * np.exp(np.log(p[1]) * x))
    elif name == 'Crescimento':
        v = np.exp(np.clip(p[0] + p[1] * x, -20, 5))
    elif name == 'Exponencial':
        v = p[0] * np.exp(np.clip(p[1] * x, -20, 5))
    else:
        raise ValueError(name)
    return np.clip(v, 0, U)


def setup(name, mean_h):
    h = max(0.1, float(mean_h))
    if name == 'Linear':
        return ([h / 2, 1.0], [0, 0], [40, 30])
    if name == 'Logaritmico':
        return ([h, 1.0], [0, 0], [40, 30])
    if name == 'Inverso':
        return ([h, 1.0], [0, 0], [40, 30])
    if name == 'Quadratico':
        return ([h / 2, 1.0, 0.1], [0, 0, 0], [40, 30, 30])
    if name == 'Cubico':
        return ([h / 2, 1.0, 0.1, 0.01], [0, 0, 0, 0], [40, 30, 30, 30])
    if name == 'Potencial':
        return ([h, 0.2], [0, 0], [40, 2.5])
    if name == 'Composto':
        return ([h, 1.02], [0, 1], [40, 4])
    if name == 'Curva_S':
        return ([float(np.log(h)), 0.2], [-9, 0], [4, 20])
    if name == 'Logistico':
        return ([0.1, 0.8], [0, 0.05], [100, 1])
    if name == 'Crescimento':
        return ([float(np.log(h)), 0.05], [-9, 0], [4, 3])
    if name == 'Exponencial':
        return ([h, 0.05], [0, 0], [40, 3])
    raise ValueError(name)


def fit(name, x, y):
    if name == 'Controle_constante':
        return np.array([float(np.median(y))])
    p0, lo, hi = setup(name, np.median(y))
    p0 = np.clip(np.asarray(p0, float), np.asarray(lo) + 1e-07, np.asarray(hi) - 1e-07)
    try:
        opt = least_squares(
            lambda p: predict(name, x, p) - y, p0, bounds=(lo, hi),
            loss='soft_l1', f_scale=3, max_nfev=150,
        )
    except (ValueError, FloatingPointError) as ex:
        raise RuntimeError(f'Falha na familia {name}: {ex}') from ex
    if not np.isfinite(opt.x).all():
        raise RuntimeError(name + ' params nao finitos')
    return opt.x


def forecast(name, x, p):
    if name == 'Controle_constante':
        return np.full(x.shape, p[0], float)
    return predict(name, x, p)


def splits(ids, gr, xy, k=5, embargo=25):
    ng = len(np.unique(gr[ids]))
    if ng < k:
        raise RuntimeError(f'Grupos espaciais insuficientes: {ng}')
    out = []
    for itr, ite in GroupKFold(n_splits=k).split(ids, groups=gr[ids]):
        tr, te = (ids[itr], ids[ite])
        dis, _ = cKDTree(xy[te]).query(xy[tr])
        tr = tr[dis >= embargo]
        if len(tr) < 15 or len(te) < 3:
            raise RuntimeError('Fold invalido apos embargo')
        out.append((tr, te))
    return out


def conferir_origem(pacote, dados, particoes):
    """Reconstrói os grupos de teste e o embargo sem exportar coordenadas."""
    from pyproj import Transformer

    with ZipFile(pacote) as arquivo:
        base = arquivo.read("suporte/alometria.csv")
        previsoes = arquivo.read("prev/out/alometria/v3_11_familias_meta_257_previsoes.csv")
    if sha256(base).hexdigest() != "546ef9c48ca921b452e2072c3c84baa38e1eb737bdfa189d14304cd8e2a952c6":
        raise ValueError("A base do pacote difere da versão de referência.")
    if sha256(previsoes).hexdigest() != "dc0d7c940a32f3cbb681caa046f7d8eb1c7e308699858b36af17f7cf5348de4f":
        raise ValueError("As previsões do pacote diferem da versão de referência.")

    historico = pd.read_csv(BytesIO(previsoes), float_precision="round_trip")
    pd.testing.assert_frame_equal(historico[dados.columns], dados, check_exact=True)
    pontos = pd.read_csv(BytesIO(base)).sort_values("ponto_id").reset_index(drop=True)
    for coluna in ("ponto_id", "altura_meta_pixel_m", "altura_meta_max_5m_m"):
        np.testing.assert_array_equal(pontos[coluna], dados[coluna])
    largura = 2 * np.sqrt(pontos.area_superpixel_m2.to_numpy(float) / np.pi)
    np.testing.assert_array_equal(largura, dados.largura_circular_superpixel_equiv_m)

    projecao = Transformer.from_crs(4326, 31982, always_xy=True)
    xy = np.column_stack(projecao.transform(pontos.longitude, pontos.latitude))
    refeito = pontos[["ponto_id"]].copy()
    for bloco in BLOCOS:
        grupos = np.array([f"{int(np.floor(a/bloco))}_{int(np.floor(b/bloco))}" for a, b in xy])
        for i, (tr, te) in enumerate(splits(np.arange(len(pontos)), grupos, xy), 1):
            situacao = np.full(len(pontos), "X")
            situacao[tr] = "T"
            situacao[te] = "E"
            refeito[f"b{bloco}_{i}"] = situacao
    pd.testing.assert_frame_equal(refeito, particoes, check_exact=True)
    print("As larguras, as partições e as 28 colunas públicas conferem com o arquivo original.")


def avaliar(dados, particoes, bloco):
    """Treina a partir da largura equivalente e do máximo do CHMv2 em 5 m."""
    x = dados.largura_circular_superpixel_equiv_m.to_numpy(float) / 10.0
    y = dados.altura_meta_max_5m_m.to_numpy(float)
    nomes = MODEL_NAMES + ["Controle_constante"]
    pred = {nome: np.full(len(dados), np.nan) for nome in nomes}
    grupos = particoes[[f"b{bloco}_{i}" for i in range(1, 6)]].to_numpy()
    if not np.isin(grupos, ["T", "E", "X"]).all() or not ((grupos == "E").sum(axis=1) == 1).all():
        raise ValueError(f"Partições inválidas na grade de {bloco} m.")
    for grupo in grupos.T:
        tr, te = grupo == "T", grupo == "E"
        for nome in nomes:
            prm = fit(nome, x[tr], y[tr])
            pred[nome][te] = forecast(nome, x[te], prm)

    # As previsões publicadas são lidas aqui, depois dos ajustes.
    for nome in nomes:
        np.testing.assert_allclose(
            pred[nome], dados[f"raio5_{bloco}m_{nome}"], atol=1e-6, rtol=0,
            equal_nan=False, err_msg=f"{nome}, grade de {bloco} m",
        )
    return pd.DataFrame(pred, index=dados.ponto_id)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pacote", type=Path, help="Caminho privado para Experimentos_R256.zip")
    args = parser.parse_args()

    dados = pd.read_csv(PASTA.parents[1] / "dados/alometria.csv", float_precision="round_trip")
    folds = (PASTA / "particoes.csv").read_bytes().replace(b"\r\n", b"\n")
    if sha256(folds).hexdigest() != "9227d011704f2a3b1326cc63ce5898dd21f7c7bd554ddc5e3b574c504013b11f":
        raise ValueError("As partições diferem das recuperadas do experimento.")
    particoes = pd.read_csv(BytesIO(folds))
    np.testing.assert_array_equal(dados.ponto_id, particoes.ponto_id)
    if args.pacote:
        conferir_origem(args.pacote, dados, particoes)

    for bloco in BLOCOS:
        pred = avaliar(dados, particoes, bloco)
        print(f"Grade de {bloco} m conferida em {len(pred)} pontos, 11 famílias e controle.")
        if bloco == 250:
            print("Ponto 37 do slide 30, em metros")
            for nome in MODEL_NAMES:
                print(f"{nome:15s} {pred.at[37, nome]:.3f}".replace(".", ","))
            caso = dados.set_index("ponto_id").loc[37]
            print(
                f"CHMv2 no ponto {caso.altura_meta_pixel_m:g} m, "
                f"máximo em 5 m {caso.altura_meta_max_5m_m:g} m."
            )


if __name__ == "__main__":
    main()
