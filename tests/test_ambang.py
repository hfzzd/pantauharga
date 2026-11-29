"""Unit test logika ambang harga (pantauharga.ambang)."""

import json
import os
import tempfile
import unittest
from unittest import mock

from pantauharga.ambang import (
    atur_ambang,
    cek_ambang,
    hapus_ambang,
    jalur_ambang,
    muat_ambang,
    simpan_ambang,
)
from pantauharga.harga import tambah_harga


def contoh_daftar():
    """Beras naik melewati ambang; telur tetap di bawah ambang."""
    daftar = []
    tambah_harga(daftar, "beras", "Pasar Minggu", 12000, tanggal="2026-11-26")
    tambah_harga(daftar, "beras", "Pasar Senen", 13500, tanggal="2026-11-28")
    tambah_harga(daftar, "telur", "Pasar Minggu", 28000, tanggal="2026-11-28")
    return daftar


class TestAturAmbang(unittest.TestCase):
    def test_atur_valid(self):
        ambang = {}
        nama = atur_ambang(ambang, "beras", 13000)
        self.assertEqual(nama, "beras")
        self.assertEqual(ambang, {"beras": 13000})

    def test_atur_normalisasi_dan_ubah(self):
        ambang = {}
        nama = atur_ambang(ambang, "  Beras ", 13000)
        self.assertEqual(nama, "beras")
        atur_ambang(ambang, "BERAS", 14000)
        self.assertEqual(ambang, {"beras": 14000})

    def test_atur_tolak_nol(self):
        with self.assertRaises(ValueError):
            atur_ambang({}, "beras", 0)

    def test_atur_tolak_negatif(self):
        with self.assertRaises(ValueError):
            atur_ambang({}, "beras", -5000)

    def test_atur_tolak_bukan_bulat(self):
        for harga in ("13000", 12.5, True, None):
            with self.subTest(harga=harga):
                with self.assertRaises(ValueError):
                    atur_ambang({}, "beras", harga)

    def test_atur_tolak_komoditas_kosong(self):
        for komoditas in ("", "   ", 123):
            with self.subTest(komoditas=komoditas):
                with self.assertRaises(ValueError):
                    atur_ambang({}, komoditas, 13000)


class TestHapusAmbang(unittest.TestCase):
    def test_hapus_yang_ada(self):
        ambang = {"beras": 13000, "telur": 28000}
        self.assertTrue(hapus_ambang(ambang, " BERAS "))
        self.assertEqual(ambang, {"telur": 28000})

    def test_hapus_yang_tidak_ada(self):
        self.assertFalse(hapus_ambang({"beras": 13000}, "gula"))
        self.assertFalse(hapus_ambang({}, "beras"))

    def test_hapus_komoditas_kosong(self):
        with self.assertRaises(ValueError):
            hapus_ambang({"beras": 13000}, "  ")


class TestSimpanMuatAmbang(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.jalur = os.path.join(self.tmp.name, "ambang.json")

    def tearDown(self):
        self.tmp.cleanup()

    def test_simpan_muat_round_trip(self):
        ambang = {"beras": 13000, "telur": 28000}
        simpan_ambang(ambang, self.jalur)
        self.assertEqual(muat_ambang(self.jalur), ambang)

    def test_muat_berkas_belum_ada(self):
        self.assertEqual(muat_ambang(self.jalur), {})

    def test_muat_berkas_rusak(self):
        with open(self.jalur, "w", encoding="utf-8") as berkas:
            berkas.write("{bukan json")
        with self.assertRaises(ValueError):
            muat_ambang(self.jalur)

    def test_muat_bukan_pemetaan(self):
        with open(self.jalur, "w", encoding="utf-8") as berkas:
            json.dump(["beras", 13000], berkas)
        with self.assertRaises(ValueError):
            muat_ambang(self.jalur)

    def test_jalur_ambang_env(self):
        with mock.patch.dict(os.environ,
                             {"PANTAUHARGA_AMBANG": self.jalur}):
            self.assertEqual(jalur_ambang(), self.jalur)


class TestCekAmbang(unittest.TestCase):
    def test_melewati_ambang(self):
        peringatan = cek_ambang(contoh_daftar(), {"beras": 13000})
        self.assertEqual(len(peringatan), 1)
        self.assertEqual(peringatan[0], {
            "komoditas": "beras",
            "harga": 13500,
            "ambang": 13000,
            "selisih": 500,
            "persen": 500 / 13000 * 100,
            "tanggal": "2026-11-28",
            "pasar": "pasar senen",
        })

    def test_harga_terakhir_yang_dicek(self):
        # Harga terakhir (tanggal terbaru) yang melewati, bukan yang lama.
        daftar = []
        tambah_harga(daftar, "beras", "Pasar Minggu", 14000,
                     tanggal="2026-11-26")
        tambah_harga(daftar, "beras", "Pasar Minggu", 12500,
                     tanggal="2026-11-28")
        self.assertEqual(cek_ambang(daftar, {"beras": 13000}), [])

    def test_di_bawah_ambang_tidak_diperingatkan(self):
        self.assertEqual(cek_ambang(contoh_daftar(), {"beras": 20000}), [])

    def test_pas_ambang_tidak_diperingatkan(self):
        daftar = []
        tambah_harga(daftar, "beras", "Pasar Minggu", 13000,
                     tanggal="2026-11-28")
        self.assertEqual(cek_ambang(daftar, {"beras": 13000}), [])

    def test_komoditas_tanpa_data_dilewati(self):
        self.assertEqual(cek_ambang(contoh_daftar(), {"gula": 15000}), [])

    def test_beberapa_komoditas_terurut_nama(self):
        peringatan = cek_ambang(contoh_daftar(),
                                {"telur": 27000, "beras": 13000})
        self.assertEqual([p["komoditas"] for p in peringatan],
                         ["beras", "telur"])
        self.assertEqual(peringatan[1]["selisih"], 1000)


if __name__ == "__main__":
    unittest.main()
