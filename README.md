# PantauHarga

Pencatat dan pemantau harga sembako Indonesia — catat harga di pasarmu,
lihat trennya naik atau turun, dan bandingkan harga antar pasar supaya
belanja lebih hemat.

Harga sembako di Indonesia berubah-ubah tiap minggu: beras naik sebelum
panen, cabai melonjak saat musim hujan. PantauHarga membantumu mencatat
harga yang kamu temui dan menjawab dua pertanyaan sederhana: *berapa harga
terakhir?* dan *di pasar mana paling murah?*

## Cara pakai

Catat harga beras di pasar (harga per kg, tanggal hari ini):

```bash
$ python3 -m pantauharga catat beras "Pasar Minggu" 12500
Tercatat: beras di pasar minggu — Rp12.500/kg (2026-11-28)
```

Nama komoditas dan pasar disimpan huruf kecil semua, jadi `Beras`,
`BERAS`, dan `beras` dianggap sama. Tanggal boleh diisi sendiri dengan
`--tanggal YYYY-MM-DD`; kalau tidak diisi, dipakai tanggal hari ini.

Contoh rangkaian pencatatan (tanggal 26 dan 28 November 2026):

```bash
$ python3 -m pantauharga catat beras "Pasar Minggu" 12000 --tanggal 2026-11-26
Tercatat: beras di pasar minggu — Rp12.000/kg (2026-11-26)
$ python3 -m pantauharga catat beras "Pasar Minggu" 13000 --tanggal 2026-11-28
Tercatat: beras di pasar minggu — Rp13.000/kg (2026-11-28)
$ python3 -m pantauharga catat beras "Pasar Senen" 13500 --tanggal 2026-11-28
Tercatat: beras di pasar senen — Rp13.500/kg (2026-11-28)
$ python3 -m pantauharga catat telur "Pasar Minggu" 28000 --tanggal 2026-11-28
Tercatat: telur di pasar minggu — Rp28.000/kg (2026-11-28)
```

Lihat semua harga yang tercatat, terurut tanggal:

```bash
$ python3 -m pantauharga daftar
2026-11-26 | beras | pasar minggu | Rp12.000/kg
2026-11-28 | beras | pasar minggu | Rp13.000/kg
2026-11-28 | beras | pasar senen  | Rp13.500/kg
2026-11-28 | telur | pasar minggu | Rp28.000/kg
```

Saring daftarnya, misalnya hanya beras atau hanya satu pasar:

```bash
$ python3 -m pantauharga daftar --komoditas beras
$ python3 -m pantauharga daftar --pasar "Pasar Senen"
```

Lihat tren harga satu komoditas — selisih dan persen vs pencatatan
sebelumnya, plus ringkasan harga pertama vs terakhir:

```bash
$ python3 -m pantauharga tren beras
Tren harga beras:
2026-11-26 | pasar minggu | Rp12.000/kg | -
2026-11-28 | pasar minggu | Rp13.000/kg | naik Rp1.000 (+8,3%)
2026-11-28 | pasar senen  | Rp13.500/kg | naik Rp500 (+3,8%)
Harga pertama Rp12.000 (2026-11-26), harga terakhir Rp13.500 (2026-11-28): naik Rp1.500 (+12,5%).
```

Bandingkan harga terakhir tiap pasar untuk satu komoditas — yang
termurah dan termahal ditandai, lengkap dengan selisihnya:

```bash
$ python3 -m pantauharga banding beras
Banding harga beras (harga terakhir tiap pasar):
pasar minggu | Rp13.000/kg (2026-11-28) — termurah
pasar senen  | Rp13.500/kg (2026-11-28) — termahal
Selisih termurah vs termahal: Rp500 (+3,8%).
```

Jalankan tanpa perintah untuk ringkasan singkat — berapa harga, komoditas,
dan pasar yang sudah tercatat.

## Ambang harga

Pasang pengingat harga maksimum per komoditas, lalu cek mana saja yang
sudah melewatinya. Contoh di bawah memakai catatan baru: beras
Rp12.000 (26 Nov) lalu Rp13.500 (28 Nov), telur Rp27.000 (28 Nov).

```bash
$ python3 -m pantauharga ambang beras 13000
Ambang beras dipasang: maks Rp13.000.
$ python3 -m pantauharga ambang telur 28000
Ambang telur dipasang: maks Rp28.000.
$ python3 -m pantauharga ambang
beras | maks Rp13.000
telur | maks Rp28.000
$ python3 -m pantauharga cek-ambang
Harga melewati ambang:
beras di pasar minggu (2026-11-28): Rp13.500 — melewati ambang Rp13.000 sebesar Rp500 (+3,8%).
```

Telur tidak muncul karena harga terakhirnya (Rp27.000) masih di bawah
ambangnya (Rp28.000). Ambang dicek terhadap harga terakhir yang
tercatat untuk komoditas itu.

Hapus ambang yang sudah tidak perlu:

```bash
$ python3 -m pantauharga ambang beras --hapus
Ambang beras dihapus.
$ python3 -m pantauharga cek-ambang
Semua harga masih di bawah ambang yang dipasang. Aman.
```

## Ekspor CSV

