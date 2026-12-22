"""Modul Lab Color Harmonization (Track M).

Mencocokkan mean dan deviasi standar per kanal ruang warna CIE Lab (L, a, b)
antara wilayah foreground dan background (Reinhard color transfer).
"""

from typing import Dict, Optional, Tuple
import cv2
import numpy as np


def compute_lab_stats(
    img_bgr: np.ndarray,
    mask: Optional[np.ndarray] = None,
) -> Dict[str, float]:
    """Menghitung mean dan std per kanal (L, a, b) pada citra BGR."""
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    if mask is not None:
        valid = mask > 0.5
        if np.any(valid):
            pixels = lab[valid]
        else:
            pixels = lab.reshape(-1, 3)
    else:
        pixels = lab.reshape(-1, 3)

    means = pixels.mean(axis=0)
    stds = pixels.std(axis=0)
    return {
        "mean_L": float(means[0]),
        "mean_a": float(means[1]),
        "mean_b": float(means[2]),
        "std_L": float(stds[0]),
        "std_a": float(stds[1]),
        "std_b": float(stds[2]),
    }


def _extract_bg_region(
    bg_bgr: np.ndarray,
    bg_bbox: Optional[Tuple[int, int, int, int]] = None,
    local_expand: float = 1.8,
) -> np.ndarray:
    """Mengambil wilayah lokal BG di sekitar bbox objek (locality property)."""
    if bg_bbox is None:
        return bg_bgr
    x0, y0, w, h = bg_bbox
    bg_h, bg_w = bg_bgr.shape[:2]
    pad_x = int(round(w * (local_expand - 1.0) * 0.5))
    pad_y = int(round(h * (local_expand - 1.0) * 0.5))
    rx1 = max(0, x0 - pad_x)
    ry1 = max(0, y0 - pad_y)
    rx2 = min(bg_w, x0 + w + pad_x)
    ry2 = min(bg_h, y0 + h + pad_y)
    if rx2 <= rx1 or ry2 <= ry1:
        return bg_bgr
    return bg_bgr[ry1:ry2, rx1:rx2]


def harmonize_lab(
    fg_bgr: np.ndarray,
    fg_alpha: np.ndarray,
    bg_bgr: np.ndarray,
    strength: float = 0.65,
    bg_bbox: Optional[Tuple[int, int, int, int]] = None,
    chroma_weight: float = 0.45,
    std_ratio_clip: Tuple[float, float] = (0.65, 1.45),
    eps: float = 1e-6,
) -> np.ndarray:
    """Menyelaraskan warna foreground terhadap wilayah lokal background pada ruang warna CIE Lab.

    Rumus per kanal C in {L, a, b}:
        scale = clip(sigma_bg / (sigma_fg + eps), std_ratio_clip)
        C'_fg = (C_fg - mu_fg) * scale + mu_bg
        C_out = (1 - w_c) * C_fg + w_c * C'_fg
    dengan w_L = strength dan w_a = w_b = strength * chroma_weight agar pencahayaan
    selaras tanpa merusak warna intrinsik (albedo) objek.
    """
    lam = float(np.clip(strength, 0.0, 1.0))
    if lam == 0.0:
        return fg_bgr.copy()

    bg_ref = _extract_bg_region(bg_bgr, bg_bbox=bg_bbox)
    fg_lab = cv2.cvtColor(fg_bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    bg_lab = cv2.cvtColor(bg_ref, cv2.COLOR_BGR2LAB).astype(np.float32)

    valid = fg_alpha > 0.5
    if not np.any(valid):
        return fg_bgr.copy()

    out_lab = fg_lab.copy()
    ch_weights = (lam, lam * float(chroma_weight), lam * float(chroma_weight))
    lo_r, hi_r = std_ratio_clip

    for ch in range(3):
        fg_vals = fg_lab[:, :, ch][valid]
        bg_vals = bg_lab[:, :, ch]

        mu_fg = float(fg_vals.mean())
        std_fg = float(fg_vals.std())
        mu_bg = float(bg_vals.mean())
        std_bg = float(bg_vals.std())

        ratio = float(np.clip(std_bg / (std_fg + eps), lo_r, hi_r))
        transferred = (fg_lab[:, :, ch] - mu_fg) * ratio + mu_bg
        w_c = ch_weights[ch]
        blended = (1.0 - w_c) * fg_lab[:, :, ch] + w_c * transferred
        out_lab[:, :, ch] = np.clip(blended, 0.0, 255.0)

    return cv2.cvtColor(out_lab.astype(np.uint8), cv2.COLOR_LAB2BGR)


def lab_stats_difference(
    fg_bgr: np.ndarray,
    fg_alpha: np.ndarray,
    bg_bgr: np.ndarray,
    bg_bbox: Optional[Tuple[int, int, int, int]] = None,
) -> Dict[str, float]:
    """Menghitung selisih absolut mean & std kanal Lab antara FG dan wilayah lokal BG."""
    bg_ref = _extract_bg_region(bg_bgr, bg_bbox=bg_bbox)
    s_fg = compute_lab_stats(fg_bgr, fg_alpha)
    s_bg = compute_lab_stats(bg_ref, None)

    d_mu_L = abs(s_fg["mean_L"] - s_bg["mean_L"])
    d_mu_a = abs(s_fg["mean_a"] - s_bg["mean_a"])
    d_mu_b = abs(s_fg["mean_b"] - s_bg["mean_b"])
    d_std_L = abs(s_fg["std_L"] - s_bg["std_L"])
    d_std_a = abs(s_fg["std_a"] - s_bg["std_a"])
    d_std_b = abs(s_fg["std_b"] - s_bg["std_b"])

    return {
        "d_mean_L": d_mu_L,
        "d_mean_a": d_mu_a,
        "d_mean_b": d_mu_b,
        "d_std_L": d_std_L,
        "d_std_a": d_std_a,
        "d_std_b": d_std_b,
        "mean_l2": float(np.sqrt(d_mu_L**2 + d_mu_a**2 + d_mu_b**2)),
        "std_l2": float(np.sqrt(d_std_L**2 + d_std_a**2 + d_std_b**2)),
    }

