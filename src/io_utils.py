"""Utilitas I/O citra (mendukung HEIC, JPG, PNG dengan auto-orientasi EXIF)."""

import os
from typing import Optional, Tuple
import cv2
import numpy as np
from PIL import Image, ImageOps
import pillow_heif

pillow_heif.register_heif_opener()


def load_image_bgr(path: str, max_dim: Optional[int] = None) -> np.ndarray:
    """Memuat citra (termasuk .HEIC) sebagai array uint8 BGR dengan orientasi EXIF benar."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Citra tidak ditemukan: {path}")

    with Image.open(path) as img:
        img = ImageOps.exif_transpose(img).convert("RGB")
        if max_dim is not None and max(img.size) > max_dim:
            scale = max_dim / float(max(img.size))
            new_size = (max(1, int(round(img.size[0] * scale))), max(1, int(round(img.size[1] * scale))))
            img = img.resize(new_size, Image.Resampling.LANCZOS)
        rgb = np.asarray(img, dtype=np.uint8)
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)


def load_trimap(path: str, target_hw: Optional[Tuple[int, int]] = None) -> np.ndarray:
    """Memuat trimap grayscale dan mengkuantisasi ke nilai standar {0, 128, 255}."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Trimap tidak ditemukan: {path}")

    trimap = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if trimap is None:
        raise ValueError(f"Gagal membaca trimap: {path}")

    if target_hw is not None and (trimap.shape[0], trimap.shape[1]) != target_hw:
        h, w = target_hw
        trimap = cv2.resize(trimap, (w, h), interpolation=cv2.INTER_NEAREST)

    out = np.full_like(trimap, 128, dtype=np.uint8)
    out[trimap < 64] = 0
    out[trimap > 192] = 255
    return out


def mask_to_trimap(binary_mask: np.ndarray, unknown_width: int = 15) -> np.ndarray:
    """Mengonversi binary mask (0/255) menjadi trimap (0=BG, 128=Unknown, 255=FG)."""
    mask_u8 = (binary_mask > 127).astype(np.uint8) * 255
    ksize = max(3, int(unknown_width))
    if ksize % 2 == 0:
        ksize += 1
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (ksize, ksize))
    fg_sure = cv2.erode(mask_u8, kernel, iterations=1)
    bg_sure = cv2.dilate(mask_u8, kernel, iterations=1)

    trimap = np.full_like(mask_u8, 128, dtype=np.uint8)
    trimap[bg_sure == 0] = 0
    trimap[fg_sure == 255] = 255
    return trimap


def save_image_bgr(path: str, img_bgr: np.ndarray) -> None:
    """Menyimpan citra BGR ke disk (membuat folder induk otomatis)."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    cv2.imwrite(path, img_bgr)
