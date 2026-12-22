"""Skrip pembuat acuan Ground Truth Alpha Matte pada crop 200x200 piksel (Track M).

Membuat crop 200x200 pada wilayah batas kritis (unknown) di resolusi pemrosesan
(max_dim=1200) beserta acuan alpha matte super-sampled dari citra resolusi penuh
(2268x4032) secara independen dari Closed-Form Matting, untuk evaluasi SAD & MSE.
"""

import os
import cv2
import numpy as np
from src.io_utils import load_image_bgr, load_trimap
from src.make_trimaps import poly_mask

MAX_DIM = 1200
CROP_SIZE = 200


def _guided_alpha_refine(rgb_f32: np.ndarray, alpha_init: np.ndarray, radius: int = 3, eps: float = 1e-3) -> np.ndarray:
    """Refinement alpha tepi berbasis Guided Filter sederhana (He et al., 2013) pada kanal gray."""
    guide = cv2.cvtColor(rgb_f32, cv2.COLOR_BGR2GRAY)
    k = 2 * radius + 1
    mean_I = cv2.boxFilter(guide, cv2.CV_32F, (k, k))
    mean_p = cv2.boxFilter(alpha_init, cv2.CV_32F, (k, k))
    mean_Ip = cv2.boxFilter(guide * alpha_init, cv2.CV_32F, (k, k))
    cov_Ip = mean_Ip - mean_I * mean_p

    mean_II = cv2.boxFilter(guide * guide, cv2.CV_32F, (k, k))
    var_I = mean_II - mean_I * mean_I

    a = cov_Ip / (var_I + eps)
    b = mean_p - a * mean_I

    mean_a = cv2.boxFilter(a, cv2.CV_32F, (k, k))
    mean_b = cv2.boxFilter(b, cv2.CV_32F, (k, k))
    q = mean_a * guide + mean_b
    return np.clip(q, 0.0, 1.0)


def _highres_grabcut_alpha(
    raw_path: str,
    outer_pts: list[tuple[float, float]],
    sure_fg_pts: list[tuple[float, float]],
    crop_xy: tuple[int, int],
    n_iter: int = 8,
) -> tuple[np.ndarray, np.ndarray]:
    """Menghitung alpha referensi resolusi penuh (2268x4032) lalu downsample AREA ke crop 200x200."""
    img_full = load_image_bgr(raw_path, max_dim=None)
    fh, fw = img_full.shape[:2]

    img_1200 = load_image_bgr(raw_path, max_dim=MAX_DIM)
    h12, w12 = img_1200.shape[:2]

    sx = fw / float(w12)
    sy = fh / float(h12)
    cx, cy = crop_xy

    # ROI resolusi penuh dengan margin agar GrabCut memiliki konteks lokal yang cukup
    pad_12 = 60
    rx1_12 = max(0, cx - pad_12)
    ry1_12 = max(0, cy - pad_12)
    rx2_12 = min(w12, cx + CROP_SIZE + pad_12)
    ry2_12 = min(h12, cy + CROP_SIZE + pad_12)

    rx1, ry1 = int(round(rx1_12 * sx)), int(round(ry1_12 * sy))
    rx2, ry2 = int(round(rx2_12 * sx)), int(round(ry2_12 * sy))

    outer_full = poly_mask(fh, fw, outer_pts)
    sure_full = poly_mask(fh, fw, sure_fg_pts)

    roi_img = img_full[ry1:ry2, rx1:rx2]
    roi_outer = outer_full[ry1:ry2, rx1:rx2]
    roi_sure = sure_full[ry1:ry2, rx1:rx2]

    gc_mask = np.full(roi_img.shape[:2], cv2.GC_BGD, dtype=np.uint8)
    gc_mask[roi_outer == 255] = cv2.GC_PR_FGD
    gc_mask[roi_sure == 255] = cv2.GC_FGD

    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)
    cv2.grabCut(roi_img, gc_mask, None, bgd_model, fgd_model, n_iter, cv2.GC_INIT_WITH_MASK)
    fg_bin = np.where((gc_mask == cv2.GC_FGD) | (gc_mask == cv2.GC_PR_FGD), 1.0, 0.0).astype(np.float32)

    # Guided filter lembut di resolusi penuh untuk menangkap tepi halus sub-piksel
    alpha_hr = _guided_alpha_refine(roi_img.astype(np.float32) / 255.0, fg_bin, radius=4, eps=1e-3)

    # Ambil tepat area crop 200x200 pada koordinat full-res lalu downsample dengan INTER_AREA
    cx1_hr = int(round((cx - rx1_12) * sx))
    cy1_hr = int(round((cy - ry1_12) * sy))
    cx2_hr = int(round((cx + CROP_SIZE - rx1_12) * sx))
    cy2_hr = int(round((cy + CROP_SIZE - ry1_12) * sy))

    alpha_crop = cv2.resize(
        alpha_hr[cy1_hr:cy2_hr, cx1_hr:cx2_hr],
        (CROP_SIZE, CROP_SIZE),
        interpolation=cv2.INTER_AREA,
    )
    rgb_crop = img_1200[cy : cy + CROP_SIZE, cx : cx + CROP_SIZE]
    return rgb_crop, np.clip(alpha_crop, 0.0, 1.0).astype(np.float32)


