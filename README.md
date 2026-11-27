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
Tercatat: beras di Pasar Minggu — Rp12.500/kg (2026-11-28)
```

Lihat semua harga yang tercatat:

```bash
$ python3 -m pantauharga daftar
2026-11-28 | beras        | Pasar Minggu  | Rp12.500/kg
2026-11-28 | telur        | Pasar Minggu  | Rp28.000/kg
```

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

## Rencana

- [x] Day-1: catat + daftar harga
- [ ] Day-1: tren harga per komoditas
- [ ] Day-1: banding harga antar pasar
- [ ] Day-1: unit test + README lengkap
- [ ] Day-2: pengingat ambang harga + ekspor CSV + ringkasan mingguan
