"""Modul metrik evaluasi kuantitatif Track M.

Mencakup:
- SAD dan MSE alpha matte pada wilayah unknown (trimap == 128)
- PSNR, SSIM, dan LPIPS citra komposit terhadap foto ground truth
- Statistik transisi batas (boundary gradient) untuk ablation feathering
"""

from typing import Dict, Optional
import cv2
import numpy as np
from skimage.metrics import peak_signal_noise_ratio, structural_similarity

_LPIPS_MODEL = None


def _get_lpips_model():
    global _LPIPS_MODEL
    if _LPIPS_MODEL is None:
        import lpips
        _LPIPS_MODEL = lpips.LPIPS(net="alex")
        _LPIPS_MODEL.eval()
    return _LPIPS_MODEL


def compute_alpha_metrics(
    pred_alpha: np.ndarray,
    gt_alpha: np.ndarray,
    trimap_u8: Optional[np.ndarray] = None,
) -> Dict[str, float]:
    """Menghitung SAD dan MSE alpha matte pada wilayah unknown (trimap == 128)."""
    pred = np.clip(pred_alpha.astype(np.float64), 0.0, 1.0)
    gt = np.clip(gt_alpha.astype(np.float64), 0.0, 1.0)

    if trimap_u8 is not None and np.any(trimap_u8 == 128):
        region = trimap_u8 == 128
    else:
        region = np.ones_like(pred, dtype=bool)

    diff = pred[region] - gt[region]
    sad = float(np.abs(diff).sum())
    mse = float(np.mean(diff ** 2))
    return {"sad": sad, "mse": mse, "unknown_pixels": int(region.sum())}


def compute_composite_metrics(
    comp_bgr: np.ndarray,
    gt_bgr: np.ndarray,
    use_lpips: bool = True,
) -> Dict[str, float]:
    """Menghitung PSNR, SSIM, dan LPIPS antara citra komposit dan ground truth."""
    if comp_bgr.shape != gt_bgr.shape:
        comp_bgr = cv2.resize(comp_bgr, (gt_bgr.shape[1], gt_bgr.shape[0]), interpolation=cv2.INTER_AREA)

    comp_rgb = cv2.cvtColor(comp_bgr, cv2.COLOR_BGR2RGB)
    gt_rgb = cv2.cvtColor(gt_bgr, cv2.COLOR_BGR2RGB)

    psnr = float(peak_signal_noise_ratio(gt_rgb, comp_rgb, data_range=255))
    ssim = float(structural_similarity(gt_rgb, comp_rgb, channel_axis=2, data_range=255))

    lpips_val = float("nan")
    if use_lpips:
        import torch

        model = _get_lpips_model()
        t1 = torch.from_numpy(comp_rgb).permute(2, 0, 1).unsqueeze(0).float() / 127.5 - 1.0
        t2 = torch.from_numpy(gt_rgb).permute(2, 0, 1).unsqueeze(0).float() / 127.5 - 1.0
        with torch.no_grad():
            lpips_val = float(model(t1, t2).item())

    return {"psnr": psnr, "ssim": ssim, "lpips": lpips_val}


def compute_boundary_gradient_energy(
    comp_bgr: np.ndarray,
    canvas_alpha: np.ndarray,
    band_px: int = 7,
) -> float:
    """Mengukur rata-rata magnitudo gradien di sekitar pita tepi objek (untuk ablation feathering)."""
    gray = cv2.cvtColor(comp_bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.sqrt(gx**2 + gy**2)

    mask = (canvas_alpha > 0.5).astype(np.uint8) * 255
    k = max(3, band_px | 1)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    band = cv2.dilate(mask, kernel) - cv2.erode(mask, kernel)
    valid = band > 0
    if not np.any(valid):
        return 0.0
    return float(mag[valid].mean())