def _highres_poly_alpha(
    raw_path: str,
    pts: list[tuple[float, float]],
    crop_xy: tuple[int, int],
) -> tuple[np.ndarray, np.ndarray]:
    """Menghitung alpha referensi resolusi penuh dari kontur presisi + guided refinement."""
    img_full = load_image_bgr(raw_path, max_dim=None)
    fh, fw = img_full.shape[:2]

    img_1200 = load_image_bgr(raw_path, max_dim=MAX_DIM)
    h12, w12 = img_1200.shape[:2]

    sx = fw / float(w12)
    sy = fh / float(h12)
    cx, cy = crop_xy

    mask_hr = poly_mask(fh, fw, pts).astype(np.float32) / 255.0

    cx1_hr = int(round(cx * sx))
    cy1_hr = int(round(cy * sy))
    cx2_hr = int(round((cx + CROP_SIZE) * sx))
    cy2_hr = int(round((cy + CROP_SIZE) * sy))

    roi_hr = img_full[cy1_hr:cy2_hr, cx1_hr:cx2_hr].astype(np.float32) / 255.0
    alpha_hr = _guided_alpha_refine(roi_hr, mask_hr[cy1_hr:cy2_hr, cx1_hr:cx2_hr], radius=3, eps=1e-3)

    alpha_crop = cv2.resize(alpha_hr, (CROP_SIZE, CROP_SIZE), interpolation=cv2.INTER_AREA)
    rgb_crop = img_1200[cy : cy + CROP_SIZE, cx : cx + CROP_SIZE]
    return rgb_crop, np.clip(alpha_crop, 0.0, 1.0).astype(np.float32)


