"""Unit test logika data harga (pantauharga.harga)."""

import json
import os
import tempfile
import unittest
from datetime import date

from pantauharga.harga import (
    banding_harga,
    daftar_harga,
    format_rupiah,
    muat_harga,
    simpan_harga,
    tambah_harga,
    tren_harga,
)


def contoh_daftar():
    """Beras di dua pasar, tiga pencatatan; telur satu pencatatan."""
    daftar = []
    tambah_harga(daftar, "Beras", "Pasar Minggu", 12000, tanggal="2026-11-26")
    tambah_harga(daftar, "beras", "Pasar Minggu", 13000, tanggal="2026-11-28")
    tambah_harga(daftar, "beras", "Pasar Senen", 13500, tanggal="2026-11-28")
    tambah_harga(daftar, "telur", "Pasar Minggu", 28000, tanggal="2026-11-28")
    return daftar


class TestTambahHarga(unittest.TestCase):
    def test_tambah_valid(self):
        daftar = []
        entri = tambah_harga(daftar, "beras", "Pasar Minggu", 12500,
                             tanggal="2026-11-28")
        self.assertEqual(entri, {
            "tanggal": "2026-11-28", "komoditas": "beras",
            "pasar": "pasar minggu", "harga": 12500, "satuan": "kg",
        })
        self.assertEqual(len(daftar), 1)

    def test_tanggal_bawaan_hari_ini(self):
        daftar = []
        entri = tambah_harga(daftar, "beras", "Pasar Minggu", 12500)
        self.assertEqual(entri["tanggal"], date.today().isoformat())

    def test_normalisasi_huruf_kecil_dan_spasi(self):
        daftar = []
        entri = tambah_harga(daftar, "  Beras ", "  PASAR Minggu ", 12500,
                             satuan=" KG ", tanggal="2026-11-28")
        self.assertEqual(entri["komoditas"], "beras")
        self.assertEqual(entri["pasar"], "pasar minggu")
        self.assertEqual(entri["satuan"], "kg")

    def test_satuan_lain(self):
        daftar = []
        entri = tambah_harga(daftar, "telur", "Pasar Minggu", 28000,
                             satuan="butir", tanggal="2026-11-28")
        self.assertEqual(entri["satuan"], "butir")

    def test_tolak_harga_nol(self):
        with self.assertRaises(ValueError):
            tambah_harga([], "beras", "Pasar Minggu", 0)

    def test_tolak_harga_negatif(self):
        with self.assertRaises(ValueError):
            tambah_harga([], "beras", "Pasar Minggu", -500)

    def test_tolak_harga_desimal(self):
        with self.assertRaises(ValueError):
            tambah_harga([], "beras", "Pasar Minggu", 12500.5)

    def test_tolak_harga_teks(self):
        with self.assertRaises(ValueError):
            tambah_harga([], "beras", "Pasar Minggu", "12500")

    def test_tolak_harga_boolean(self):
        with self.assertRaises(ValueError):
            tambah_harga([], "beras", "Pasar Minggu", True)

    def test_tolak_tanggal_bulan_tidak_ada(self):
        with self.assertRaises(ValueError):
            tambah_harga([], "beras", "Pasar Minggu", 12500,
                         tanggal="2026-13-40")

    def test_tolak_tanggal_format_salah(self):
        with self.assertRaises(ValueError):
            tambah_harga([], "beras", "Pasar Minggu", 12500,
                         tanggal="28/11/2026")

    def test_tolak_tanggal_bukan_teks(self):
        with self.assertRaises(ValueError):
            tambah_harga([], "beras", "Pasar Minggu", 12500, tanggal=20261128)

    def test_tolak_komoditas_kosong(self):
        with self.assertRaises(ValueError):
            tambah_harga([], "   ", "Pasar Minggu", 12500)

    def test_tolak_pasar_kosong(self):
        with self.assertRaises(ValueError):
            tambah_harga([], "beras", "", 12500)

    def test_tolak_satuan_kosong(self):
        with self.assertRaises(ValueError):
            tambah_harga([], "beras", "Pasar Minggu", 12500, satuan=" ")


class TestDaftarHarga(unittest.TestCase):
    def test_urut_tanggal(self):
        daftar = contoh_daftar()
        hasil = daftar_harga(daftar)
        self.assertEqual(
            [e["tanggal"] for e in hasil],
            ["2026-11-26", "2026-11-28", "2026-11-28", "2026-11-28"],
        )
        self.assertEqual(hasil[0]["harga"], 12000)

    def test_filter_komoditas_tidak_peka_huruf(self):
        hasil = daftar_harga(contoh_daftar(), komoditas="BERAS")
        self.assertEqual(len(hasil), 3)
        self.assertTrue(all(e["komoditas"] == "beras" for e in hasil))

    def test_filter_pasar(self):
        hasil = daftar_harga(contoh_daftar(), pasar="Pasar Senen")
        self.assertEqual(len(hasil), 1)
        self.assertEqual(hasil[0]["harga"], 13500)

    def test_filter_gabungan(self):
        hasil = daftar_harga(contoh_daftar(), komoditas="beras",
                             pasar="pasar minggu")
        self.assertEqual(len(hasil), 2)
        self.assertEqual([e["harga"] for e in hasil], [12000, 13000])

    def test_daftar_kosong(self):
        self.assertEqual(daftar_harga([]), [])

    def test_filter_tidak_ada_hasil(self):
        self.assertEqual(daftar_harga(contoh_daftar(), komoditas="gula"), [])


