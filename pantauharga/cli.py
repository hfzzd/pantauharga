"""Antarmuka baris perintah PantauHarga."""

import argparse
import sys

from . import __version__
from .harga import (
    banding_harga,
    daftar_harga,
    format_rupiah,
    muat_harga,
    simpan_harga,
    tambah_harga,
    tren_harga,
)


def _parser():
    parser = argparse.ArgumentParser(
        prog="pantauharga",
        description="Pencatat dan pemantau harga sembako Indonesia.",
    )
    parser.add_argument("--version", action="version",
                        version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="perintah")

    catat = sub.add_parser("catat", help="Catat satu harga")
    catat.add_argument("komoditas", help="Nama komoditas, contoh: beras")
    catat.add_argument("pasar", help="Nama pasar, contoh: Pasar Minggu")
    catat.add_argument("harga", type=int, help="Harga dalam rupiah, contoh: 12500")
    catat.add_argument("--satuan", default="kg",
                       help="Satuan harga, bawaan: kg")
    catat.add_argument("--tanggal", default=None,
                       help="Tanggal YYYY-MM-DD, bawaan: hari ini")

    daftar = sub.add_parser("daftar", help="Lihat harga yang tercatat")
    daftar.add_argument("--komoditas", default=None,
                        help="Tampilkan hanya komoditas ini")
    daftar.add_argument("--pasar", default=None,
                        help="Tampilkan hanya pasar ini")

    tren = sub.add_parser("tren", help="Lihat tren harga satu komoditas")
    tren.add_argument("komoditas", help="Nama komoditas, contoh: beras")

    banding = sub.add_parser("banding",
                             help="Bandingkan harga antar pasar")
    banding.add_argument("komoditas", help="Nama komoditas, contoh: beras")
    return parser


def _format_persen(persen):
    """4.0 -> '+4,0%'; -2.5 -> '-2,5%' (koma desimal Indonesia)."""
    return f"{persen:+.1f}%".replace(".", ",")


def _format_perubahan(selisih, persen):
    """'naik Rp500 (+4,0%)' / 'turun Rp300 (-2,3%)' / 'tetap'."""
    if selisih is None:
        return "-"
    if selisih == 0:
        return "tetap"
    arah = "naik" if selisih > 0 else "turun"
    return (f"{arah} {format_rupiah(abs(selisih))} "
            f"({_format_persen(persen)})")


def _tren(args):
    baris, ringkasan = tren_harga(muat_harga(), args.komoditas)
    nama = args.komoditas.strip().lower()
    if not baris:
        print(f"Belum ada harga tercatat untuk '{nama}'. Catat dulu, contoh:")
        print(f"  python3 -m pantauharga catat {nama} \"Pasar Minggu\" 12500")
        return 0
    print(f"Tren harga {nama}:")
    lebar_pasar = max(len(b["pasar"]) for b in baris)
    for b in baris:
        print(f"{b['tanggal']} | {b['pasar']:<{lebar_pasar}} | "
              f"{format_rupiah(b['harga'])}/{b['satuan']} | "
              f"{_format_perubahan(b['selisih'], b['persen'])}")
    print(f"Harga pertama {format_rupiah(ringkasan['harga_pertama'])} "
          f"({ringkasan['tanggal_pertama']}), harga terakhir "
          f"{format_rupiah(ringkasan['harga_terakhir'])} "
          f"({ringkasan['tanggal_terakhir']}): "
          f"{_format_perubahan(ringkasan['selisih'], ringkasan['persen'])}.")
    return 0


def _banding(args):
    baris, ringkasan = banding_harga(muat_harga(), args.komoditas)
    nama = args.komoditas.strip().lower()
    if not baris:
        print(f"Belum ada harga tercatat untuk '{nama}'. Catat dulu, contoh:")
        print(f"  python3 -m pantauharga catat {nama} \"Pasar Minggu\" 12500")
        return 0
    print(f"Banding harga {nama} (harga terakhir tiap pasar):")
    lebar_pasar = max(len(b["pasar"]) for b in baris)
    for b in baris:
        tanda = []
        if b is ringkasan["termurah"]:
            tanda.append("termurah")
        if b is ringkasan["termahal"]:
            tanda.append("termahal")
        label = f" — {' & '.join(tanda)}" if tanda else ""
        print(f"{b['pasar']:<{lebar_pasar}} | "
              f"{format_rupiah(b['harga'])}/{b['satuan']} "
              f"({b['tanggal']}){label}")
    if len(baris) > 1:
        print(f"Selisih termurah vs termahal: "
              f"{format_rupiah(ringkasan['selisih'])} "
              f"({_format_persen(ringkasan['persen'])}).")
    else:
        print("Hanya tercatat di satu pasar.")
    return 0


def _catat(args):
    daftar = muat_harga()
    entri = tambah_harga(daftar, args.komoditas, args.pasar, args.harga,
                         satuan=args.satuan, tanggal=args.tanggal)
    simpan_harga(daftar)
    print(f"Tercatat: {entri['komoditas']} di {entri['pasar']} — "
          f"{format_rupiah(entri['harga'])}/{entri['satuan']} "
          f"({entri['tanggal']})")
    return 0


def _daftar(args):
    entri = daftar_harga(muat_harga(), komoditas=args.komoditas,
                         pasar=args.pasar)
    if not entri:
        print("Belum ada harga tercatat. Catat dulu, contoh:")
        print("  python3 -m pantauharga catat beras \"Pasar Minggu\" 12500")
        return 0
    lebar_komoditas = max(len(e["komoditas"]) for e in entri)
    lebar_pasar = max(len(e["pasar"]) for e in entri)
    for e in entri:
        print(f"{e['tanggal']} | {e['komoditas']:<{lebar_komoditas}} | "
              f"{e['pasar']:<{lebar_pasar}} | "
              f"{format_rupiah(e['harga'])}/{e['satuan']}")
    return 0


def _ringkasan():
    daftar = muat_harga()
    if not daftar:
        print("PantauHarga — pencatat harga sembako Indonesia.")
        print("Belum ada harga tercatat. Mulai dengan:")
        print("  python3 -m pantauharga catat beras \"Pasar Minggu\" 12500")
        return 0
    komoditas = {e["komoditas"] for e in daftar}
    pasar = {e["pasar"] for e in daftar}
    print(f"Tercatat {len(daftar)} harga: {len(komoditas)} komoditas "
          f"di {len(pasar)} pasar.")
    print("Gunakan 'pantauharga daftar' untuk melihat semuanya, atau")
    print("'pantauharga daftar --komoditas beras' untuk satu komoditas.")
    return 0


def main(argv=None):
    args = _parser().parse_args(argv)
    try:
        if args.perintah == "catat":
            return _catat(args)
        if args.perintah == "daftar":
            return _daftar(args)
        if args.perintah == "tren":
            return _tren(args)
        if args.perintah == "banding":
            return _banding(args)
        return _ringkasan()
    except ValueError as exc:
        print(f"Maaf: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
