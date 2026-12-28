"""Testes locais. Execute python experimentos/testes_validacao_cruzada.py -v."""
import tempfile
import unittest
from pathlib import Path

import validacao_cruzada as cv
import numpy as np
import pandas as pd


class TesteValidacaoCruzada(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grade, r, cls.params = cv.carregar(None)
        cls.g = cv.distribuir(cls.grade, r)
        cls.r = r.join(cls.g.set_index("tile").grupo, on="tile")

    def test_recorte_inteiro_e_cobertura(self):
        self.assertEqual(len(self.g), 5698)
        self.assertEqual(self.g.numero.tolist(), list(range(1, 5699)))
        self.assertEqual(self.r.tile.nunique(), 413)
        self.assertEqual(self.r.loc[self.r.passa, "tile"].nunique(), 412)
        rotacao = self.g.filter(regex=r"^rodada_\d+$")
        for uso, n in (("treino", 8), ("validacao", 1), ("teste", 1)):
            self.assertTrue(rotacao.eq(uso).sum(axis=1).eq(n).all())
        for base in (self.r, self.r.loc[self.r.passa]):
            vistos = []
            for i in range(1, 11):
                t, v, e = cv.separar(base, i)
                a, b, c = map(set, [t.tile, v.tile, e.tile])
                self.assertFalse(a & b or a & c or b & c)
                self.assertEqual(set(e.reg), {0, 1, 2, 3})
                self.assertEqual(set(v.grupo), {i % 10 + 1})
                self.assertEqual(set(e.grupo), {i})
                vistos.extend(e.id)
            self.assertCountEqual(vistos, base.id)

    def test_independente_da_ordem_e_das_classes(self):
        alterada = self.r.iloc[::-1].copy()
        alterada["y"] = 1 - alterada.y
        pd.testing.assert_frame_equal(cv.distribuir(self.grade.iloc[::-1], alterada), self.g)

    def test_impede_divisao_do_mesmo_recorte(self):
        alterada = self.r.copy()
        i = alterada[alterada.tile.duplicated()].index[0]
        grupo = int(alterada.loc[i, "grupo"])
        alterada.loc[i, "grupo"] = grupo % 10 + 1
        with self.assertRaisesRegex(ValueError, "Recorte dividido"):
            cv.separar(alterada, grupo)

    def test_percentil_original_e_filtro(self):
        limiar = cv.corte_ndvi(self.r[self.r.uso.eq("T")])
        self.assertAlmostEqual(limiar, 0.27775748527724714, places=14)
        np.testing.assert_array_equal(cv.candidatos(self.r, limiar), self.r.passa)

    def test_rotulos_do_teste_nao_afetam_previsao_ou_selecao(self):
        params = {k: self.params[k] for k in [("ET", 1), ("LR", 1)]}
        def executar(r):
            reg, p = cv.rodar(r, params, "por_treino", 1, None)
            return (reg["ndvi_min"], reg["escolha_na_validacao"], p.drop(columns="y"))
        alterada = self.r.copy()
        mascara = alterada.grupo.eq(1)
        alterada.loc[mascara, "y"] = 1 - alterada.loc[mascara, "y"]
        a, b = executar(self.r), executar(alterada)
        self.assertEqual(a[:2], b[:2])
        pd.testing.assert_frame_equal(a[2], b[2])

    def test_rejeicao_nao_some_da_metrica(self):
        m = cv.medir([0, 1, 1, 0], [0, 1, -1, 1])
        self.assertEqual((m["acertos"], m["rejeitados"], m["n"]), (2, 1, 4))
        self.assertEqual((m["acuracia"], m["cobertura"]), (.5, .75))
        self.assertAlmostEqual(m["f1_macro"], (2 / 3 + 1 / 2) / 2)

    def test_calibracao_tgdi_contra_busca_exaustiva(self):
        tr = pd.DataFrame({"tgdi": [2., 2., 3., 4., 5.], "y": [1, 0, 1, 0, 1]})
        cortes = [2., 2.5, 3.5, 4.5, np.nextafter(5., np.inf)]
        esperado = max(cortes, key=lambda c: cv.medir(tr.y, (tr.tgdi < c).astype(int))["f1_macro"])
        self.assertEqual(cv.calibrar_tgdi(tr), esperado)

    def test_csv_publico_parcial_nao_pode_substituir_pan_integral(self):
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            cv.carregar(cv.m.DADOS / "tgdi.csv")

    def test_resumo_distingue_media_das_rodadas_e_global(self):
        linhas = []
        for i in range(1, 11):
            for j in range(2 if i == 1 else 1):
                linhas.append(dict(id=i*10+j, tile=i, reg=0, y=0, protocolo="exemplo",
                                   rodada=i, etapa="teste", estimador=int(i == 1)))
        _, media, geral = cv.resumir(pd.DataFrame(linhas))
        self.assertAlmostEqual(media.acuracia_media.item(), .9)
        self.assertAlmostEqual(media.acuracia_dp.item(), np.sqrt(.1))
        self.assertAlmostEqual(geral.loc[geral.regiao.eq("Todas"), "acuracia"].item(), 9/11)

    def test_complemento_sem_duplicacao(self):
        original = cv.m.ler_tgdi()
        completo = cv.unir_publicos()
        self.assertEqual(len(original), 894)
        self.assertEqual(len(completo), 1091)
        self.assertEqual(set(completo.index), set(self.r.id))
        outros = self.r.loc[~self.r.id.isin(original.index)]
        self.assertEqual(len(outros), 197)
        self.assertEqual((outros.uso.eq("E") & outros.passa).sum(), 188)
        self.assertEqual((~outros.passa).sum(), 9)
        self.assertTrue(set(cv.m.COLUNAS_TGDI).issubset(self.r))
        pd.testing.assert_frame_equal(completo.loc[original.index], original, check_exact=True)

    def test_assinatura_do_complemento(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as raiz, patch.object(cv.m, "DADOS", Path(raiz)):
            (cv.m.DADOS / "tgdi_complemento.csv").write_bytes(b"id,tgdi\n1,0\n")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                cv.unir_publicos()

    def test_preserva_resultados_existentes(self):
        with tempfile.TemporaryDirectory() as nome:
            with self.assertRaisesRegex(ValueError, "pasta nova"):
                cv.executar(Path(nome))


if __name__ == "__main__":
    unittest.main()
