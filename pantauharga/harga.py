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


def tren_harga(daftar, komoditas):
    """Riwayat harga satu komoditas terurut tanggal.

    Mengembalikan (baris, ringkasan). Setiap baris berisi tanggal, pasar,
    harga, satuan, serta selisih (Rp) dan persen vs pencatatan
    sebelumnya — keduanya None pada pencatatan pertama. Ringkasan berisi
    harga pertama, harga terakhir, selisih dan persennya; keduanya None
    bila komoditas tidak ditemukan.
    """
    nama = komoditas.strip().lower()
    entri = [e for e in daftar if e["komoditas"] == nama]
    entri.sort(key=lambda e: (e["tanggal"], e["pasar"]))
    baris = []
    sebelumnya = None
    for e in entri:
        selisih = persen = None
        if sebelumnya is not None:
            selisih = e["harga"] - sebelumnya
            persen = selisih / sebelumnya * 100 if sebelumnya else 0.0
        baris.append({
            "tanggal": e["tanggal"],
            "pasar": e["pasar"],
            "harga": e["harga"],
            "satuan": e["satuan"],
            "selisih": selisih,
            "persen": persen,
        })
        sebelumnya = e["harga"]
    ringkasan = None
    if baris:
        pertama, terakhir = baris[0], baris[-1]
        selisih = terakhir["harga"] - pertama["harga"]
        persen = selisih / pertama["harga"] * 100 if pertama["harga"] else 0.0
        ringkasan = {
            "harga_pertama": pertama["harga"],
            "tanggal_pertama": pertama["tanggal"],
            "harga_terakhir": terakhir["harga"],
            "tanggal_terakhir": terakhir["tanggal"],
            "selisih": selisih,
            "persen": persen,
        }
    return baris, ringkasan


def banding_harga(daftar, komoditas):
    """Harga terakhir tiap pasar untuk satu komoditas.

    Mengembalikan (baris, ringkasan). Baris berisi harga terakhir tiap
    pasar, terurut dari termurah. Ringkasan berisi entri termurah dan
    termahal beserta selisih (Rp) dan persennya (terhadap harga
    termurah); keduanya None bila komoditas tidak ditemukan.
    """
    nama = komoditas.strip().lower()
    entri = [e for e in daftar if e["komoditas"] == nama]
    terakhir = {}
    for e in sorted(entri, key=lambda e: e["tanggal"]):
        terakhir[e["pasar"]] = e
    baris = sorted(terakhir.values(), key=lambda e: e["harga"])
    ringkasan = None
    if baris:
        termurah, termahal = baris[0], baris[-1]
        selisih = termahal["harga"] - termurah["harga"]
        persen = selisih / termurah["harga"] * 100 if termurah["harga"] else 0.0
        ringkasan = {
            "termurah": termurah,
            "termahal": termahal,
            "selisih": selisih,
            "persen": persen,
        }
    return baris, ringkasan
