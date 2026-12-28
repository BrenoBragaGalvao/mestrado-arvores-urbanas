"""Testes públicos das duas fontes históricas e dos limites da grade."""

import json
from pathlib import Path
import unittest

import numpy as np
import pandas as pd
from shapely import box

from grade_256 import AREA, Grade, LADO, NOMES, TREINO, assinatura, impedimento
from recortar_256 import ler_regiao, segmentar
from triagem import decidir

AQUI = Path(__file__).resolve().parent


class Testes(unittest.TestCase):
    def test_fontes(self):
        for linha in (AQUI / "origens.sha256").read_text().splitlines():
            sha, nome = linha.split(maxsplit=1)
            self.assertEqual(assinatura(AQUI / nome), sha, nome)

    def test_bandas(self):
        inventario = {}
        for linha in (AQUI / "ortos.sha256").read_text().splitlines():
            sha, nome = linha.split(maxsplit=1)
            inventario[Path(nome)] = sha
        canais = json.loads((AQUI / "bandas_verificadas_jilin.json").read_text(encoding="utf-8"))
        self.assertEqual(set(canais), set(NOMES))
        for reg in NOMES:
            rgb, multi = ler_regiao(Path("."), reg)
            self.assertIn(rgb, inventario)
            self.assertEqual(inventario[multi], canais[reg]["arquivo_multiespectral_sha256"])
            self.assertTrue(canais[reg]["confirmada"])
            self.assertEqual(canais[reg]["ordem_R_G_B_NIR"], [3, 2, 1, 4])

    def test_grade_relativa(self):
        # A origem é relativa. A conferência geográfica exige os dados externos.
        d = pd.read_csv(AQUI.parents[1] / "dados/recortes.csv")
        self.assertEqual(d.groupby("reg").size().to_list(), [675, 816, 2686, 1521])
        self.assertEqual(d.seg.sum(), 1179357)
        self.assertFalse(d.duplicated(["linha", "coluna"]).any())
        self.assertEqual(len(d) * AREA, 93356032)
        g = Grade(0, 0)
        self.assertEqual(g.celula(128, -128), (1, 1))
        self.assertEqual(g.celula(-1, 1), (-1, -1))
        self.assertEqual(g.poligono(1, 1).area, LADO**2)
        self.assertEqual(g.transform(1, 1) @ (256, 256), (256, -256))

    def test_limites_da_triagem(self):
        # Entradas sintéticas para os valores de fronteira da regra de decisão.
        cl, pri = decidir(
            np.array([np.nan, .50, .51, .51, .51, .51, .51, .51]),
            np.array([10, 10, 0, 6, 7, 7, 7, 7]),
            np.array([0, 0, 0, 0, 0, 3, 3.01, np.inf]),
        )
        np.testing.assert_array_equal(cl, [0, 1, 2, 2, 2, 2, 2, 2])
        np.testing.assert_array_equal(pri, [0, 0, 0, 0, 1, 2, 0, 0])

    def test_exclusoes(self):
        zona = box(0, 0, 128, 128)
        externa = list(NOMES)[1]
        self.assertEqual(impedimento(zona, TREINO, zona, set(), "a"), "")
        self.assertEqual(impedimento(zona, externa, zona, set(), "a"), "sobreposicao_area1")
        self.assertEqual(impedimento(box(153, 0, 281, 128), externa, zona, set(), "b"), "faixa_25m")
        fora = box(154, 0, 282, 128)
        self.assertEqual(impedimento(fora, externa, zona, set(), "b"), "")
        self.assertEqual(impedimento(fora, externa, zona, {"b"}, "b"), "duplicata_geografica")

    def test_segmentacao_constante(self):
        # Entrada de teste, sem qualquer dado ou resultado de campo.
        rgb = np.zeros((3, 256, 256), dtype=np.uint8)
        ms = np.full((4, 256, 256), 1000, dtype=np.uint16)
        ms[3] = 3000
        rotulos, n, x = segmentar(rgb, ms)
        np.testing.assert_array_equal(n, np.bincount(rotulos.ravel()))
        self.assertEqual(n.sum(), 256**2)
        np.testing.assert_allclose(x[:, 0], 1000 / 65535)
        np.testing.assert_array_equal(x[:, 1], 0)
        np.testing.assert_allclose(x[:, 2], 0.5)
        with self.assertRaises(ValueError):
            segmentar(rgb, ms[:3])


if __name__ == "__main__":
    unittest.main()
