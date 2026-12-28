"""Conferência independente dos slides 43 a 45 com o modelo fixo arquivado."""

from tgdm import FEATURES, MODEL, _float32, classify
from verificar import read


def contribuicoes(amostra):
    atributos = [_float32(float(amostra[k])) for k in FEATURES]
    for arvore in MODEL["trees"]:
        no = arvore[0]
        while len(no) == 4:
            j, corte, esquerda, direita = no
            no = arvore[esquerda if atributos[j] <= corte else direita]
        yield no[0]


def main():
    if not __debug__:
        raise RuntimeError("Execute sem -O.")
    registros = {r["id"]: r for r in read("resultado_443.csv")}
    amostras = read("entrada_443.csv")
    assert len(registros) == len(amostras) == len({r["id"] for r in amostras}) == 443
    erros = 0
    proximos = 0
    erros_proximos = 0
    faixas = [0] * 10
    exemplos = {}
    for linha in amostras:
        ref = registros[linha["id"]]
        s, classe = classify(linha)
        assert s == float(ref["tgdm"]) and classe == ref["classe"]
        valores = list(contribuicoes(linha))
        assert len(valores) == 150
        soma = 0.0
        for valor in valores:
            soma += valor
        assert soma / len(valores) == s
        if ref["tile"] == "3924" and ref["sid"] in ("82", "48"):
            exemplos[ref["sid"]] = (round(s, 3), classe)
            assert classe == ref["classe_ref"]
            if ref["sid"] == "82":
                assert [round(float(linha[k]), 4) for k in FEATURES] == [
                    0.0086,
                    0.0309,
                    0.6591,
                ]
                assert [round(v, 4) for v in valores[:3]] == [0.8839, 0.7406, 0.7041]
                assert round(soma, 4) == 106.9473
                print(f"Segmento 82, soma {soma:.4f}, média {s:.3f}.")
        erro = classe != ref["classe_ref"]
        erros += erro
        faixas[next(k for k in range(10) if s <= (k + 1) / 10)] += 1
        if 0.4 < s <= 0.6:
            proximos += 1
            erros_proximos += erro
    assert exemplos == {"48": (0.148, "graminea"), "82": (0.713, "arvore")}
    assert faixas == [9, 33, 13, 15, 18, 40, 54, 69, 68, 124]
    assert (proximos, erros_proximos, erros) == (58, 18, 31)
    print(
        f"No intervalo (0,40 a 0,60], {proximos} de {len(amostras)} segmentos e {erros_proximos} de {erros} erros."
    )


if __name__ == "__main__":
    main()
