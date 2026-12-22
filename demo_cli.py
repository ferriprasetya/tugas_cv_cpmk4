"""CLI untuk Live Demo Unseen Input (Track M - NRP 5054241019).

Menerima path citra foreground, background, trimap (atau binary mask), serta
parameter yang dapat diubah langsung saat live demo di hadapan dosen.
"""

import argparse
import time
import cv2
import numpy as np

from src.io_utils import load_image_bgr, load_trimap, mask_to_trimap, save_image_bgr
from src.matting import run_matting
from src.blending import place_foreground_on_bg, alpha_blend_feather, poisson_blend_normal
from src.harmonization import harmonize_lab, lab_stats_difference
from src.visualize import save_comparison_grid


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Live Demo CLI: Closed-Form Matting, Alpha/Poisson Blending, & Lab Harmonization"
    )
    parser.add_argument("--fg", type=str, required=True, help="Path citra foreground (.HEIC/.jpg/.png)")
    parser.add_argument("--bg", type=str, required=True, help="Path citra background (.HEIC/.jpg/.png)")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--trimap", type=str, help="Path trimap (0=BG, 128=Unknown, 255=FG)")
    group.add_argument("--mask", type=str, help="Path binary mask (otomatis dikonversi ke trimap)")

    parser.add_argument("--unknown-width", type=int, default=15, help="Lebar pita unknown jika memakai --mask")
    parser.add_argument(
        "--method",
        type=str,
        choices=["alpha", "poisson", "both"],
        default="both",
        help="Metode blending: alpha (feathering), poisson (NORMAL_CLONE), atau both",
    )
    parser.add_argument("--feather-radius", type=int, default=1, help="Radius feathering Gaussian untuk alpha blending")
    parser.add_argument("--epsilon", type=float, default=1e-7, help="Parameter regularisasi closed-form matting")
    parser.add_argument("--harmonize", action="store_true", help="Aktifkan Lab color harmonization")
    parser.add_argument("--harmonize-strength", type=float, default=0.65, help="Kekuatan Lab harmonization (0.0-1.0)")
    parser.add_argument("--scale", type=float, default=0.38, help="Skala tinggi objek relatif terhadap tinggi BG")
    parser.add_argument("--cx", type=float, default=0.50, help="Posisi pusat X relatif (0.0-1.0)")
    parser.add_argument("--cy", type=float, default=0.70, help="Posisi pusat Y relatif (0.0-1.0)")
    parser.add_argument("--max-dim", type=int, default=1200, help="Resolusi sisi maksimum saat pemrosesan")
    parser.add_argument("--out", type=str, default="outputs/demo_result.png", help="Path file output")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    t0 = time.perf_counter()

    fg_bgr = load_image_bgr(args.fg, max_dim=args.max_dim)
    bg_bgr = load_image_bgr(args.bg, max_dim=args.max_dim)

    if args.trimap:
        trimap = load_trimap(args.trimap, target_hw=fg_bgr.shape[:2])
    else:
        raw_mask = cv2.imread(args.mask, cv2.IMREAD_GRAYSCALE)
        if raw_mask is None:
            raise FileNotFoundError(f"Mask tidak ditemukan: {args.mask}")
        if raw_mask.shape != fg_bgr.shape[:2]:
            raw_mask = cv2.resize(raw_mask, (fg_bgr.shape[1], fg_bgr.shape[0]), interpolation=cv2.INTER_NEAREST)
        trimap = mask_to_trimap(raw_mask, unknown_width=args.unknown_width)

    fg_clean, alpha = run_matting(fg_bgr, trimap, epsilon=args.epsilon, clean_fg=True)
    placed = place_foreground_on_bg(
        fg_clean,
        alpha,
        bg_bgr,
        cx_ratio=args.cx,
        cy_ratio=args.cy,
        scale=args.scale,
    )

    fg_res = placed["fg_resized"]
    alpha_res = placed["alpha_resized"]
    bbox = placed["bbox"]
    before = lab_stats_difference(fg_res, alpha_res, bg_bgr, bg_bbox=bbox)

    if args.harmonize:
        fg_used = harmonize_lab(fg_res, alpha_res, bg_bgr, strength=args.harmonize_strength, bg_bbox=bbox)
        after = lab_stats_difference(fg_used, alpha_res, bg_bgr, bg_bbox=bbox)
        x0, y0, tw, th = bbox
        canvas_fg = np.zeros_like(bg_bgr, dtype=np.uint8)
        canvas_fg[y0 : y0 + th, x0 : x0 + tw] = fg_used
    else:
        fg_used = fg_res
        after = before
        canvas_fg = placed["canvas_fg"]

    if args.method == "alpha":
        out_img = alpha_blend_feather(canvas_fg, placed["canvas_alpha"], bg_bgr, feather_radius=args.feather_radius)
        save_image_bgr(args.out, out_img)
    elif args.method == "poisson":
        out_img = poisson_blend_normal(fg_used, alpha_res, bg_bgr, placed["center"])
        save_image_bgr(args.out, out_img)
    else:
        comp_a = alpha_blend_feather(canvas_fg, placed["canvas_alpha"], bg_bgr, feather_radius=args.feather_radius)
        comp_p = poisson_blend_normal(fg_used, alpha_res, bg_bgr, placed["center"])
        alpha_vis = np.clip(np.round(alpha * 255.0), 0, 255).astype(np.uint8)
        save_comparison_grid(
            args.out,
            [
                ("Foreground", fg_bgr),
                ("Alpha Matte", alpha_vis),
                (f"Alpha (r={args.feather_radius})", comp_a),
                ("Poisson NORMAL_CLONE", comp_p),
            ],
            title=f"Live Demo | harmonize={args.harmonize} (lambda={args.harmonize_strength}) | eps={args.epsilon:.0e}",
        )

    dt = time.perf_counter() - t0
    print(f"Selesai dalam {dt:.2f}s -> {args.out}")
    print(f"Lab mean_l2: {before['mean_l2']:.2f} -> {after['mean_l2']:.2f} | std_l2: {before['std_l2']:.2f} -> {after['std_l2']:.2f}")


if __name__ == "__main__":
    main()
