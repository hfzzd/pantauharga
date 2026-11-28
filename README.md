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

## Perintah

| Perintah | Kegunaan |
| --- | --- |
| `catat KOMODITAS PASAR HARGA [--satuan SATUAN] [--tanggal YYYY-MM-DD]` | Catat satu harga |
| `daftar [--komoditas NAMA] [--pasar NAMA]` | Lihat harga yang tercatat |
| `tren KOMODITAS` | Tren harga satu komoditas |
| `banding KOMODITAS` | Bandingkan harga antar pasar |
| `--version` | Tampilkan versi |

## Data

Data tersimpan lokal sebagai JSON di `~/.config/pantauharga/harga-sembako.json`
(atau di jalur pada variabel lingkungan `PANTAUHARGA_DATA`). Tidak ada data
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
Ran 47 tests in 1.334s

OK
```

47 test mencakup: tambah/validasi harga & tanggal, normalisasi huruf
kecil, filter daftar, tren (naik, turun, satu entri, tak dikenal),
banding (termurah/termahal, harga terakhir tiap pasar, satu pasar),
format rupiah, simpan-muat round trip + berkas rusak, serta CLI
end-to-end lewat subprocess (catat/daftar/tren/banding, error ramah
exit 1, `--version`).

Versi saat ini: 0.1.0.

## Rencana

- [x] Day-1: catat + daftar harga
- [x] Day-1: tren harga per komoditas
- [x] Day-1: banding harga antar pasar
- [x] Day-1: unit test + README lengkap
- [ ] Day-2: pengingat ambang harga + ekspor CSV + ringkasan mingguan
