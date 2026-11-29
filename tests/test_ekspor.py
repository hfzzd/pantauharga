"""Unit test ekspor CSV (pantauharga.ekspor)."""

import csv
import os
import tempfile
import unittest

from pantauharga.ekspor import KOLOM, ekspor_csv
from pantauharga.harga import tambah_harga


def contoh_daftar():
    """Sengaja tidak terurut: telur dulu, lalu beras dua pasar."""
    daftar = []
    tambah_harga(daftar, "telur", "Pasar Minggu", 28000, tanggal="2026-11-28")
    tambah_harga(daftar, "beras", "Pasar Senen", 13500, tanggal="2026-11-28")
    tambah_harga(daftar, "beras", "Pasar Minggu", 12000, tanggal="2026-11-26")
    return daftar


class TestEksporCsv(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.jalur = os.path.join(self.tmp.name, "harga.csv")

    def tearDown(self):
        self.tmp.cleanup()

    def _baca(self):
        with open(self.jalur, encoding="utf-8", newline="") as berkas:
            return list(csv.reader(berkas))

    def test_header_tepat(self):
        ekspor_csv(contoh_daftar(), self.jalur)
        baris = self._baca()
        self.assertEqual(baris[0], ["tanggal", "komoditas", "pasar",
                                    "harga", "satuan"])
        self.assertEqual(KOLOM, ["tanggal", "komoditas", "pasar",
                                 "harga", "satuan"])

    def test_isi_baris_terurut(self):
        jumlah = ekspor_csv(contoh_daftar(), self.jalur)
        self.assertEqual(jumlah, 3)
        baris = self._baca()
        self.assertEqual(baris[1:], [
            ["2026-11-26", "beras", "pasar minggu", "12000", "kg"],
            ["2026-11-28", "beras", "pasar senen", "13500", "kg"],
            ["2026-11-28", "telur", "pasar minggu", "28000", "kg"],
        ])

    def test_judul_pasar_berkoma_dikutip(self):
        daftar = []
        tambah_harga(daftar, "beras", "Pasar Minggu, Blok A", 12500,
                     tanggal="2026-11-28")
        ekspor_csv(daftar, self.jalur)
        with open(self.jalur, encoding="utf-8") as berkas:
            mentah = berkas.read()
        self.assertIn('"pasar minggu, blok a"', mentah)
        baris = self._baca()
        self.assertEqual(baris[1][2], "pasar minggu, blok a")

    def test_ekspor_kosong_hanya_header(self):
        jumlah = ekspor_csv([], self.jalur)
        self.assertEqual(jumlah, 0)
        self.assertEqual(self._baca(), [["tanggal", "komoditas", "pasar",
                                         "harga", "satuan"]])


if __name__ == "__main__":
    unittest.main()
