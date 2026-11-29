"""Ekspor daftar harga ke berkas CSV."""

import csv


KOLOM = ["tanggal", "komoditas", "pasar", "harga", "satuan"]


def ekspor_csv(daftar, jalur):
    """Tulis daftar harga ke berkas CSV; mengembalikan jumlah baris data."""
    with open(jalur, "w", encoding="utf-8", newline="") as berkas:
        penulis = csv.DictWriter(berkas, fieldnames=KOLOM)
        penulis.writeheader()
        for entri in sorted(daftar, key=lambda e: (e["tanggal"],
                                                   e["komoditas"],
                                                   e["pasar"])):
            penulis.writerow({kolom: entri[kolom] for kolom in KOLOM})
    return len(daftar)
