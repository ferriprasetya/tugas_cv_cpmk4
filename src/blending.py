"""Modul Blending (Track M, D2 = 1): Alpha Blending (Feathering) & Poisson NORMAL_CLONE."""

from typing import Dict, List, Optional, Tuple
import cv2
import numpy as np


def rectify_perspective(
    fg_bgr: np.ndarray,
    alpha: np.ndarray,
    src_quad_norm: List[List[float]],
    aspect_ratio: Optional[float] = None,
    pad: int = 16,
) -> Tuple[np.ndarray, np.ndarray]:
    """Meluruskan perspektif objek planar (trapesium -> persegi panjang) via homography."""
    h, w = fg_bgr.shape[:2]
    src_pts = np.array([[x * w, y * h] for x, y in src_quad_norm], dtype=np.float32)

    top_w = float(np.linalg.norm(src_pts[1] - src_pts[0]))
    bot_w = float(np.linalg.norm(src_pts[2] - src_pts[3]))
    left_h = float(np.linalg.norm(src_pts[3] - src_pts[0]))
    right_h = float(np.linalg.norm(src_pts[2] - src_pts[1]))

    dst_w = max(32, int(round(max(top_w, bot_w))))
    if aspect_ratio is not None and aspect_ratio > 0:
        dst_h = max(32, int(round(dst_w / float(aspect_ratio))))
    else:
        dst_h = max(32, int(round(max(left_h, right_h))))

    dst_pts = np.array(
        [
            [pad, pad],
            [pad + dst_w - 1, pad],
            [pad + dst_w - 1, pad + dst_h - 1],
            [pad, pad + dst_h - 1],
        ],
        dtype=np.float32,
    )
    H = cv2.getPerspectiveTransform(src_pts, dst_pts)
    out_size = (dst_w + 2 * pad, dst_h + 2 * pad)

    fg_warped = cv2.warpPerspective(
        fg_bgr, H, out_size, flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE
    )
    alpha_warped = cv2.warpPerspective(
        alpha.astype(np.float32), H, out_size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0.0
    )
    return fg_warped, np.clip(alpha_warped, 0.0, 1.0).astype(np.float32)


def crop_to_alpha_bbox(
    fg_bgr: np.ndarray,
    alpha: np.ndarray,
    threshold: float = 0.02,
    pad: int = 16,
) -> Tuple[np.ndarray, np.ndarray]:
    """Memotong citra foreground dan alpha matte di sekitar objek dengan margin aman."""
    ys, xs = np.where(alpha > threshold)
    if len(xs) == 0 or len(ys) == 0:
        return fg_bgr.copy(), alpha.copy()

    h, w = alpha.shape[:2]
    x1 = max(0, int(xs.min()) - pad)
    y1 = max(0, int(ys.min()) - pad)
    x2 = min(w, int(xs.max()) + pad + 1)
    y2 = min(h, int(ys.max()) + pad + 1)
    return fg_bgr[y1:y2, x1:x2].copy(), alpha[y1:y2, x1:x2].copy()


