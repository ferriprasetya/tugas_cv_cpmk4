"""Skrip pembuat trimap buatan sendiri untuk 4 foto foreground awal.

Menghasilkan trimap grayscale 8-bit standar (0=BG, 128=Unknown, 255=FG)
di folder data/trimaps/ menggunakan kombinasi poligon manual dan GrabCut.
"""

import os
import cv2
import numpy as np
from src.io_utils import load_image_bgr, mask_to_trimap

MAX_DIM = 800


def poly_mask(h: int, w: int, pts_norm: list[tuple[float, float]]) -> np.ndarray:
    pts = np.array([[int(round(x * w)), int(round(y * h))] for x, y in pts_norm], dtype=np.int32)
    mask = np.zeros((h, w), dtype=np.uint8)
    cv2.fillPoly(mask, [pts], 255)
    return mask


def build_trimap_botol(img: np.ndarray) -> np.ndarray:
    h, w = img.shape[:2]
    # Siluet botol minum (tutup putih + badan transparan)
    pts = [
        (0.47, 0.245), (0.56, 0.245), (0.61, 0.275), (0.65, 0.285),
        (0.65, 0.345), (0.61, 0.355), (0.63, 0.380), (0.625, 0.50),
        (0.61, 0.725), (0.57, 0.765), (0.48, 0.775), (0.40, 0.765),
        (0.36, 0.725), (0.345, 0.50), (0.335, 0.380), (0.365, 0.355),
        (0.36, 0.295), (0.40, 0.265),
    ]
    mask = poly_mask(h, w, pts)
    return mask_to_trimap(mask, unknown_width=19)


def build_trimap_papan(img: np.ndarray) -> np.ndarray:
    h, w = img.shape[:2]
    # 4 sudut papan 1st WINNER
    pts = [
        (0.212, 0.525),
        (0.650, 0.517),
        (0.712, 0.708),
        (0.145, 0.728),
    ]
    mask = poly_mask(h, w, pts)
    return mask_to_trimap(mask, unknown_width=15)


def build_trimap_printer3d(img: np.ndarray) -> np.ndarray:
    h, w = img.shape[:2]
    # Poligon luar 3D printer + GrabCut untuk memisahkan latar dalam rangka
    outer = poly_mask(
        h,
        w,
        [
            (0.27, 0.40), (0.49, 0.395), (0.53, 0.415), (0.805, 0.42),
            (0.77, 0.665), (0.505, 0.75), (0.29, 0.64),
        ],
    )
    gc_mask = np.full((h, w), cv2.GC_BGD, dtype=np.uint8)
    gc_mask[outer == 255] = cv2.GC_PR_FGD
    # Seed sure-FG pada layar & rangka hitam tebal
    sure_fg = poly_mask(h, w, [(0.36, 0.405), (0.49, 0.405), (0.48, 0.455), (0.35, 0.455)])
    gc_mask[sure_fg == 255] = cv2.GC_FGD

    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)
    cv2.grabCut(img, gc_mask, None, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_MASK)
    fg_bin = np.where((gc_mask == cv2.GC_FGD) | (gc_mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    # Tutup lubang kecil agar siluet utama tetap utuh
    fg_bin = cv2.morphologyEx(fg_bin, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    return mask_to_trimap(fg_bin, unknown_width=15)


def build_trimap_filamen(img: np.ndarray) -> np.ndarray:
    h, w = img.shape[:2]
    # Tumpukan 3 spool filamen (tanpa mouse hitam di kanan bawah)
    pts = [
        (0.34, 0.405), (0.48, 0.392), (0.64, 0.395), (0.76, 0.412),
        (0.75, 0.430), (0.68, 0.440), (0.74, 0.480), (0.71, 0.515),
        (0.71, 0.560), (0.69, 0.630), (0.64, 0.680), (0.58, 0.715),
        (0.46, 0.720), (0.38, 0.690), (0.35, 0.625), (0.36, 0.555),
        (0.34, 0.485), (0.41, 0.445), (0.34, 0.425),
    ]
    mask = poly_mask(h, w, pts)
    return mask_to_trimap(mask, unknown_width=17)


BUILDERS = {
    "fg_01_botol_air": ("data/raw/fg_01_botol_air.HEIC", build_trimap_botol),
    "fg_02_papan_winner": ("data/raw/fg_02_papan_winner.HEIC", build_trimap_papan),
    "fg_03_printer3d": ("data/raw/fg_03_printer3d.HEIC", build_trimap_printer3d),
    "fg_04_filamen3d": ("data/raw/fg_04_filamen3d.HEIC", build_trimap_filamen),
}


def main() -> None:
    os.makedirs("data/trimaps", exist_ok=True)
    for stem, (raw_path, builder) in BUILDERS.items():
        img = load_image_bgr(raw_path, max_dim=MAX_DIM)
        trimap = builder(img)
        out_path = f"data/trimaps/trimap_{stem}.png"
        cv2.imwrite(out_path, trimap)
        fg_pct = (trimap == 255).mean() * 100
        unk_pct = (trimap == 128).mean() * 100
        print(f"Saved {out_path} ({trimap.shape[1]}x{trimap.shape[0]}) | FG={fg_pct:.1f}% Unknown={unk_pct:.1f}%")


if __name__ == "__main__":
    main()
