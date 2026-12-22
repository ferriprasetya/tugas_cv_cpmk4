"""Skrip pembuat trimap buatan sendiri untuk 5 foto foreground.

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
    pts = [
        (0.212, 0.525),
        (0.650, 0.517),
        (0.712, 0.708),
        (0.145, 0.728),
    ]
    mask = poly_mask(h, w, pts)
    return mask_to_trimap(mask, unknown_width=15)


def build_trimap_boneka(img: np.ndarray) -> np.ndarray:
    h, w = img.shape[:2]
    # Boneka lumba-lumba berbulu (GrabCut dengan seed FG & BG yang ketat)
    outer = poly_mask(
        h,
        w,
        [
            (0.14, 0.62), (0.28, 0.57), (0.41, 0.545), (0.50, 0.555),
            (0.55, 0.595), (0.71, 0.615), (0.83, 0.615), (0.94, 0.695),
            (0.91, 0.725), (0.73, 0.690), (0.48, 0.705), (0.46, 0.755),
            (0.35, 0.750), (0.26, 0.705), (0.14, 0.675),
        ],
    )
    sure_fg = poly_mask(
        h,
        w,
        [
            (0.22, 0.64), (0.44, 0.61), (0.65, 0.65), (0.82, 0.665),
            (0.60, 0.675), (0.38, 0.69), (0.24, 0.665),
        ],
    )
    gc_mask = np.full((h, w), cv2.GC_BGD, dtype=np.uint8)
    gc_mask[outer == 255] = cv2.GC_PR_FGD
    gc_mask[sure_fg == 255] = cv2.GC_FGD

    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)
    cv2.grabCut(img, gc_mask, None, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_MASK)
    fg_bin = np.where((gc_mask == cv2.GC_FGD) | (gc_mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    fg_bin = cv2.morphologyEx(fg_bin, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    return mask_to_trimap(fg_bin, unknown_width=19)


def build_trimap_pouch(img: np.ndarray) -> np.ndarray:
    h, w = img.shape[:2]
    # Pouch kain jaring hitam + tali resleting di kiri
    outer = poly_mask(
        h,
        w,
        [
            (0.30, 0.515), (0.68, 0.518), (0.77, 0.595), (0.75, 0.640),
            (0.24, 0.635), (0.21, 0.700), (0.135, 0.700), (0.17, 0.615),
        ],
    )
    sure_fg = poly_mask(
        h,
        w,
        [
            (0.34, 0.545), (0.64, 0.545), (0.69, 0.610), (0.27, 0.610),
        ],
    )
    gc_mask = np.full((h, w), cv2.GC_BGD, dtype=np.uint8)
    gc_mask[outer == 255] = cv2.GC_PR_FGD
    gc_mask[sure_fg == 255] = cv2.GC_FGD

    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)
    cv2.grabCut(img, gc_mask, None, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_MASK)
    fg_bin = np.where((gc_mask == cv2.GC_FGD) | (gc_mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    fg_bin = cv2.morphologyEx(fg_bin, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    return mask_to_trimap(fg_bin, unknown_width=17)


def build_trimap_kahf(img: np.ndarray) -> np.ndarray:
    h, w = img.shape[:2]
    # Tube Kahf berdiri tegak di atas meja
    pts = [
        (0.425, 0.512),
        (0.616, 0.509),
        (0.580, 0.642),
        (0.566, 0.674),
        (0.520, 0.681),
        (0.476, 0.674),
        (0.462, 0.642),
    ]
    mask = poly_mask(h, w, pts)
    return mask_to_trimap(mask, unknown_width=13)


BUILDERS = {
    "fg_01_botol_air": ("data/raw/fg_01_botol_air.HEIC", build_trimap_botol),
    "fg_02_papan_winner": ("data/raw/fg_02_papan_winner.HEIC", build_trimap_papan),
    "fg_03_boneka_bulu": ("data/raw/fg_03_boneka_bulu.HEIC", build_trimap_boneka),
    "fg_04_pouch_kain": ("data/raw/fg_04_pouch_kain.HEIC", build_trimap_pouch),
    "fg_05_kahf": ("data/raw/fg_05_kahf.HEIC", build_trimap_kahf),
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
