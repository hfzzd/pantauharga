"""Antarmuka baris perintah PantauHarga."""

import argparse
import sys

from . import __version__
from .harga import (
    daftar_harga,
    format_rupiah,
    muat_harga,
    simpan_harga,
    tambah_harga,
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
    return parser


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
        return _ringkasan()
    except ValueError as exc:
        print(f"Maaf: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
