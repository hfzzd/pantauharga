"""Ambang harga: pengingat saat harga sembako melewati batas yang dipasang.

Ambang disimpan sebagai pemetaan nama komoditas -> harga maksimum (rupiah)
dalam berkas JSON terpisah di samping berkas data harga.
"""

import json
import os

from .harga import jalur_data


def jalur_ambang():
    """Jalur berkas ambang; bisa diarahkan lewat env PANTAUHARGA_AMBANG."""
    env = os.environ.get("PANTAUHARGA_AMBANG")
    if env:
        return env
    return os.path.join(os.path.dirname(jalur_data()), "ambang.json")


def muat_ambang(jalur=None):
    """Muat pemetaan ambang; berkas belum ada berarti belum ada ambang."""
    jalur = jalur or jalur_ambang()
    if not os.path.exists(jalur):
        return {}
    try:
        with open(jalur, encoding="utf-8") as berkas:
            data = json.load(berkas)
    except (json.JSONDecodeError, OSError) as exc:
        raise ValueError(
            f"Berkas ambang rusak atau tidak bisa dibaca: {jalur}"
        ) from exc
    if not isinstance(data, dict):
        raise ValueError(
            f"Berkas ambang rusak: isinya harus berupa pemetaan ambang ({jalur})"
        )
    return data


def simpan_ambang(ambang, jalur=None):
    """Simpan pemetaan ambang (membuat folder bila belum ada)."""
    jalur = jalur or jalur_ambang()
    folder = os.path.dirname(jalur)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(jalur, "w", encoding="utf-8") as berkas:
        json.dump(ambang, berkas, ensure_ascii=False, indent=2)
        berkas.write("\n")


def atur_ambang(ambang, komoditas, harga):
    """Pasang (atau ubah) ambang maksimum satu komoditas.

    Mengembalikan nama komoditas yang dinormalisasi.
    """
    if isinstance(harga, bool) or not isinstance(harga, int) or harga <= 0:
        raise ValueError("Ambang harus berupa bilangan bulat rupiah lebih dari 0.")
    if not isinstance(komoditas, str) or not komoditas.strip():
        raise ValueError("Komoditas harus berupa teks yang tidak kosong.")
    nama = komoditas.strip().lower()
    ambang[nama] = harga
    return nama


def hapus_ambang(ambang, komoditas):
    """Hapus ambang satu komoditas; True bila ambang itu memang ada."""
    if not isinstance(komoditas, str) or not komoditas.strip():
        raise ValueError("Komoditas harus berupa teks yang tidak kosong.")
    return ambang.pop(komoditas.strip().lower(), None) is not None


def cek_ambang(daftar, ambang):
    """Harga terakhir tiap komoditas yang melewati ambangnya.

    Mengembalikan daftar peringatan, masing-masing berisi komoditas,
    harga terakhir, ambang, selisih (Rp) dan persen di atas ambang,
    beserta tanggal dan pasar pencatatan terakhir itu.
    """
    peringatan = []
    for nama, batas in sorted(ambang.items()):
        entri = [e for e in daftar if e["komoditas"] == nama]
        if not entri:
            continue
        terakhir = max(entri, key=lambda e: e["tanggal"])
        if terakhir["harga"] > batas:
            selisih = terakhir["harga"] - batas
            persen = selisih / batas * 100 if batas else 0.0
            peringatan.append({
                "komoditas": nama,
                "harga": terakhir["harga"],
                "ambang": batas,
                "selisih": selisih,
                "persen": persen,
                "tanggal": terakhir["tanggal"],
                "pasar": terakhir["pasar"],
            })
    return peringatan
