"""Unit test ringkasan mingguan (pantauharga.mingguan)."""

import unittest
from datetime import date, timedelta

from pantauharga.harga import tambah_harga
from pantauharga.mingguan import ringkasan_mingguan


def contoh_daftar():
    """Beras tiga pencatatan dalam jendela + satu di luar jendela."""
    daftar = []
    tambah_harga(daftar, "beras", "Pasar Minggu", 11000, tanggal="2026-11-22")
    tambah_harga(daftar, "beras", "Pasar Minggu", 12000, tanggal="2026-11-23")
    tambah_harga(daftar, "beras", "Pasar Minggu", 13000, tanggal="2026-11-26")
    tambah_harga(daftar, "beras", "Pasar Senen", 13500, tanggal="2026-11-29")
    tambah_harga(daftar, "telur", "Pasar Minggu", 28000, tanggal="2026-11-28")
    return daftar


class TestRingkasanMingguan(unittest.TestCase):
    def test_jendela_tujuh_hari(self):
        _baris, periode = ringkasan_mingguan(contoh_daftar(),
                                             akhir=date(2026, 11, 29))
        self.assertEqual(periode, {"awal": "2026-11-23",
                                   "akhir": "2026-11-29"})

    def test_harga_pertama_terakhir_selisih_persen(self):
        baris, _periode = ringkasan_mingguan(contoh_daftar(),
                                             akhir=date(2026, 11, 29))
        beras = next(b for b in baris if b["komoditas"] == "beras")
        self.assertEqual(beras["harga_pertama"], 12000)
        self.assertEqual(beras["harga_terakhir"], 13500)
        self.assertEqual(beras["selisih"], 1500)
        self.assertAlmostEqual(beras["persen"], 12.5)

    def test_termurah_termahal_rata_rata(self):
        baris, _periode = ringkasan_mingguan(contoh_daftar(),
                                             akhir=date(2026, 11, 29))
        beras = next(b for b in baris if b["komoditas"] == "beras")
        self.assertEqual(beras["termurah"], 12000)
        self.assertEqual(beras["termahal"], 13500)
        self.assertEqual(beras["rata_rata"], 12833)  # (12000+13000+13500)/3

    def test_entri_di_luar_jendela_tidak_ikut(self):
        baris, _periode = ringkasan_mingguan(contoh_daftar(),
                                             akhir=date(2026, 11, 29))
        beras = next(b for b in baris if b["komoditas"] == "beras")
        self.assertEqual(beras["jumlah"], 3)  # bukan 4: 2026-11-22 di luar
        self.assertEqual(beras["harga_pertama"], 12000)  # bukan 11000

    def test_satu_catatan_tetap(self):
        baris, _periode = ringkasan_mingguan(contoh_daftar(),
                                             akhir=date(2026, 11, 29))
        telur = next(b for b in baris if b["komoditas"] == "telur")
        self.assertEqual(telur, {
            "komoditas": "telur", "jumlah": 1,
            "harga_pertama": 28000, "harga_terakhir": 28000,
            "selisih": 0, "persen": 0.0,
            "termurah": 28000, "termahal": 28000, "rata_rata": 28000,
        })

    def test_komoditas_terurut_nama(self):
        baris, _periode = ringkasan_mingguan(contoh_daftar(),
                                             akhir=date(2026, 11, 29))
        self.assertEqual([b["komoditas"] for b in baris],
                         ["beras", "telur"])

    def test_daftar_kosong(self):
        baris, periode = ringkasan_mingguan([], akhir=date(2026, 11, 29))
        self.assertEqual(baris, [])
        self.assertEqual(periode, {"awal": "2026-11-23",
                                   "akhir": "2026-11-29"})

    def test_akhir_bawaan_hari_ini(self):
        hari_ini = date.today()
        _baris, periode = ringkasan_mingguan([])
        self.assertEqual(periode["akhir"], hari_ini.isoformat())
        self.assertEqual(periode["awal"],
                         (hari_ini - timedelta(days=6)).isoformat())


if __name__ == "__main__":
    unittest.main()