def place_foreground_on_bg(
    fg_bgr: np.ndarray,
    alpha: np.ndarray,
    bg_bgr: np.ndarray,
    cx_ratio: float = 0.5,
    cy_ratio: float = 0.65,
    scale: float = 0.45,
) -> Dict[str, object]:
    """Menempatkan objek FG (beserta alpha) ke kanvas seukuran BG secara aman."""
    fg_crop, alpha_crop = crop_to_alpha_bbox(fg_bgr, alpha)
    bg_h, bg_w = bg_bgr.shape[:2]
    oh, ow = fg_crop.shape[:2]

    # Skala berdasarkan tinggi BG, sambil memastikan muat di dalam BG (margin >= 2 px)
    target_h = max(16, int(round(bg_h * float(scale))))
    ratio = target_h / float(oh)
    target_w = max(16, int(round(ow * ratio)))

    max_w = max(16, bg_w - 6)
    max_h = max(16, bg_h - 6)
    if target_w > max_w or target_h > max_h:
        shrink = min(max_w / float(target_w), max_h / float(target_h))
        target_w = max(16, int(round(target_w * shrink)))
        target_h = max(16, int(round(target_h * shrink)))

    fg_res = cv2.resize(fg_crop, (target_w, target_h), interpolation=cv2.INTER_AREA)
    alpha_res = cv2.resize(alpha_crop, (target_w, target_h), interpolation=cv2.INTER_LINEAR)
    alpha_res = np.clip(alpha_res, 0.0, 1.0).astype(np.float32)

    cx = int(round(cx_ratio * bg_w))
    cy = int(round(cy_ratio * bg_h))
    x0 = int(np.clip(cx - target_w // 2, 3, bg_w - target_w - 3))
    y0 = int(np.clip(cy - target_h // 2, 3, bg_h - target_h - 3))

    canvas_fg = np.zeros_like(bg_bgr, dtype=np.uint8)
    canvas_alpha = np.zeros((bg_h, bg_w), dtype=np.float32)
    canvas_fg[y0 : y0 + target_h, x0 : x0 + target_w] = fg_res
    canvas_alpha[y0 : y0 + target_h, x0 : x0 + target_w] = alpha_res

    center = (x0 + target_w // 2, y0 + target_h // 2)
    return {
        "canvas_fg": canvas_fg,
        "canvas_alpha": canvas_alpha,
        "fg_resized": fg_res,
        "alpha_resized": alpha_res,
        "bbox": (x0, y0, target_w, target_h),
        "center": center,
    }


def alpha_blend_feather(
    canvas_fg: np.ndarray,
    canvas_alpha: np.ndarray,
    bg_bgr: np.ndarray,
    feather_radius: int = 1,
) -> np.ndarray:
    """Baseline Alpha Blending dengan feathering Gaussian bebas black-halo: I = alpha * F + (1 - alpha) * B."""
    alpha_raw = np.clip(canvas_alpha.astype(np.float32), 0.0, 1.0)
    fg_f = canvas_fg.astype(np.float32)
    bg_f = bg_bgr.astype(np.float32)

    radius = max(0, int(feather_radius))
    if radius > 0:
        ksize = 2 * radius + 1
        alpha = cv2.GaussianBlur(alpha_raw, (ksize, ksize), sigmaX=0)
        alpha = np.clip(alpha, 0.0, 1.0)

        # Ekstrapolasi warna FG keluar batas mask agar feathering tidak mencampur piksel hitam (0,0,0)
        valid = (alpha_raw > 0.05).astype(np.float32)
        ek = max(ksize, 5)
        w_blur = cv2.GaussianBlur(valid, (ek, ek), sigmaX=0)
        fg_extrap = np.empty_like(fg_f)
        for ch in range(3):
            num = cv2.GaussianBlur(fg_f[:, :, ch] * valid, (ek, ek), sigmaX=0)
            fg_extrap[:, :, ch] = np.where(w_blur > 1e-4, num / np.maximum(w_blur, 1e-4), bg_f[:, :, ch])
        fg_safe = np.where(valid[:, :, None] > 0.5, fg_f, fg_extrap)
    else:
        alpha = alpha_raw
        fg_safe = fg_f

    alpha_3c = alpha[:, :, None]
    comp = alpha_3c * fg_safe + (1.0 - alpha_3c) * bg_f
    return np.clip(np.round(comp), 0, 255).astype(np.uint8)


def poisson_blend_normal(
    fg_resized: np.ndarray,
    alpha_resized: np.ndarray,
    bg_bgr: np.ndarray,
    center: Tuple[int, int],
    mask_threshold: float = 0.45,
) -> np.ndarray:
    """Metode pembanding wajib (D2 = 1): Poisson Blending menggunakan cv2.NORMAL_CLONE."""
    pad = 12
    fg_pad = cv2.copyMakeBorder(fg_resized, pad, pad, pad, pad, cv2.BORDER_REPLICATE)
    alpha_pad = cv2.copyMakeBorder(alpha_resized, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0.0)

    mask = (alpha_pad >= float(mask_threshold)).astype(np.uint8) * 255
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))

    # Pastikan batas tepi 1 piksel pada mask bernilai 0 agar seamlessClone stabil
    mask[0, :] = 0
    mask[-1, :] = 0
    mask[:, 0] = 0
    mask[:, -1] = 0

    ys, xs = np.where(mask > 0)
    if len(xs) == 0 or len(ys) == 0:
        return bg_bgr.copy()

    # Clamp center berdasarkan bounding box aktif mask agar ROI tidak keluar dari BG
    bg_h, bg_w = bg_bgr.shape[:2]
    bw = int(xs.max() - xs.min() + 1)
    bh = int(ys.max() - ys.min() + 1)
    cx = int(np.clip(center[0], bw // 2 + 2, bg_w - bw // 2 - 2))
    cy = int(np.clip(center[1], bh // 2 + 2, bg_h - bh // 2 - 2))

    return cv2.seamlessClone(fg_pad, bg_bgr, mask, (cx, cy), cv2.NORMAL_CLONE)

