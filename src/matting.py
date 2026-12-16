"""Modul Closed-Form Matting (Track M, D3 = 0) menggunakan PyMatting.

Mengestimasi alpha matte (Levin et al., 2008) berdasarkan asumsi color line lokal
dan mengekstraksi warna foreground bersih untuk mengurangi color spill pada tepi.
"""

from typing import Tuple
import cv2
import numpy as np
from pymatting import estimate_alpha_cf, estimate_foreground_ml


def estimate_closed_form_alpha(
    img_bgr: np.ndarray,
    trimap_u8: np.ndarray,
    epsilon: float = 1e-7,
) -> np.ndarray:
    """Menghitung alpha matte float32 [0, 1] dengan Closed-Form Matting."""
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB).astype(np.float64) / 255.0
    trimap_f = trimap_u8.astype(np.float64) / 255.0

    safe_eps = max(float(epsilon), 1e-7)
    alpha = estimate_alpha_cf(
        img_rgb,
        trimap_f,
        laplacian_kwargs={"epsilon": safe_eps},
    )
    return np.clip(alpha, 0.0, 1.0).astype(np.float32)


def extract_clean_foreground(img_bgr: np.ndarray, alpha: np.ndarray) -> np.ndarray:
    """Mengekstraksi warna foreground bersih (F) untuk mencegah color spill latar asal."""
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB).astype(np.float64) / 255.0
    alpha_f64 = np.clip(alpha.astype(np.float64), 0.0, 1.0)
    fg_rgb = estimate_foreground_ml(img_rgb, alpha_f64)
    fg_u8 = np.clip(np.round(fg_rgb * 255.0), 0, 255).astype(np.uint8)
    return cv2.cvtColor(fg_u8, cv2.COLOR_RGB2BGR)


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

