"""Unit test CLI end-to-end lewat subprocess (pantauharga.cli)."""

import os
import subprocess
import sys
import tempfile
import unittest

PROYEK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class CliTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = os.path.join(self.tmp.name, "harga.json")
        self.env = dict(os.environ, PANTAUHARGA_DATA=self.data)

    def tearDown(self):
        self.tmp.cleanup()

    def jalankan(self, *args):
        """Jalankan `python3 -m pantauharga ...` dengan data terisolasi."""
        return subprocess.run(
            [sys.executable, "-m", "pantauharga", *args],
            cwd=PROYEK, env=self.env,
            capture_output=True, text=True, timeout=30,
        )

    def isi_contoh(self):
        self.jalankan("catat", "beras", "Pasar Minggu", "12000",
                      "--tanggal", "2026-11-26")
        self.jalankan("catat", "beras", "Pasar Minggu", "13000",
                      "--tanggal", "2026-11-28")
        self.jalankan("catat", "beras", "Pasar Senen", "13500",
                      "--tanggal", "2026-11-28")
        self.jalankan("catat", "telur", "Pasar Minggu", "28000",
                      "--tanggal", "2026-11-28")

    def test_version(self):
        hasil = self.jalankan("--version")
        self.assertEqual(hasil.returncode, 0)
        self.assertIn("0.1.0", hasil.stdout)

    def test_ringkasan_kosong(self):
        hasil = self.jalankan()
        self.assertEqual(hasil.returncode, 0)
        self.assertIn("Belum ada harga tercatat", hasil.stdout)

    def test_catat_dan_daftar(self):
        catat = self.jalankan("catat", "beras", "Pasar Minggu", "12500",
                              "--tanggal", "2026-11-28")
        self.assertEqual(catat.returncode, 0)
        self.assertIn("Tercatat: beras di pasar minggu", catat.stdout)
        self.assertIn("Rp12.500/kg (2026-11-28)", catat.stdout)
        daftar = self.jalankan("daftar")
        self.assertEqual(daftar.returncode, 0)
        self.assertIn("beras", daftar.stdout)
        self.assertIn("Rp12.500/kg", daftar.stdout)

    def test_daftar_terurut_dan_filter(self):
        self.isi_contoh()
        daftar = self.jalankan("daftar")
        self.assertEqual(daftar.returncode, 0)
        baris = [b for b in daftar.stdout.splitlines() if b.strip()]
        self.assertEqual(len(baris), 4)
        self.assertIn("2026-11-26", baris[0])
        self.assertIn("Rp12.000", baris[0])
        # Filter komoditas tidak peka huruf besar/kecil.
        beras = self.jalankan("daftar", "--komoditas", "BERAS")
        self.assertEqual(len(beras.stdout.splitlines()), 3)
        senen = self.jalankan("daftar", "--pasar", "Pasar Senen")
        self.assertEqual(len(senen.stdout.splitlines()), 1)
        self.assertIn("Rp13.500", senen.stdout)

    def test_tren(self):
        self.isi_contoh()
        hasil = self.jalankan("tren", "beras")
        self.assertEqual(hasil.returncode, 0)
        self.assertIn("2026-11-26 | pasar minggu | Rp12.000/kg | -",
                      hasil.stdout)
        self.assertIn("naik Rp1.000 (+8,3%)", hasil.stdout)
        self.assertIn("naik Rp500 (+3,8%)", hasil.stdout)
        self.assertIn("Harga pertama Rp12.000 (2026-11-26), harga terakhir "
                      "Rp13.500 (2026-11-28): naik Rp1.500 (+12,5%).",
                      hasil.stdout)

    def test_banding(self):
        self.isi_contoh()
        hasil = self.jalankan("banding", "beras")
        self.assertEqual(hasil.returncode, 0)
        self.assertIn("pasar minggu | Rp13.000/kg (2026-11-28) — termurah",
                      hasil.stdout)
        self.assertIn("pasar senen  | Rp13.500/kg (2026-11-28) — termahal",
                      hasil.stdout)
        self.assertIn("Selisih termurah vs termahal: Rp500 (+3,8%).",
                      hasil.stdout)

    def test_banding_satu_pasar(self):
        self.jalankan("catat", "telur", "Pasar Minggu", "28000",
                      "--tanggal", "2026-11-28")
        hasil = self.jalankan("banding", "telur")
        self.assertEqual(hasil.returncode, 0)
        self.assertIn("termurah & termahal", hasil.stdout)
        self.assertIn("Hanya tercatat di satu pasar.", hasil.stdout)

    def test_tren_tidak_dikenal_ramah(self):
        hasil = self.jalankan("tren", "gula")
        self.assertEqual(hasil.returncode, 0)
        self.assertIn("Belum ada harga tercatat untuk 'gula'.", hasil.stdout)

    def test_banding_tidak_dikenal_ramah(self):
        hasil = self.jalankan("banding", "gula")
        self.assertEqual(hasil.returncode, 0)
        self.assertIn("Belum ada harga tercatat untuk 'gula'.", hasil.stdout)

    def test_catat_harga_nol_exit_1(self):
        hasil = self.jalankan("catat", "beras", "Pasar Minggu", "0")
        self.assertEqual(hasil.returncode, 1)
        self.assertIn("Maaf:", hasil.stderr)
        self.assertIn("Harga harus berupa bilangan bulat rupiah lebih dari 0.",
                      hasil.stderr)

    def test_catat_tanggal_salah_exit_1(self):
        hasil = self.jalankan("catat", "beras", "Pasar Minggu", "12500",
                              "--tanggal", "2026-13-40")
        self.assertEqual(hasil.returncode, 1)
        self.assertIn("Maaf:", hasil.stderr)
        self.assertIn("Tanggal tidak valid", hasil.stderr)

    def test_daftar_kosong_ramah(self):
        hasil = self.jalankan("daftar")
        self.assertEqual(hasil.returncode, 0)
        self.assertIn("Belum ada harga tercatat", hasil.stdout)


if __name__ == "__main__":
    unittest.main()
