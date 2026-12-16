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


def harmonize_lab(
    fg_bgr: np.ndarray,
    fg_alpha: np.ndarray,
    bg_bgr: np.ndarray,
    strength: float = 1.0,
    eps: float = 1e-6,
) -> np.ndarray:
    """Menyelaraskan warna foreground terhadap background pada ruang warna CIE Lab.

    Rumus per kanal C in {L, a, b}:
        C'_fg = ((C_fg - mu_fg) / (sigma_fg + eps)) * sigma_bg + mu_bg
        C_out = (1 - strength) * C_fg + strength * C'_fg
    """
    lam = float(np.clip(strength, 0.0, 1.0))
    if lam == 0.0:
        return fg_bgr.copy()

    fg_lab = cv2.cvtColor(fg_bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    bg_lab = cv2.cvtColor(bg_bgr, cv2.COLOR_BGR2LAB).astype(np.float32)

    valid = fg_alpha > 0.5
    if not np.any(valid):
        return fg_bgr.copy()

    out_lab = fg_lab.copy()
    for ch in range(3):
        fg_vals = fg_lab[:, :, ch][valid]
        bg_vals = bg_lab[:, :, ch]

        mu_fg = float(fg_vals.mean())
        std_fg = float(fg_vals.std())
        mu_bg = float(bg_vals.mean())
        std_bg = float(bg_vals.std())

        transferred = ((fg_lab[:, :, ch] - mu_fg) / (std_fg + eps)) * std_bg + mu_bg
        blended = (1.0 - lam) * fg_lab[:, :, ch] + lam * transferred
        out_lab[:, :, ch] = np.clip(blended, 0.0, 255.0)

    return cv2.cvtColor(out_lab.astype(np.uint8), cv2.COLOR_LAB2BGR)


def lab_stats_difference(
    fg_bgr: np.ndarray,
    fg_alpha: np.ndarray,
    bg_bgr: np.ndarray,
) -> Dict[str, float]:
    """Menghitung selisih absolut mean & std kanal Lab antara FG dan BG."""
    s_fg = compute_lab_stats(fg_bgr, fg_alpha)
    s_bg = compute_lab_stats(bg_bgr, None)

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