class TestTrenHarga(unittest.TestCase):
    def test_tren_baris_dan_ringkasan(self):
        baris, ringkasan = tren_harga(contoh_daftar(), "beras")
        self.assertEqual(len(baris), 3)
        # Pencatatan pertama: belum ada pembanding.
        self.assertIsNone(baris[0]["selisih"])
        self.assertIsNone(baris[0]["persen"])
        # 12000 -> 13000: naik Rp1000 (+8,3%).
        self.assertEqual(baris[1]["selisih"], 1000)
        self.assertAlmostEqual(baris[1]["persen"], 1000 / 12000 * 100)
        # 13000 -> 13500: naik Rp500 (+3,8%).
        self.assertEqual(baris[2]["selisih"], 500)
        self.assertAlmostEqual(baris[2]["persen"], 500 / 13000 * 100)
        self.assertEqual(ringkasan["harga_pertama"], 12000)
        self.assertEqual(ringkasan["tanggal_pertama"], "2026-11-26")
        self.assertEqual(ringkasan["harga_terakhir"], 13500)
        self.assertEqual(ringkasan["tanggal_terakhir"], "2026-11-28")
        self.assertEqual(ringkasan["selisih"], 1500)
        self.assertAlmostEqual(ringkasan["persen"], 1500 / 12000 * 100)

    def test_tren_turun(self):
        daftar = []
        tambah_harga(daftar, "cabai", "Pasar Minggu", 50000,
                     tanggal="2026-11-26")
        tambah_harga(daftar, "cabai", "Pasar Minggu", 45000,
                     tanggal="2026-11-28")
        baris, ringkasan = tren_harga(daftar, "cabai")
        self.assertEqual(baris[1]["selisih"], -5000)
        self.assertAlmostEqual(baris[1]["persen"], -10.0)
        self.assertEqual(ringkasan["selisih"], -5000)

    def test_tren_satu_entri(self):
        daftar = []
        tambah_harga(daftar, "telur", "Pasar Minggu", 28000,
                     tanggal="2026-11-28")
        baris, ringkasan = tren_harga(daftar, "telur")
        self.assertEqual(len(baris), 1)
        self.assertIsNone(baris[0]["selisih"])
        self.assertEqual(ringkasan["selisih"], 0)
        self.assertAlmostEqual(ringkasan["persen"], 0.0)

    def test_tren_tidak_dikenal(self):
        baris, ringkasan = tren_harga(contoh_daftar(), "gula")
        self.assertEqual(baris, [])
        self.assertIsNone(ringkasan)


class TestBandingHarga(unittest.TestCase):
    def test_banding_termurah_termahal(self):
        baris, ringkasan = banding_harga(contoh_daftar(), "beras")
        self.assertEqual([b["pasar"] for b in baris],
                         ["pasar minggu", "pasar senen"])
        self.assertEqual(baris[0]["harga"], 13000)
        self.assertEqual(baris[1]["harga"], 13500)
        self.assertEqual(ringkasan["termurah"]["pasar"], "pasar minggu")
        self.assertEqual(ringkasan["termahal"]["pasar"], "pasar senen")
        self.assertEqual(ringkasan["selisih"], 500)
        self.assertAlmostEqual(ringkasan["persen"], 500 / 13000 * 100)

    def test_banding_pakai_harga_terakhir_tiap_pasar(self):
        # Harga lama Pasar Minggu (12000) tidak boleh dipakai lagi.
        baris, _ = banding_harga(contoh_daftar(), "beras")
        self.assertEqual(baris[0]["harga"], 13000)
        self.assertEqual(baris[0]["tanggal"], "2026-11-28")

    def test_banding_satu_pasar(self):
        baris, ringkasan = banding_harga(contoh_daftar(), "telur")
        self.assertEqual(len(baris), 1)
        self.assertEqual(ringkasan["selisih"], 0)
        self.assertIs(ringkasan["termurah"], ringkasan["termahal"])

    def test_banding_tidak_dikenal(self):
        baris, ringkasan = banding_harga(contoh_daftar(), "gula")
        self.assertEqual(baris, [])
        self.assertIsNone(ringkasan)


class TestFormatRupiah(unittest.TestCase):
    def test_format_rupiah(self):
        self.assertEqual(format_rupiah(12500), "Rp12.500")
        self.assertEqual(format_rupiah(0), "Rp0")
        self.assertEqual(format_rupiah(500), "Rp500")
        self.assertEqual(format_rupiah(1000000), "Rp1.000.000")


class TestSimpanMuat(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            jalur = os.path.join(tmp, "harga.json")
            daftar = contoh_daftar()
            simpan_harga(daftar, jalur)
            self.assertEqual(muat_harga(jalur), daftar)

    def test_berkas_belum_ada_kosong(self):
        with tempfile.TemporaryDirectory() as tmp:
            jalur = os.path.join(tmp, "belum-ada.json")
            self.assertEqual(muat_harga(jalur), [])

    def test_berkas_rusak_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            jalur = os.path.join(tmp, "rusak.json")
            with open(jalur, "w", encoding="utf-8") as berkas:
                berkas.write("{bukan json")
            with self.assertRaises(ValueError):
                muat_harga(jalur)

    def test_berkas_bukan_daftar(self):
        with tempfile.TemporaryDirectory() as tmp:
            jalur = os.path.join(tmp, "bukan-daftar.json")
            with open(jalur, "w", encoding="utf-8") as berkas:
                json.dump({"beras": 12500}, berkas)
            with self.assertRaises(ValueError):
                muat_harga(jalur)

    def test_simpan_buat_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            jalur = os.path.join(tmp, "sub", "dalam", "harga.json")
            simpan_harga(contoh_daftar(), jalur)
            self.assertTrue(os.path.exists(jalur))
            self.assertEqual(len(muat_harga(jalur)), 4)


if __name__ == "__main__":
    unittest.main()
