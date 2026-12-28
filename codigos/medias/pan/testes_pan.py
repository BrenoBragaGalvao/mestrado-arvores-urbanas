"""Testes da extração e conferência opcional com o acervo da pesquisa."""

import argparse
from hashlib import file_digest
from io import BytesIO
from pathlib import Path
import unittest
from zipfile import ZipFile

import cv2 as cv
import numpy as np
import pandas as pd

import extrair


class AuditoriaPAN(unittest.TestCase):
    def test_canny_preserva_dn(self):
        rng = np.random.default_rng(2026)
        x = rng.integers(0, 256, (256, 256), dtype="uint8")
        esperado = cv.Canny(x, 0, 0) > 0
        np.testing.assert_array_equal(extrair.canny(x.astype("uint16")), esperado)
        np.testing.assert_array_equal(extrair.canny(x.astype("uint16") * 16), esperado)
        for img in [np.dstack([x] * 3).astype("uint16"), x, x.astype("uint16")+4096]:
            with self.assertRaises(ValueError):
                extrair.canny(img)

    def test_cinco_bandas_e_logaritmo(self):
        s = np.zeros((256, 256), dtype="uint16")
        ms = np.stack([s + i for i in (400, 500, 600, 700)])
        p = s + 800
        a = extrair.atributos(ms, p, s)
        self.assertEqual(a["brilho5"][0], 600)
        self.assertTrue(np.isnan(a["tgdi"][0]))
        p[:, 128:] = 1200
        b = extrair.atributos(ms, p, s)
        self.assertEqual(b["canny_pan"][0], 1/256)
        self.assertAlmostEqual(b["tgdi"][0], np.log10(256)*640)


