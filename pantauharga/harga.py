"""Penyimpanan dan logika data harga sembako.

Data adalah daftar entri, satu entri per pencatatan harga:

    {"tanggal": "2026-11-28", "komoditas": "beras",
     "pasar": "pasar minggu", "harga": 12500, "satuan": "kg"}
"""

import json
import os
from datetime import date


def jalur_data():
    """Jalur berkas data; bisa diarahkan lewat env PANTAUHARGA_DATA."""
    env = os.environ.get("PANTAUHARGA_DATA")
    if env:
        return env
    return os.path.join(
        os.path.expanduser("~"), ".config", "pantauharga", "harga-sembako.json"
    )


def muat_harga(jalur=None):
    """Muat daftar harga; berkas belum ada berarti daftar kosong."""
    jalur = jalur or jalur_data()
    if not os.path.exists(jalur):
        return []
    try:
        with open(jalur, encoding="utf-8") as berkas:
            data = json.load(berkas)
    except (json.JSONDecodeError, OSError) as exc:
        raise ValueError(
            f"Berkas data rusak atau tidak bisa dibaca: {jalur}"
        ) from exc
    if not isinstance(data, list):
        raise ValueError(
            f"Berkas data rusak: isinya harus berupa daftar harga ({jalur})"
        )
    return data


def simpan_harga(daftar, jalur=None):
    """Simpan daftar harga (membuat folder bila belum ada)."""
    jalur = jalur or jalur_data()
    folder = os.path.dirname(jalur)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(jalur, "w", encoding="utf-8") as berkas:
        json.dump(daftar, berkas, ensure_ascii=False, indent=2)
        berkas.write("\n")


def _normalisasi_teks(nilai, nama):
    if not isinstance(nilai, str) or not nilai.strip():
        raise ValueError(f"{nama} harus berupa teks yang tidak kosong.")
    return nilai.strip().lower()


def _validasi_tanggal(tanggal):
    if tanggal is None:
        return date.today().isoformat()
    if not isinstance(tanggal, str):
        raise ValueError("Tanggal harus berupa teks dengan format YYYY-MM-DD.")
    try:
        tahun, bulan, hari = (int(bagian) for bagian in tanggal.split("-"))
        return date(tahun, bulan, hari).isoformat()
    except (ValueError, TypeError):
        raise ValueError(
            "Tanggal tidak valid, pakai format YYYY-MM-DD, contoh 2026-11-28."
        ) from None


def tambah_harga(daftar, komoditas, pasar, harga, satuan="kg", tanggal=None):
    """Tambah satu entri harga ke daftar (daftar diubah di tempat)."""
    if isinstance(harga, bool) or not isinstance(harga, int) or harga <= 0:
        raise ValueError("Harga harus berupa bilangan bulat rupiah lebih dari 0.")
    entri = {
        "tanggal": _validasi_tanggal(tanggal),
        "komoditas": _normalisasi_teks(komoditas, "Komoditas"),
        "pasar": _normalisasi_teks(pasar, "Pasar"),
        "harga": harga,
        "satuan": _normalisasi_teks(satuan, "Satuan"),
    }
    daftar.append(entri)
    return entri


def daftar_harga(daftar, komoditas=None, pasar=None):
    """Daftar harga terurut tanggal, boleh disaring per komoditas/pasar."""
    hasil = list(daftar)
    if komoditas is not None:
        nama = komoditas.strip().lower()
        hasil = [e for e in hasil if e["komoditas"] == nama]
    if pasar is not None:
        nama = pasar.strip().lower()
        hasil = [e for e in hasil if e["pasar"] == nama]
    hasil.sort(key=lambda e: (e["tanggal"], e["komoditas"], e["pasar"]))
    return hasil


def format_rupiah(nilai):
    """12500 -> 'Rp12.500'."""
    return "Rp" + f"{nilai:,}".replace(",", ".")
