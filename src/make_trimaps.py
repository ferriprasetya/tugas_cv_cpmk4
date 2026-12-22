"""Skrip pembuat trimap buatan sendiri untuk 5 foto foreground.

Menghasilkan trimap grayscale 8-bit standar (0=BG, 128=Unknown, 255=FG)
di folder data/trimaps/ menggunakan kombinasi poligon manual dan GrabCut.
"""

import os
import cv2
import numpy as np
from src.io_utils import load_image_bgr, mask_to_trimap

MAX_DIM = 1200


def poly_mask(h: int, w: int, pts_norm: list[tuple[float, float]]) -> np.ndarray:
    pts = np.array([[int(round(x * w)), int(round(y * h))] for x, y in pts_norm], dtype=np.int32)
    mask = np.zeros((h, w), dtype=np.uint8)
    cv2.fillPoly(mask, [pts], 255)
    return mask


def mask_to_trimap_asym(binary_mask: np.ndarray, erode_px: int = 7, dilate_px: int = 11) -> np.ndarray:
    """Membuat trimap dengan erosi lebih konservatif agar detail tipis tidak terhapus."""
    mask_u8 = (binary_mask > 127).astype(np.uint8) * 255
    ke = max(3, int(erode_px) | 1)
    kd = max(3, int(dilate_px) | 1)
    fg_sure = cv2.erode(mask_u8, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (ke, ke)), iterations=1)
    bg_sure = cv2.dilate(mask_u8, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kd, kd)), iterations=1)

    trimap = np.full_like(mask_u8, 128, dtype=np.uint8)
    trimap[bg_sure == 0] = 0
    trimap[fg_sure == 255] = 255
    return trimap


def build_trimap_botol(img: np.ndarray) -> np.ndarray:
    h, w = img.shape[:2]
    # Kontur presisi mengikuti bentuk asli botol + tutup (tanpa tali samping kiri)
    pts = [
        (0.470, 0.252), (0.525, 0.246), (0.565, 0.250), (0.588, 0.264),
        (0.598, 0.278), (0.634, 0.278), (0.646, 0.292), (0.646, 0.340),
        (0.632, 0.354), (0.592, 0.358), (0.618, 0.370), (0.630, 0.388),
        (0.628, 0.440), (0.620, 0.520), (0.612, 0.620), (0.604, 0.708),
        (0.592, 0.735), (0.565, 0.758), (0.525, 0.770), (0.475, 0.774),
        (0.422, 0.768), (0.382, 0.752), (0.358, 0.730), (0.350, 0.704),
        (0.346, 0.620), (0.342, 0.520), (0.336, 0.435), (0.335, 0.388),
        (0.348, 0.368), (0.362, 0.356), (0.360, 0.316), (0.348, 0.310),
        (0.350, 0.298), (0.365, 0.292), (0.405, 0.274), (0.440, 0.262),
    ]
    mask = poly_mask(h, w, pts)
    return mask_to_trimap_asym(mask, erode_px=5, dilate_px=7)


def build_trimap_papan(img: np.ndarray) -> np.ndarray:
    h, w = img.shape[:2]
    pts = [
        (0.212, 0.525),
        (0.650, 0.517),
        (0.712, 0.708),
        (0.145, 0.728),
    ]
    mask = poly_mask(h, w, pts)
    return mask_to_trimap_asym(mask, erode_px=7, dilate_px=9)


def build_trimap_boneka(img: np.ndarray) -> np.ndarray:
    h, w = img.shape[:2]
    # Boneka lumba-lumba berbulu (GrabCut dengan seed FG & BG yang ketat)
    outer = poly_mask(
        h,
        w,
        [
            (0.13, 0.61), (0.28, 0.56), (0.41, 0.535), (0.51, 0.545),
            (0.56, 0.585), (0.71, 0.605), (0.84, 0.605), (0.95, 0.695),
            (0.92, 0.735), (0.73, 0.700), (0.49, 0.715), (0.47, 0.765),
            (0.34, 0.760), (0.25, 0.715), (0.13, 0.680),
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
    return mask_to_trimap_asym(fg_bin, erode_px=9, dilate_px=15)


def build_trimap_pouch(img: np.ndarray) -> np.ndarray:
    h, w = img.shape[:2]
    # Pouch kain jaring hitam + tali resleting di kiri
    outer = poly_mask(
        h,
        w,
        [
            (0.29, 0.510), (0.69, 0.513), (0.78, 0.595), (0.76, 0.645),
            (0.24, 0.640), (0.21, 0.710), (0.130, 0.710), (0.16, 0.610),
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
    return mask_to_trimap_asym(fg_bin, erode_px=7, dilate_px=13)


def build_trimap_kahf(img: np.ndarray) -> np.ndarray:
    h, w = img.shape[:2]
    # Tube Kahf berdiri tegak di atas meja (GrabCut ketat agar sisa meja tidak terbawa)
    outer = poly_mask(
        h,
        w,
        [
            (0.415, 0.502),
            (0.625, 0.500),
            (0.585, 0.648),
            (0.572, 0.680),
            (0.520, 0.688),
            (0.468, 0.680),
            (0.455, 0.648),
        ],
    )
    sure_fg = poly_mask(
        h,
        w,
        [
            (0.445, 0.525),
            (0.595, 0.522),
            (0.562, 0.642),
            (0.548, 0.668),
            (0.492, 0.668),
            (0.478, 0.642),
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
    return mask_to_trimap_asym(fg_bin, erode_px=7, dilate_px=9)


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