class Acervo(unittest.TestCase):
    pacote = None
    extracao = None
    bandas = None
    sensores = list(extrair.REGIOES)

    @classmethod
    def setUpClass(cls):
        if cls.pacote is None:
            raise unittest.SkipTest("Informe --pan para conferir o acervo privado")
        with cls.pacote.open("rb") as arq:
            if file_digest(arq, "sha256").hexdigest() != (
                "b665918040c800e37094d5548efa69b010a9ac4575095a24b3efa12b75e67f2e"
            ):
                raise ValueError("Arquivo de controle PAN diferente do acervo")
        cls.regioes = [r for s in cls.sensores for r in extrair.REGIOES[s]]

    def dados(self, nome):
        with ZipFile(self.pacote) as z, z.open("dados/" + nome) as arq:
            return pd.read_csv(arq, float_precision="round_trip")

    def test_registro_e_origem(self):
        with ZipFile(self.pacote) as z:
            linhas = z.read("dados/produtos.sha256").decode().splitlines()
        for sensor, esperado in extrair.PRODUTOS.items():
            self.assertEqual({r.split()[0] for r in linhas if sensor in r}, esperado)
        cenas = self.dados("cenas.csv")
        self.assertEqual(cenas.sha256_tif.nunique(), 8)
        self.assertTrue(cenas.DataBits.eq(12).all())
        self.assertEqual(cenas.SceneID.nunique(), 4)
        for _, par in cenas.groupby("SceneID"):
            self.assertEqual(sorted(par.FUSMethod), ["B-G-R-NIR", "PAN"])
        c = self.dados("controle_bandas.csv")
        self.assertEqual(c.tile.nunique(), 413)
        self.assertTrue(c.DN_dif.gt(0).all())
        r = self.dados("registro_integral.csv")
        self.assertEqual(len(r), 5698)
        self.assertEqual(set(r.tile), set(range(5698)))
        self.assertEqual(set(r.cena), set(cenas.SceneID))
        self.assertTrue(r[["zeros_pan", "zeros_mss"]].eq(0).all().all())

    def test_avisos_de_alinhamento(self):
        """Confere os avisos da grade completa e sua relação com as amostras."""
        reg = self.dados("registro_integral.csv")
        self.assertTrue(reg.ncc_pan.ge(0.80).all())
        avisos = reg.loc[reg.ncc_mss < 0.60]
        self.assertEqual(avisos.tile.nunique(), 21)
        self.assertTrue(avisos.reg.eq(2).all())
        refs = self.dados("referencias.csv")
        self.assertFalse(refs.tile.isin(avisos.tile).any())
        print("Controle integral • 21 avisos MSS em Lomba Grande, sem referências")

    def test_extracao(self):
        if not self.extracao:
            self.skipTest("Informe --extracao para comparar os arquivos gerados")
        refs = self.dados("referencias.csv")
        ids = refs[refs.reg.isin(self.regioes)].id
        orig = self.dados("atributos.csv")
        todos = self.extracao / "todos.parquet"
        reg = self.dados("registro_integral.csv" if todos.is_file() else "registro.csv")
        reg = reg[reg.reg.isin(self.regioes)]
        cenas = self.dados("cenas.csv")
        for nome, controle in [
            ("cenas.csv", cenas[cenas.SceneID.isin(reg.cena)]),
            ("registro.csv", reg),
            ("atributos.csv", orig[orig.id.isin(ids)]),
        ]:
            obtido = pd.read_csv(self.extracao / nome, float_precision="round_trip")
            pd.testing.assert_frame_equal(obtido, controle.reset_index(drop=True), check_exact=True)
            print(nome, len(obtido), "linhas idênticas ao controle")

        if set(self.sensores) == set(extrair.REGIOES):
            # A reprodução das médias verifica o SHA-256 do CSV completo.
            with ZipFile(self.pacote) as z:
                self.assertTrue(
                    (self.extracao / "atributos.csv").read_bytes() == z.read("dados/atributos.csv"),
                    "O CSV de atributos difere em bytes do controle das médias",
                )
        if todos.is_file():
            self.conferir_censo(todos)

    def conferir_censo(self, todos):
        """Compara o TGDI e a fração de bordas após o filtro de vegetação."""
        tab = pd.read_parquet(todos)
        self.assertTrue(tab.id.is_unique)
        np.testing.assert_array_equal(tab.tile * 10000 + tab.sid, tab.id)
        rec = self.dados("recortes.csv")
        segmentos = rec[rec.reg.isin(self.regioes)].set_index("tile").seg.sort_index()
        np.testing.assert_array_equal(tab.groupby("tile").size().index, segmentos.index)
        np.testing.assert_array_equal(tab.groupby("tile").size(), segmentos)
        p = pd.read_csv(extrair.BASE / "dados/percentis.csv", float_precision="round_trip")
        limiar = p.loc[p.regra == .015, "corte"].item()
        passou = (tab.ndvi >= limiar) & (tab.nir_g >= .8) & (tab.exg >= .5)
        colunas = ["id", "reg", "tile", "sid", "tgdi", "canny_pan"]
        with ZipFile(self.pacote) as z:
            censo = pd.read_parquet(
                BytesIO(z.read("resultados/previsoes_censo.parquet")), columns=colunas
            )
        controle = censo[censo.reg.isin(self.regioes)].reset_index(drop=True)
        obtido = tab.loc[passou, colunas].reset_index(drop=True)
        pd.testing.assert_frame_equal(obtido, controle, check_exact=True)
        print("Censo", len(obtido), "segmentos conferidos após o filtro")

    def test_bandas(self):
        if not self.bandas:
            self.skipTest("Informe --bandas para comparar o controle das bandas")
        orig = self.dados("controle_bandas.csv")
        controle = orig[orig.reg.isin(self.regioes)].reset_index(drop=True)
        obtido = pd.read_csv(self.bandas, float_precision="round_trip")
        pd.testing.assert_frame_equal(obtido, controle, check_exact=True)
        print("Controle das bandas", len(obtido), "linhas idênticas ao controle")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pan", type=Path, help="TGDI_RS_PAN_codigo_e_resultados.zip")
    p.add_argument("--extracao", type=Path, help="Pasta gerada por extrair.py")
    p.add_argument("--bandas", type=Path, help="CSV gerado por controle_bandas.py")
    p.add_argument("--sensores", nargs="+", choices=extrair.REGIOES, default=list(extrair.REGIOES))
    args = p.parse_args()
    if (args.extracao or args.bandas) and not args.pan:
        p.error("Para conferir a extração ou o controle, informe --pan")
    Acervo.pacote, Acervo.extracao = args.pan, args.extracao
    Acervo.bandas, Acervo.sensores = args.bandas, args.sensores
    unittest.main(argv=[__file__], verbosity=2)
