"""Unit test CLI end-to-end lewat subprocess (pantauharga.cli)."""

import csv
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
        self.ambang = os.path.join(self.tmp.name, "ambang.json")
        self.env = dict(os.environ, PANTAUHARGA_DATA=self.data,
                        PANTAUHARGA_AMBANG=self.ambang)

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
        self.assertIn("0.2.0", hasil.stdout)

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

    def test_ambang_pasang_dan_lihat(self):
        pasang = self.jalankan("ambang", "beras", "13000")
        self.assertEqual(pasang.returncode, 0)
        self.assertIn("Ambang beras dipasang: maks Rp13.000.", pasang.stdout)
        lihat = self.jalankan("ambang")
        self.assertEqual(lihat.returncode, 0)
        self.assertIn("beras | maks Rp13.000", lihat.stdout)

    def test_ambang_hapus(self):
        self.jalankan("ambang", "beras", "13000")
        hapus = self.jalankan("ambang", "beras", "--hapus")
        self.assertEqual(hapus.returncode, 0)
        self.assertIn("Ambang beras dihapus.", hapus.stdout)
        lihat = self.jalankan("ambang")
        self.assertIn("Belum ada ambang harga.", lihat.stdout)

    def test_ambang_hapus_tidak_ada_ramah(self):
        hasil = self.jalankan("ambang", "gula", "--hapus")
        self.assertEqual(hasil.returncode, 0)
        self.assertIn("Tidak ada ambang untuk 'gula'.", hasil.stdout)

    def test_cek_ambang_melewati(self):
        self.isi_contoh()
        self.jalankan("ambang", "beras", "12500")
        self.jalankan("ambang", "telur", "29000")
        hasil = self.jalankan("cek-ambang")
        self.assertEqual(hasil.returncode, 0)
        self.assertIn("Harga melewati ambang:", hasil.stdout)
        self.assertIn("beras di pasar minggu (2026-11-28): Rp13.000 — "
                      "melewati ambang Rp12.500 sebesar Rp500 (+4,0%).",
                      hasil.stdout)
        self.assertNotIn("telur", hasil.stdout)

    def test_cek_ambang_aman(self):
        self.isi_contoh()
        self.jalankan("ambang", "beras", "20000")
        self.jalankan("ambang", "telur", "29000")
        hasil = self.jalankan("cek-ambang")
        self.assertEqual(hasil.returncode, 0)
        self.assertIn("Semua harga masih di bawah ambang yang dipasang. Aman.",
                      hasil.stdout)

    def test_cek_ambang_belum_pasang_ramah(self):
        hasil = self.jalankan("cek-ambang")
        self.assertEqual(hasil.returncode, 0)
        self.assertIn("Belum ada ambang harga.", hasil.stdout)

    def test_ambang_nol_exit_1(self):
        hasil = self.jalankan("ambang", "beras", "0")
        self.assertEqual(hasil.returncode, 1)
        self.assertIn("Maaf:", hasil.stderr)
        self.assertIn("Ambang harus berupa bilangan bulat rupiah lebih dari 0.",
                      hasil.stderr)

    def test_ekspor_csv_isi_benar(self):
        self.isi_contoh()
        berkas = os.path.join(self.tmp.name, "harga.csv")
        hasil = self.jalankan("ekspor", berkas)
        self.assertEqual(hasil.returncode, 0)
        self.assertIn(f"Terekspor 4 harga ke {berkas}.", hasil.stdout)
        with open(berkas, encoding="utf-8", newline="") as csv_berkas:
            baris = list(csv.reader(csv_berkas))
        self.assertEqual(baris[0], ["tanggal", "komoditas", "pasar",
                                    "harga", "satuan"])
        self.assertEqual(baris[1:], [
            ["2026-11-26", "beras", "pasar minggu", "12000", "kg"],
            ["2026-11-28", "beras", "pasar minggu", "13000", "kg"],
            ["2026-11-28", "beras", "pasar senen", "13500", "kg"],
            ["2026-11-28", "telur", "pasar minggu", "28000", "kg"],
        ])

    def test_mingguan_angka_benar(self):
        self.isi_contoh()
        hasil = self.jalankan("mingguan", "--tanggal", "2026-11-29")
        self.assertEqual(hasil.returncode, 0)
        self.assertIn("Ringkasan mingguan 2026-11-23 sampai 2026-11-29:",
                      hasil.stdout)
        self.assertIn("beras (3 catatan): Rp12.000 → Rp13.500 "
                      "(naik Rp1.500 (+12,5%)), termurah Rp12.000, "
                      "termahal Rp13.500, rata-rata Rp12.833.",
                      hasil.stdout)
        self.assertIn("telur (1 catatan): Rp28.000 → Rp28.000 (tetap), "
                      "termurah Rp28.000, termahal Rp28.000, "
                      "rata-rata Rp28.000.", hasil.stdout)

    def test_mingguan_tanggal_salah_exit_1(self):
        hasil = self.jalankan("mingguan", "--tanggal", "2026-13-40")
        self.assertEqual(hasil.returncode, 1)
        self.assertIn("Maaf:", hasil.stderr)
        self.assertIn("Tanggal tidak valid", hasil.stderr)

    def test_mingguan_jendela_kosong_ramah(self):
        self.isi_contoh()
        hasil = self.jalankan("mingguan", "--tanggal", "2026-11-01")
        self.assertEqual(hasil.returncode, 0)
        self.assertIn("Belum ada harga tercatat pada 2026-10-26 sampai "
                      "2026-11-01.", hasil.stdout)


if __name__ == "__main__":
    unittest.main()
