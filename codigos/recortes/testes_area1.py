"""Testes públicos da reconstrução da Área 1 com rasters e limites sintéticos."""

import hashlib
from pathlib import Path
import tempfile
import unittest

import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.windows import Window
from shapely import box

from area1 import CONTROLES, instalar, janela, processar, reconstruir


class TestesArea1(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.pasta = Path(temp.name)
        self.tr = from_origin(0, 7, 1, 1)

    def origem(self, canais):
        p = self.pasta / "teste.tif"
        tipo = "uint8" if canais == 3 else "uint16"
        pixels = np.random.default_rng(46).integers(
            0, 256 if canais == 3 else 4096, size=(canais, 7, 9), dtype=tipo
        )
        with rasterio.open(p, "w", driver="GTiff", width=9, height=7, count=canais,
                           dtype=tipo, crs="EPSG:31982", transform=self.tr) as t:
            t.write(pixels)
        return p, pixels

    def conferir(self, canais):
        p, pixels = self.origem(canais)
        pol = box(-1.1, 0.7, 7.9, 6.8).difference(box(2.1, 3.1, 3.9, 4.9))
        esperado = np.zeros((canais, 5, 8), dtype=pixels.dtype)
        esperado[:, :, 1:] = pixels[:, 1:6, :7]
        esperado[:, 1:3, 3:5] = 0
        destino = self.pasta / "saida.tif"
        with rasterio.open(p) as fonte:
            w = janela(fonte, pol)
            self.assertEqual(w, Window(-1, 1, 8, 5))
            grade = fonte.window_transform(w)
            controles = processar(fonte, pol, w)
            self.assertEqual(controles, processar(fonte, pol, w, destino))
            with self.assertRaises(FileExistsError):
                processar(fonte, pol, w, destino)
        intercalado = esperado.transpose(1, 2, 0).astype(esperado.dtype.newbyteorder("<"))
        self.assertEqual(controles[1], hashlib.sha256(intercalado.tobytes()).hexdigest())
        with rasterio.open(destino) as saida:
            self.assertEqual(saida.crs.to_epsg(), 31982)
            self.assertEqual(saida.transform, grade)
            self.assertEqual(saida.nodata, None if canais == 3 else 0)
            np.testing.assert_array_equal(saida.read(), esperado)

    def test_rgb_sem_interpolacao(self):
        self.conferir(3)

    def test_multi_sem_troca_de_bandas(self):
        self.conferir(4)

    def test_limite_menor_que_um_pixel(self):
        with rasterio.open(self.origem(3)[0]) as fonte:
            with self.assertRaises(ValueError):
                janela(fonte, box(0.1, 0.1, 0.5, 0.5))

    def test_preservar_saida_anterior(self):
        with self.assertRaises(FileExistsError):
            reconstruir(self.pasta, self.pasta)

    def test_completar_preserva_arquivo_existente(self):
        destino = self.pasta / "area1"
        destino.mkdir()
        anterior = destino / "AOI_NEW_MULTI.tif"
        anterior.write_bytes(b"controle")
        with self.assertRaises(FileExistsError):
            reconstruir(self.pasta, completar=True)
        self.assertEqual(anterior.read_bytes(), b"controle")
        self.assertFalse((destino / "AOI_RGB_NEW.tif").exists())

    def test_completar_recusa_pasta_vinculada(self):
        arq = self.pasta / "origem"
        arq.mkdir()
        try:
            (self.pasta / "area1").symlink_to(arq, target_is_directory=True)
        except OSError:
            self.skipTest("Ambiente sem permissão para links simbólicos")
        with self.assertRaisesRegex(ValueError, "pastas reais"):
            reconstruir(self.pasta, completar=True)
        self.assertFalse(list(arq.iterdir()))

    def test_completar_rejeita_duas_saidas(self):
        with self.assertRaises(ValueError):
            reconstruir(self.pasta, self.pasta / "extra", completar=True)

    def test_instalacao_sem_sobrescrita(self):
        temporaria = self.pasta / "tmp"
        temporaria.mkdir()
        nomes = [nome for nome, _, _ in CONTROLES.values()]
        for nome in nomes:
            (temporaria / nome).write_text(nome)
        anterior = self.pasta / nomes[-1]
        anterior.write_text("existente")
        with self.assertRaises(FileExistsError):
            instalar(temporaria, self.pasta)
        self.assertFalse((self.pasta / nomes[0]).exists())
        self.assertEqual(anterior.read_text(), "existente")
        anterior.unlink()
        instalar(temporaria, self.pasta)
        for nome in nomes:
            (temporaria / nome).unlink()
            self.assertEqual((self.pasta / nome).read_text(), nome)

    def test_recusar_fonte_errada(self):
        pasta = self.pasta / "sagrada_familia_caxias"
        pasta.mkdir()
        (pasta / "rgb.tif").write_bytes(b"teste")
        with self.assertRaisesRegex(ValueError, "inventário"):
            reconstruir(self.pasta)


if __name__ == "__main__":
    unittest.main()