Ekspor semua harga yang tercatat ke berkas CSV (kolom
`tanggal,komoditas,pasar,harga,satuan`, terurut tanggal):

```bash
$ python3 -m pantauharga ekspor harga-sembako.csv
Terekspor 3 harga ke harga-sembako.csv.
```

Isi berkasnya:

```csv
tanggal,komoditas,pasar,harga,satuan
2026-11-26,beras,pasar minggu,12000,kg
2026-11-28,beras,pasar minggu,13500,kg
2026-11-28,telur,pasar minggu,27000,kg
```

Tanpa nama berkas, hasilnya disimpan sebagai `harga-sembako.csv` di
folder saat ini. Nama pasar yang mengandung koma dikutip otomatis
supaya CSV tetap valid.

## Ringkasan mingguan

Lihat ringkasan 7 hari terakhir per komoditas — jumlah catatan, harga
pertama vs terakhir beserta selisih dan persennya, plus termurah,
termahal, dan rata-rata:

```bash
$ python3 -m pantauharga mingguan --tanggal 2026-11-29
Ringkasan mingguan 2026-11-23 sampai 2026-11-29:
beras (2 catatan): Rp12.000 → Rp13.500 (naik Rp1.500 (+12,5%)), termurah Rp12.000, termahal Rp13.500, rata-rata Rp12.750.
telur (1 catatan): Rp27.000 → Rp27.000 (tetap), termurah Rp27.000, termahal Rp27.000, rata-rata Rp27.000.
```

Tanpa `--tanggal`, jendela 7 hari berakhir hari ini. Catatan di luar
jendela tidak ikut dihitung.

## Perintah

| Perintah | Kegunaan |
| --- | --- |
| `catat KOMODITAS PASAR HARGA [--satuan SATUAN] [--tanggal YYYY-MM-DD]` | Catat satu harga |
| `daftar [--komoditas NAMA] [--pasar NAMA]` | Lihat harga yang tercatat |
| `tren KOMODITAS` | Tren harga satu komoditas |
| `banding KOMODITAS` | Bandingkan harga antar pasar |
| `ambang` | Lihat semua ambang yang dipasang |
| `ambang KOMODITAS HARGA` | Pasang ambang harga maksimum |
| `ambang KOMODITAS --hapus` | Hapus ambang satu komoditas |
| `cek-ambang` | Cek harga yang melewati ambang |
| `ekspor [BERKAS]` | Ekspor harga ke CSV (bawaan `harga-sembako.csv`) |
| `mingguan [--tanggal YYYY-MM-DD]` | Ringkasan 7 hari terakhir |
| `--version` | Tampilkan versi |

## Data

Data tersimpan lokal sebagai JSON di `~/.config/pantauharga/harga-sembako.json`
(atau di jalur pada variabel lingkungan `PANTAUHARGA_DATA`). Ambang
tersimpan di `ambang.json` di folder yang sama (atau di jalur pada
variabel lingkungan `PANTAUHARGA_AMBANG`). Tidak ada data
yang dikirim ke mana pun.

Satu entri data terlihat seperti ini:

```json
{
  "tanggal": "2026-11-28",
  "komoditas": "beras",
  "pasar": "pasar minggu",
  "harga": 12500,
  "satuan": "kg"
}
```

## Kesalahan yang ramah

Input yang tidak valid ditolak dengan pesan yang jelas dan kode keluar 1,
tanpa traceback:

```bash
$ python3 -m pantauharga catat beras "Pasar Minggu" 0
Maaf: Harga harus berupa bilangan bulat rupiah lebih dari 0.
$ python3 -m pantauharga catat beras "Pasar Minggu" 12500 --tanggal 2026-13-40
Maaf: Tanggal tidak valid, pakai format YYYY-MM-DD, contoh 2026-11-28.
```

Komoditas yang belum pernah dicatat tidak dianggap kesalahan — `tren`
dan `banding` cukup memberi tahu bahwa belum ada harga untuknya (kode
keluar 0).

## Pengembangan

Jalankan unit test:

```bash
$ python3 -m unittest discover -s tests
Ran 90 tests in 3.207s

OK
```

90 test mencakup: tambah/validasi harga & tanggal, normalisasi huruf
kecil, filter daftar, tren (naik, turun, satu entri, tak dikenal),
banding (termurah/termahal, harga terakhir tiap pasar, satu pasar),
format rupiah, simpan-muat round trip + berkas rusak, ambang
(atur/hapus/validasi, cek melewati/di bawah/pas ambang, tanpa data),
ekspor CSV (header, isi terurut, pasar berkoma dikutip), ringkasan
mingguan (jendela 7 hari, selisih + persen, termurah/termahal/rata-rata,
di luar jendela tidak ikut), serta CLI end-to-end lewat subprocess
(catat/daftar/tren/banding, ambang/cek-ambang/ekspor/mingguan, error
ramah exit 1, `--version`).

Versi saat ini: 0.2.0.

## Rencana

- [x] Day-1: catat + daftar harga
- [x] Day-1: tren harga per komoditas
- [x] Day-1: banding harga antar pasar
- [x] Day-1: unit test + README lengkap
- [x] Day-2: pengingat ambang harga + ekspor CSV + ringkasan mingguan
- [x] Day-2: unit test + README lengkap
