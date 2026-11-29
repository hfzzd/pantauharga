"""Ringkasan mingguan: harga 7 hari terakhir per komoditas."""

from datetime import date, timedelta


def ringkasan_mingguan(daftar, akhir=None):
    """Ringkasan 7 hari terakhir (berakhir di `akhir`, bawaan: hari ini).

    Mengembalikan (baris, periode). Setiap baris berisi komoditas, jumlah
    pencatatan dalam seminggu, harga pertama dan terakhir beserta selisih
    (Rp) dan persennya, harga termurah dan termahal, dan harga rata-rata.
    Periode berisi tanggal awal dan akhir jendela.
    """
    if akhir is None:
        akhir = date.today()
    awal = akhir - timedelta(days=6)
    periode = {"awal": awal.isoformat(), "akhir": akhir.isoformat()}
    per_komoditas = {}
    for entri in daftar:
        tanggal = entri["tanggal"]
        if periode["awal"] <= tanggal <= periode["akhir"]:
            per_komoditas.setdefault(entri["komoditas"], []).append(entri)
    baris = []
    for nama in sorted(per_komoditas):
        entri = sorted(per_komoditas[nama], key=lambda e: e["tanggal"])
        harga = [e["harga"] for e in entri]
        pertama, terakhir = harga[0], harga[-1]
        selisih = terakhir - pertama
        persen = selisih / pertama * 100 if pertama else 0.0
        baris.append({
            "komoditas": nama,
            "jumlah": len(entri),
            "harga_pertama": pertama,
            "harga_terakhir": terakhir,
            "selisih": selisih,
            "persen": persen,
            "termurah": min(harga),
            "termahal": max(harga),
            "rata_rata": round(sum(harga) / len(harga)),
        })
    return baris, periode
