"""Modul visualisasi kualitatif (grid side-by-side, potongan zoom, dan grafik ablation)."""

import os
from typing import Dict, List, Sequence, Tuple
import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def _to_rgb(img: np.ndarray) -> np.ndarray:
    if img.ndim == 2:
        return cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def save_comparison_grid(
    out_path: str,
    panels: List[Tuple[str, np.ndarray]],
    title: str,
) -> None:
    """Menyimpan grid perbandingan berdampingan (side-by-side)."""
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    n = len(panels)
    fig, axes = plt.subplots(1, n, figsize=(3.2 * n, 5.2), dpi=150)
    if n == 1:
        axes = [axes]

    for ax, (label, img) in zip(axes, panels):
        ax.imshow(_to_rgb(img))
        ax.set_title(label, fontsize=9, fontweight="bold")
        ax.axis("off")

    fig.suptitle(title, fontsize=11, fontweight="bold", y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    plt.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def save_zoom_grid(
    out_path: str,
    panels: List[Tuple[str, np.ndarray]],
    bbox: Tuple[int, int, int, int],
    title: str,
    pad: int = 16,
) -> None:
    """Menyimpan potongan zoom pada area tepi objek (bagian atas-kanan & tengah-tepi)."""
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    x0, y0, w, h = bbox
    h_img, w_img = panels[0][1].shape[:2]

    # Zoom pada 45% area atas objek agar detail tepi atas & samping terlihat jelas
    zx1 = max(0, x0 - pad)
    zy1 = max(0, y0 - pad)
    zx2 = min(w_img, x0 + w + pad)
    zy2 = min(h_img, y0 + max(int(h * 0.65), 80) + pad)

    n = len(panels)
    fig, axes = plt.subplots(1, n, figsize=(3.2 * n, 3.6), dpi=150)
    if n == 1:
        axes = [axes]

    for ax, (label, img) in zip(axes, panels):
        crop = img[zy1:zy2, zx1:zx2]
        ax.imshow(_to_rgb(crop))
        ax.set_title(label, fontsize=9, fontweight="bold")
        ax.axis("off")

    fig.suptitle(title, fontsize=11, fontweight="bold", y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.92])
    plt.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def save_ablation_plot(
    out_path: str,
    x_vals: Sequence[float],
    series: Dict[str, Sequence[float]],
    xlabel: str,
    ylabel: str,
    title: str,
    x_log: bool = False,
) -> None:
    """Menyimpan grafik garis hasil ablation study."""
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=150)
    for name, y_vals in series.items():
        ax.plot(x_vals, y_vals, marker="o", linewidth=2.0, label=name)
    if x_log:
        ax.set_xscale("log")
    ax.set_xlabel(xlabel, fontsize=10)
    ax.set_ylabel(ylabel, fontsize=10)
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.grid(True, linestyle="--", alpha=0.45)
    ax.legend(frameon=True)
    plt.tight_layout()
    plt.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
