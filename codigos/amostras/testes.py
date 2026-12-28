"""Testes rápidos da partição e do filtro com as tabelas públicas."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import pandas as pd

from reconstruir import (ATRIBUTOS, CHAVE, DADOS, conferir_grade, executar, ler, montar,
                         particionar)


class Amostras(unittest.TestCase):
    def setUp(self):
        self.tab = ler(DADOS / "recortes.csv")
        self.r = ler(DADOS / "referencias.csv")
        self.grade = particionar(self.tab.assign(linha=self.tab.linha - 12,
                                                coluna=self.tab.coluna + 1))
        self.y = self.r[[*CHAVE, "y", "origem"]]
        self.x = self.r[[*CHAVE, *ATRIBUTOS]]

    def test_divisao_independe_do_uso_armazenado(self):
        resultado = particionar(self.grade.drop(columns="uso"))
        conferir_grade(resultado, self.tab)
        self.assertEqual(resultado[resultado.uso == "B"].linha.unique().tolist(), [19, 23])

    def test_detecta_permutacao_com_mesmas_contagens(self):
        falso = self.tab.copy()
        i, j = (falso.index[falso.uso == uso][0] for uso in ("T", "V"))
        falso.loc[[i, j], "uso"] = ["V", "T"]
        with self.assertRaises(AssertionError):
            conferir_grade(self.grade, falso)

    def test_rejeita_referencia_duplicada(self):
        y = pd.concat([self.y, self.y.iloc[:1]], ignore_index=True)
        with self.assertRaises(pd.errors.MergeError):
            montar(self.grade, y, self.x)

    def test_rejeita_segmento_ausente(self):
        with self.assertRaises(ValueError):
            montar(self.grade, self.y, self.x.iloc[1:])

    def test_ordenacao_e_filtro(self):
        a = montar(self.grade, self.y.iloc[::-1], self.x.iloc[::-1])
        pd.testing.assert_frame_equal(a, self.r, check_exact=True)
        self.assertEqual(a.loc[~a.passa].uso.value_counts().to_dict(), {"T": 5, "E": 4})
        self.assertEqual(a.loc[a.passa].origem.value_counts().to_dict(),
                         {"IA_RGB": 611, "pesquisador": 471})

    def test_saida_preservada(self):
        with TemporaryDirectory() as d:
            destino = Path(d)
            arquivo = destino / "resumo.csv"
            arquivo.write_text("preservar", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "já existe"):
                executar(saida=destino)
            self.assertEqual(arquivo.read_text(encoding="utf-8"), "preservar")
            self.assertFalse((destino / "referencias.csv").exists())


if __name__ == "__main__":
    unittest.main()
