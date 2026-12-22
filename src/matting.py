"""Modul Closed-Form Matting (Track M, D3 = 0) menggunakan PyMatting.

Mengestimasi alpha matte (Levin et al., 2008) berdasarkan asumsi color line lokal
dan mengekstraksi warna foreground bersih untuk mengurangi color spill pada tepi.
"""

from typing import Tuple
import cv2
import numpy as np
from pymatting import estimate_alpha_cf, estimate_foreground_ml


def _compute_trimap_roi(trimap_u8: np.ndarray, pad: int = 32) -> Tuple[int, int, int, int]:
    """Menghitung bounding box ROI di sekitar area non-BG trimap agar matting lebih cepat."""
    ys, xs = np.where(trimap_u8 > 0)
    h, w = trimap_u8.shape[:2]
    if len(xs) == 0 or len(ys) == 0:
        return 0, 0, w, h
    x1 = max(0, int(xs.min()) - pad)
    y1 = max(0, int(ys.min()) - pad)
    x2 = min(w, int(xs.max()) + pad + 1)
    y2 = min(h, int(ys.max()) + pad + 1)
    return x1, y1, x2, y2


def estimate_closed_form_alpha(
    img_bgr: np.ndarray,
    trimap_u8: np.ndarray,
    epsilon: float = 1e-7,
    roi_pad: int = 32,
) -> np.ndarray:
    """Menghitung alpha matte float32 [0, 1] dengan Closed-Form Matting (ROI-accelerated)."""
    x1, y1, x2, y2 = _compute_trimap_roi(trimap_u8, pad=roi_pad)
    img_roi = img_bgr[y1:y2, x1:x2]
    trimap_roi = trimap_u8[y1:y2, x1:x2]

    img_rgb = cv2.cvtColor(img_roi, cv2.COLOR_BGR2RGB).astype(np.float64) / 255.0
    trimap_f = trimap_roi.astype(np.float64) / 255.0

    safe_eps = max(float(epsilon), 1e-7)
    alpha_roi = estimate_alpha_cf(
        img_rgb,
        trimap_f,
        laplacian_kwargs={"epsilon": safe_eps},
    )
    alpha_full = np.zeros(trimap_u8.shape[:2], dtype=np.float32)
    alpha_full[y1:y2, x1:x2] = np.clip(alpha_roi, 0.0, 1.0).astype(np.float32)
    return alpha_full


def extract_clean_foreground(
    img_bgr: np.ndarray,
    alpha: np.ndarray,
    roi_pad: int = 32,
) -> np.ndarray:
    """Mengekstraksi warna foreground bersih (F) untuk mencegah color spill latar asal."""
    ys, xs = np.where(alpha > 0.005)
    if len(xs) == 0 or len(ys) == 0:
        return img_bgr.copy()

    h, w = alpha.shape[:2]
    x1 = max(0, int(xs.min()) - roi_pad)
    y1 = max(0, int(ys.min()) - roi_pad)
    x2 = min(w, int(xs.max()) + roi_pad + 1)
    y2 = min(h, int(ys.max()) + roi_pad + 1)

    img_rgb = cv2.cvtColor(img_bgr[y1:y2, x1:x2], cv2.COLOR_BGR2RGB).astype(np.float64) / 255.0
    alpha_f64 = np.clip(alpha[y1:y2, x1:x2].astype(np.float64), 0.0, 1.0)
    fg_rgb = estimate_foreground_ml(img_rgb, alpha_f64)
    fg_u8 = np.clip(np.round(fg_rgb * 255.0), 0, 255).astype(np.uint8)

    fg_full = img_bgr.copy()
    fg_full[y1:y2, x1:x2] = cv2.cvtColor(fg_u8, cv2.COLOR_RGB2BGR)
    return fg_full


def run_matting(
    img_bgr: np.ndarray,
    trimap_u8: np.ndarray,
    epsilon: float = 1e-7,
    clean_fg: bool = True,
) -> Tuple[np.ndarray, np.ndarray]:
    """Menjalankan closed-form matting dan mengembalikan (fg_bgr_clean, alpha_f32)."""
    alpha = estimate_closed_form_alpha(img_bgr, trimap_u8, epsilon=epsilon)
    fg_out = extract_clean_foreground(img_bgr, alpha) if clean_fg else img_bgr.copy()
    return fg_out, alpha

