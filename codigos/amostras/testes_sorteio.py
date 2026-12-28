"""Testa a reconstrução do sorteio sem imagens ou lista de posições do acervo."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

import numpy as np
import pandas as pd

from reconstruir import DADOS, grade_espacial, ler
from sorteio import (HISTORICO, codificar, decodificar, estratificar, plano_amostral,
                     reproduzir, sortear, validar)


class Sorteio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.grade = grade_espacial(None, ler(DADOS / "recortes.csv"))
        cls.g = estratificar(cls.grade)
        cls.tab = pd.read_csv(DADOS / "elegibilidade.csv", dtype={"bits": str})
        cls.grupos = decodificar(cls.g, cls.tab)
        cls.a = sortear(cls.g, cls.grupos)

    def test_arquivo_integral(self):
        self.assertEqual(len(validar(self.a)), 80534)
        np.testing.assert_array_equal(self.a.numero, np.arange(1, 1201))
        self.assertEqual(self.a.id.nunique(), 1200)
        self.assertEqual(self.a.tile.nunique(), 420)
        refs = ler(DADOS / "referencias.csv")
        self.assertTrue(refs.loc[refs.origem == "IA_RGB", "id"].isin(self.a.id).all())
        self.assertFalse(refs.loc[refs.origem == "pesquisador", "id"].isin(self.a.id).any())

    def test_plano_e_pesos(self):
        plano = plano_amostral()
        grupos = self.a.groupby(["reg", "fase", "E1"])
        self.assertEqual(len(grupos), 21)
        self.assertEqual(self.a.groupby("tile").fase.nunique().max(), 1)
        self.assertEqual(self.a.fase.value_counts().to_dict(),
                         {"ampliacao": 480, "nucleo": 480, "externa": 240})
        for chave, d in grupos:
            meta, k = plano[chave]
            self.assertEqual(len(d), meta)
            self.assertTrue(d.groupby("tile").size().eq(k).all())
            np.testing.assert_allclose(d.peso, d.universo_tiles * d.pool / meta, rtol=1e-14)
        for x in self.a.itertuples():
            self.assertIn(x.sid, self.grupos[x.tile])

    def test_semente_de_selecao(self):
        with self.assertRaisesRegex(ValueError, "registro prévio"):
            validar(sortear(self.g, self.grupos, selecao=341928))

    def test_ordem_alterada_mesmos_ids(self):
        outra = sortear(self.g, self.grupos, ordem=43)
        self.assertEqual(set(outra.id), set(self.a.id))
        with self.assertRaisesRegex(ValueError, "registro prévio"):
            validar(outra)

    def test_peso_modificado(self):
        outra = self.a.copy()
        outra.loc[0, "peso"] += 1
        with self.assertRaisesRegex(ValueError, "registro prévio"):
            validar(outra)

    def test_bits_e_preenchimento(self):
        g = pd.DataFrame({"tile": [0, 1], "seg": [3, 9]})
        tab = codificar(g, np.array([1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 1]))
        self.assertEqual(tab.bits.tolist(), ["05", "8201"])
        self.assertEqual([a.tolist() for a in decodificar(g, tab)], [[0, 2], [1, 7, 8]])
        tab.loc[0, "bits"] = "85"
        with self.assertRaisesRegex(ValueError, "inválidos"):
            decodificar(g, tab)

    def test_grade_elegibilidade_fora_de_ordem(self):
        with self.assertRaises(AssertionError):
            decodificar(self.g, self.tab.iloc[::-1])

    def test_sem_recortes_suficientes(self):
        with self.assertRaisesRegex(ValueError, "insuficientes"):
            sortear(self.g, [[]] * len(self.g))

    def test_zip_incoerente(self):
        with TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "controle.zip"
            with ZipFile(arquivo, "w") as z:
                z.writestr("out/registro_previo.sha256", HISTORICO + "  out/amostra_previa.csv")
                z.writestr("out/amostra_previa.csv", b"diferente")
            with self.assertRaisesRegex(ValueError, "histórico"):
                validar(self.a, arquivo)

    def test_preserva_arquivo(self):
        with TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "amostra.csv"
            arquivo.write_bytes(b"original")
            with self.assertRaises(FileExistsError):
                reproduzir(self.grade, saida=arquivo)
            self.assertEqual(arquivo.read_bytes(), b"original")


if __name__ == "__main__":
    unittest.main()
