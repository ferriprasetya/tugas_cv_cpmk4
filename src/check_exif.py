"""Verifikasi keutuhan metadata EXIF untuk seluruh foto di data/raw/."""

import glob
import os
import sys
from PIL import Image
import pillow_heif

pillow_heif.register_heif_opener()

SUPPORTED_EXTS = ("*.HEIC", "*.heic", "*.jpg", "*.JPG", "*.jpeg", "*.JPEG", "*.png", "*.PNG")


def check_exif_dir(raw_dir: str = "data/raw") -> bool:
    files = []
    for ext in SUPPORTED_EXTS:
        files.extend(glob.glob(os.path.join(raw_dir, ext)))
    files = sorted(files)

    if not files:
        print(f"[WARN] Tidak ditemukan file gambar di {raw_dir}")
        return False

    all_ok = True
    print(f"Memeriksa EXIF pada {len(files)} file di {raw_dir}:")
    print("-" * 88)
    print(f"{'Nama File':32s} | {'Resolusi':11s} | {'Tags':4s} | {'Kamera':16s} | {'Tanggal Asli'}")
    print("-" * 88)

    for path in files:
        name = os.path.basename(path)
        with Image.open(path) as img:
            exif = img.getexif()
            exif_ifd = exif.get_ifd(0x8769) if exif else {}
            make = str(exif.get(271, "-")).strip()
            model = str(exif.get(272, "-")).strip()
            dt_orig = str(exif_ifd.get(36867, exif.get(306, "-"))).strip()
            camera = f"{make} {model}".strip()
            n_tags = len(exif)
            status_ok = n_tags > 0 and dt_orig != "-"
            if not status_ok:
                all_ok = False
            print(f"{name:32s} | {img.size[0]:4d}x{img.size[1]:<6d} | {n_tags:4d} | {camera:16s} | {dt_orig}")

    print("-" * 88)
    print("Status EXIF:", "OK (semua file memiliki EXIF utuh)" if all_ok else "PERINGATAN (ada file tanpa EXIF)")
    return all_ok


if __name__ == "__main__":
    target_dir = sys.argv[1] if len(sys.argv) > 1 else "data/raw"
    ok = check_exif_dir(target_dir)
    sys.exit(0 if ok else 1)