def main() -> None:
    os.makedirs("data/gt_alpha", exist_ok=True)

    # 1. Crop 200x200 pada fg_03_boneka_bulu (area kepala + sirip atas berbulu)
    crop_boneka = (160, 620)
    rgb_b, gt_b = _highres_grabcut_alpha(
        "data/raw/fg_03_boneka_bulu.HEIC",
        outer_pts=[
            (0.13, 0.61), (0.28, 0.56), (0.41, 0.535), (0.51, 0.545),
            (0.56, 0.585), (0.71, 0.605), (0.84, 0.605), (0.95, 0.695),
            (0.92, 0.735), (0.73, 0.700), (0.49, 0.715), (0.47, 0.765),
            (0.34, 0.760), (0.25, 0.715), (0.13, 0.680),
        ],
        sure_fg_pts=[
            (0.22, 0.64), (0.44, 0.61), (0.65, 0.65), (0.82, 0.665),
            (0.60, 0.675), (0.38, 0.69), (0.24, 0.665),
        ],
        crop_xy=crop_boneka,
    )
    cv2.imwrite("data/gt_alpha/crop_fg_03_boneka_bulu_200x200.png", rgb_b)
    cv2.imwrite("data/gt_alpha/gt_alpha_fg_03_boneka_bulu_200x200.png", np.clip(np.round(gt_b * 255), 0, 255).astype(np.uint8))

    # 2. Crop 200x200 pada fg_04_pouch_kain (area tepi kain + tali resleting kiri)
    crop_pouch = (85, 650)
    rgb_p, gt_p = _highres_grabcut_alpha(
        "data/raw/fg_04_pouch_kain.HEIC",
        outer_pts=[
            (0.29, 0.510), (0.69, 0.513), (0.78, 0.595), (0.76, 0.645),
            (0.24, 0.640), (0.21, 0.710), (0.130, 0.710), (0.16, 0.610),
        ],
        sure_fg_pts=[
            (0.34, 0.545), (0.64, 0.545), (0.69, 0.610), (0.27, 0.610),
        ],
        crop_xy=crop_pouch,
    )
    cv2.imwrite("data/gt_alpha/crop_fg_04_pouch_kain_200x200.png", rgb_p)
    cv2.imwrite("data/gt_alpha/gt_alpha_fg_04_pouch_kain_200x200.png", np.clip(np.round(gt_p * 255), 0, 255).astype(np.uint8))

    # 3. Crop 200x200 pada fg_01_botol_air (area tutup putih + bahu botol)
    crop_botol = (260, 270)
    rgb_bo, gt_bo = _highres_poly_alpha(
        "data/raw/fg_01_botol_air.HEIC",
        pts=[
            (0.470, 0.252), (0.525, 0.246), (0.565, 0.250), (0.588, 0.264),
            (0.598, 0.278), (0.634, 0.278), (0.646, 0.292), (0.646, 0.340),
            (0.632, 0.354), (0.592, 0.358), (0.618, 0.370), (0.630, 0.388),
            (0.628, 0.440), (0.620, 0.520), (0.612, 0.620), (0.604, 0.708),
            (0.592, 0.735), (0.565, 0.758), (0.525, 0.770), (0.475, 0.774),
            (0.422, 0.768), (0.382, 0.752), (0.358, 0.730), (0.350, 0.704),
            (0.346, 0.620), (0.342, 0.520), (0.336, 0.435), (0.335, 0.388),
            (0.348, 0.368), (0.362, 0.356), (0.360, 0.316), (0.348, 0.310),
            (0.350, 0.298), (0.365, 0.292), (0.405, 0.274), (0.440, 0.262),
        ],
        crop_xy=crop_botol,
    )
    cv2.imwrite("data/gt_alpha/crop_fg_01_botol_air_200x200.png", rgb_bo)
    cv2.imwrite("data/gt_alpha/gt_alpha_fg_01_botol_air_200x200.png", np.clip(np.round(gt_bo * 255), 0, 255).astype(np.uint8))

    # Verifikasi jumlah piksel unknown pada masing-masing crop
    for name, tr_path, (cx, cy) in [
        ("fg_03_boneka_bulu", "data/trimaps/trimap_fg_03_boneka_bulu.png", crop_boneka),
        ("fg_04_pouch_kain", "data/trimaps/trimap_fg_04_pouch_kain.png", crop_pouch),
        ("fg_01_botol_air", "data/trimaps/trimap_fg_01_botol_air.png", crop_botol),
    ]:
        tr = load_trimap(tr_path)
        tr_c = tr[cy : cy + CROP_SIZE, cx : cx + CROP_SIZE]
        unk = int((tr_c == 128).sum())
        print(f"Saved 200x200 GT alpha for {name} @ ({cx},{cy}) | unknown_pixels={unk}")


if __name__ == "__main__":
    main()

