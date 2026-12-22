"""Entry point reproducibility untuk Tugas CPMK 4 (Track M - NRP 5054241019).

Menjalankan seluruh pipeline eksperimen dari data/raw/ + data/trimaps/
berdasarkan configs/experiments.json, lalu menyimpan semua tabel di outputs/tables/
dan visualisasi (grid side-by-side, zoom, grafik ablation) di outputs/figures/.
"""

import json
import os
import random
import time
import cv2
import numpy as np
import pandas as pd

from src.check_exif import check_exif_dir
from src.io_utils import load_image_bgr, load_trimap, save_image_bgr
from src.matting import run_matting
from src.blending import (
    rectify_perspective,
    place_foreground_on_bg,
    alpha_blend_feather,
    poisson_blend_normal,
)
from src.harmonization import harmonize_lab, lab_stats_difference
from src.metrics import (
    compute_alpha_metrics,
    compute_composite_metrics,
    compute_boundary_gradient_energy,
)
from src.visualize import save_comparison_grid, save_zoom_grid, save_ablation_plot


def set_seed(seed: int = 42) -> None:
    random.seed(seed)
    np.random.seed(seed)


def run_experiments(config_path: str = "configs/experiments.json") -> None:
    with open(config_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    set_seed(int(cfg.get("seed", 42)))
    max_dim = int(cfg.get("max_dim", 800))
    eps = float(cfg.get("default_epsilon", 1e-7))
    feather_r = int(cfg.get("default_feather_radius", 5))
    harm_strength = float(cfg.get("default_harmonize_strength", 1.0))

    os.makedirs("outputs/figures", exist_ok=True)
    os.makedirs("outputs/tables", exist_ok=True)

    print("=== 1. Verifikasi Metadata EXIF ===")
    check_exif_dir("data/raw")

    print("\n=== 2. Eksperimen Utama (Closed-Form Matting + Blending + Lab Harmonization) ===")
    lab_rows = []
    gt_comp_rows = []
    gt_alpha_rows = []
    matting_cache = {}
    pair_cache = {}

    for pair in cfg["pairs"]:
        pid = pair["id"]
        t0 = time.perf_counter()

        fg_bgr = load_image_bgr(pair["fg"], max_dim=max_dim)
        trimap = load_trimap(pair["trimap"], target_hw=fg_bgr.shape[:2])
        bg_bgr = load_image_bgr(pair["bg"], max_dim=max_dim)

        cache_key = (pair["fg"], pair["trimap"], eps)
        if cache_key not in matting_cache:
            matting_cache[cache_key] = run_matting(fg_bgr, trimap, epsilon=eps, clean_fg=True)
        fg_clean, alpha = matting_cache[cache_key]

        # Evaluasi GT alpha matte (mendukung crop 200x200 maupun full-image)
        if pair.get("gt_alpha") and os.path.exists(pair["gt_alpha"]):
            gt_a = cv2.imread(pair["gt_alpha"], cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255.0
            if pair.get("gt_alpha_crop"):
                cx_g, cy_g, cw_g, ch_g = [int(v) for v in pair["gt_alpha_crop"]]
                alpha_eval = alpha[cy_g : cy_g + ch_g, cx_g : cx_g + cw_g]
                trimap_eval = trimap[cy_g : cy_g + ch_g, cx_g : cx_g + cw_g]
                fg_eval = fg_bgr[cy_g : cy_g + ch_g, cx_g : cx_g + cw_g]
            else:
                alpha_eval = alpha
                trimap_eval = trimap
                fg_eval = fg_bgr

            if gt_a.shape != alpha_eval.shape:
                gt_a = cv2.resize(gt_a, (alpha_eval.shape[1], alpha_eval.shape[0]), interpolation=cv2.INTER_LINEAR)

            am = compute_alpha_metrics(alpha_eval, gt_a, trimap_eval)
            gt_alpha_rows.append(
                {
                    "pair_id": pid,
                    "crop_size": f"{alpha_eval.shape[1]}x{alpha_eval.shape[0]}",
                    "sad": round(am["sad"], 3),
                    "mse": round(am["mse"], 6),
                    "unknown_pixels": am["unknown_pixels"],
                }
            )
            err_vis = np.clip(np.round(np.abs(alpha_eval - gt_a) * 255.0), 0, 255).astype(np.uint8)
            err_vis[trimap_eval != 128] = 0
            save_comparison_grid(
                f"outputs/figures/{pid}_alpha_gt_200x200.png",
                [
                    ("Crop 200x200", fg_eval),
                    ("Trimap (Unknown=128)", trimap_eval),
                    ("Closed-Form Alpha", np.clip(np.round(alpha_eval * 255.0), 0, 255).astype(np.uint8)),
                    ("GT Alpha", np.clip(np.round(gt_a * 255.0), 0, 255).astype(np.uint8)),
                    (f"|Error| Unknown (SAD={am['sad']:.1f})", err_vis),
                ],
                title=f"{pid} — Evaluasi Alpha Matte 200x200 (SAD={am['sad']:.2f}, MSE={am['mse']:.5f})",
            )

        fg_for_place, alpha_for_place = fg_clean, alpha
        if pair.get("perspective_quad"):
            fg_for_place, alpha_for_place = rectify_perspective(
                fg_clean,
                alpha,
                pair["perspective_quad"],
                aspect_ratio=pair.get("perspective_aspect"),
            )

        placed = place_foreground_on_bg(
            fg_for_place,
            alpha_for_place,
            bg_bgr,
            cx_ratio=pair["cx_ratio"],
            cy_ratio=pair["cy_ratio"],
            scale=pair["scale"],
        )

        # Harmonisasi Lab lokal (berdasarkan ROI BG di sekitar penempatan objek)
        fg_res = placed["fg_resized"]
        alpha_res = placed["alpha_resized"]
        bbox = placed["bbox"]
        fg_harm_res = harmonize_lab(fg_res, alpha_res, bg_bgr, strength=harm_strength, bg_bbox=bbox)

        x0, y0, tw, th = bbox
        canvas_fg_harm = np.zeros_like(bg_bgr, dtype=np.uint8)
        canvas_fg_harm[y0 : y0 + th, x0 : x0 + tw] = fg_harm_res

        # 4 Varian Komposit
        comp_alpha = alpha_blend_feather(placed["canvas_fg"], placed["canvas_alpha"], bg_bgr, feather_radius=feather_r)
        comp_alpha_lab = alpha_blend_feather(canvas_fg_harm, placed["canvas_alpha"], bg_bgr, feather_radius=feather_r)
        comp_poisson = poisson_blend_normal(fg_res, alpha_res, bg_bgr, placed["center"])
        comp_poisson_lab = poisson_blend_normal(fg_harm_res, alpha_res, bg_bgr, placed["center"])

        # Statistik Lab FG vs BG lokal sebelum & sesudah harmonization
        diff_before = lab_stats_difference(fg_res, alpha_res, bg_bgr, bg_bbox=bbox)
        diff_after = lab_stats_difference(fg_harm_res, alpha_res, bg_bgr, bg_bbox=bbox)
        elapsed = time.perf_counter() - t0

        lab_rows.append(
            {
                "pair_id": pid,
                "d_mean_L_before": round(diff_before["d_mean_L"], 3),
                "d_mean_a_before": round(diff_before["d_mean_a"], 3),
                "d_mean_b_before": round(diff_before["d_mean_b"], 3),
                "mean_l2_before": round(diff_before["mean_l2"], 3),
                "std_l2_before": round(diff_before["std_l2"], 3),
                "d_mean_L_after": round(diff_after["d_mean_L"], 3),
                "d_mean_a_after": round(diff_after["d_mean_a"], 3),
                "d_mean_b_after": round(diff_after["d_mean_b"], 3),
                "mean_l2_after": round(diff_after["mean_l2"], 3),
                "std_l2_after": round(diff_after["std_l2"], 3),
                "time_sec": round(elapsed, 2),
            }
        )

        # Evaluasi GT komposit (PSNR, SSIM, LPIPS) jika tersedia
        gt_comp_img = None
        if pair.get("gt_composite") and os.path.exists(pair["gt_composite"]):
            gt_comp_img = load_image_bgr(pair["gt_composite"], max_dim=max_dim)
            for mname, cimg in [
                ("alpha_feather", comp_alpha),
                ("alpha_feather_lab", comp_alpha_lab),
                ("poisson_normal", comp_poisson),
                ("poisson_normal_lab", comp_poisson_lab),
            ]:
                cm = compute_composite_metrics(cimg, gt_comp_img, use_lpips=True)
                gt_comp_rows.append({"pair_id": pid, "method": mname, **{k: round(v, 4) for k, v in cm.items()}})

        # Simpan visualisasi side-by-side & zoom
        alpha_vis = np.clip(np.round(alpha * 255.0), 0, 255).astype(np.uint8)
        panels = [
            ("Foreground", fg_bgr),
            ("Trimap", trimap),
            ("Alpha Matte", alpha_vis),
            (f"Alpha (r={feather_r})", comp_alpha),
            ("Alpha + Lab", comp_alpha_lab),
            ("Poisson NORMAL", comp_poisson),
            ("Poisson + Lab", comp_poisson_lab),
        ]
        if gt_comp_img is not None:
            panels.append(("Ground Truth", gt_comp_img))

        save_comparison_grid(
            f"outputs/figures/{pid}_grid.png",
            panels,
            title=f"{pid} — Closed-Form Matting, Blending & Lab Harmonization",
        )
        save_zoom_grid(
            f"outputs/figures/{pid}_zoom.png",
            [
                ("Background", bg_bgr),
                (f"Alpha (r={feather_r})", comp_alpha),
                ("Alpha + Lab", comp_alpha_lab),
                ("Poisson NORMAL", comp_poisson),
                ("Poisson + Lab", comp_poisson_lab),
            ],
            bbox=placed["bbox"],
            title=f"{pid} — Zoom Wilayah Batas Kritis",
        )

        # Simpan hasil individual untuk bahan survei responden
        save_image_bgr(f"outputs/figures/{pid}_alpha.png", comp_alpha)
        save_image_bgr(f"outputs/figures/{pid}_alpha_lab.png", comp_alpha_lab)
        save_image_bgr(f"outputs/figures/{pid}_poisson.png", comp_poisson)
        save_image_bgr(f"outputs/figures/{pid}_poisson_lab.png", comp_poisson_lab)

        pair_cache[pid] = {
            "pair": pair,
            "fg_bgr": fg_bgr,
            "trimap": trimap,
            "bg_bgr": bg_bgr,
            "fg_clean": fg_clean,
            "alpha": alpha,
            "placed": placed,
        }
        print(
            f"  [{pid}] Lab mean_l2: {diff_before['mean_l2']:.2f} -> {diff_after['mean_l2']:.2f} "
            f"| std_l2: {diff_before['std_l2']:.2f} -> {diff_after['std_l2']:.2f} ({elapsed:.2f}s)"
        )

    pd.DataFrame(lab_rows).to_csv("outputs/tables/lab_harmonization_metrics.csv", index=False)
    if gt_alpha_rows:
        pd.DataFrame(gt_alpha_rows).to_csv("outputs/tables/alpha_gt_metrics.csv", index=False)
    if gt_comp_rows:
        pd.DataFrame(gt_comp_rows).to_csv("outputs/tables/composite_gt_metrics.csv", index=False)

    # === 3. Ablation Study (>= 4 nilai per parameter) ===
    print("\n=== 3. Ablation Study ===")
    ab_cfg = cfg["ablation"]
    target = pair_cache[ab_cfg["target_pair_id"]]
    placed = target["placed"]
    bg_bgr = target["bg_bgr"]

    # 3a. Ablation Lab Harmonization Strength
    harm_rows = []
    harm_panels = []
    for lam in ab_cfg["harmonize_strengths"]:
        fg_h = harmonize_lab(placed["fg_resized"], placed["alpha_resized"], bg_bgr, strength=lam, bg_bbox=placed["bbox"])
        d = lab_stats_difference(fg_h, placed["alpha_resized"], bg_bgr, bg_bbox=placed["bbox"])
        x0, y0, tw, th = placed["bbox"]
        c_fg = np.zeros_like(bg_bgr, dtype=np.uint8)
        c_fg[y0 : y0 + th, x0 : x0 + tw] = fg_h
        comp = alpha_blend_feather(c_fg, placed["canvas_alpha"], bg_bgr, feather_radius=feather_r)
        harm_rows.append({"strength": lam, "mean_l2": round(d["mean_l2"], 3), "std_l2": round(d["std_l2"], 3)})
        harm_panels.append((f"lambda={lam}", comp))
    df_harm = pd.DataFrame(harm_rows)
    df_harm.to_csv("outputs/tables/ablation_harmonization.csv", index=False)
    save_ablation_plot(
        "outputs/figures/ablation_harmonization_plot.png",
        df_harm["strength"].tolist(),
        {"Lab Mean L2 (FG vs BG)": df_harm["mean_l2"].tolist(), "Lab Std L2 (FG vs BG)": df_harm["std_l2"].tolist()},
        xlabel="Harmonization Strength (lambda)",
        ylabel="Jarak Statistik Warna CIE Lab (L2)",
        title=f"Ablation Lab Harmonization ({ab_cfg['target_pair_id']})",
    )
    save_zoom_grid(
        "outputs/figures/ablation_harmonization_visual.png",
        harm_panels,
        bbox=placed["bbox"],
        title=f"Ablation Visual: Lab Harmonization Strength ({ab_cfg['target_pair_id']})",
    )
    print("  [Ablation 1] Lab Harmonization Strength selesai.")

    # 3b. Ablation Alpha Feathering Radius
    feat_rows = []
    feat_panels = []
    for rad in ab_cfg["feather_radii"]:
        comp = alpha_blend_feather(placed["canvas_fg"], placed["canvas_alpha"], bg_bgr, feather_radius=rad)
        grad_e = compute_boundary_gradient_energy(comp, placed["canvas_alpha"])
        feat_rows.append({"feather_radius": rad, "boundary_grad_mean": round(grad_e, 3)})
        feat_panels.append((f"radius={rad}", comp))
    df_feat = pd.DataFrame(feat_rows)
    df_feat.to_csv("outputs/tables/ablation_feathering.csv", index=False)
    save_ablation_plot(
        "outputs/figures/ablation_feathering_plot.png",
        df_feat["feather_radius"].tolist(),
        {"Mean Boundary Gradient": df_feat["boundary_grad_mean"].tolist()},
        xlabel="Feathering Radius (piksel)",
        ylabel="Rata-rata Magnitudo Gradien Tepi",
        title=f"Ablation Alpha Feathering Radius ({ab_cfg['target_pair_id']})",
    )
    save_zoom_grid(
        "outputs/figures/ablation_feathering_visual.png",
        feat_panels,
        bbox=placed["bbox"],
        title=f"Ablation Visual: Alpha Feathering Radius ({ab_cfg['target_pair_id']})",
    )
    print("  [Ablation 2] Alpha Feathering Radius selesai.")

    # 3c. Ablation Closed-Form Matting Epsilon
    eps_rows = []
    eps_panels = []
    base_alpha = target["alpha"]
    target_pair = target["pair"]
    gt_a_ab = None
    gt_crop_ab = target_pair.get("gt_alpha_crop")
    if target_pair.get("gt_alpha") and os.path.exists(target_pair["gt_alpha"]):
        gt_a_ab = cv2.imread(target_pair["gt_alpha"], cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255.0

    for ep in ab_cfg["matting_epsilons"]:
        t_ep = time.perf_counter()
        _, a_ep = run_matting(target["fg_bgr"], target["trimap"], epsilon=ep, clean_fg=False)
        dt_ep = time.perf_counter() - t_ep
        unk = target["trimap"] == 128
        mad_vs_base = float(np.abs(a_ep[unk] - base_alpha[unk]).mean())
        soft_ratio = float(((a_ep[unk] > 0.05) & (a_ep[unk] < 0.95)).mean())
        row = {
            "epsilon": ep,
            "mad_vs_1e-7": round(mad_vs_base, 5),
            "soft_alpha_ratio": round(soft_ratio, 4),
            "time_sec": round(dt_ep, 2),
        }
        if gt_a_ab is not None and gt_crop_ab is not None:
            cx_g, cy_g, cw_g, ch_g = [int(v) for v in gt_crop_ab]
            am_ep = compute_alpha_metrics(
                a_ep[cy_g : cy_g + ch_g, cx_g : cx_g + cw_g],
                gt_a_ab,
                target["trimap"][cy_g : cy_g + ch_g, cx_g : cx_g + cw_g],
            )
            row["sad_gt_200x200"] = round(am_ep["sad"], 3)
            row["mse_gt_200x200"] = round(am_ep["mse"], 6)
        eps_rows.append(row)
        eps_panels.append((f"eps={ep:.0e}", np.clip(np.round(a_ep * 255), 0, 255).astype(np.uint8)))
    df_eps = pd.DataFrame(eps_rows)
    df_eps.to_csv("outputs/tables/ablation_epsilon.csv", index=False)
    plot_series = {"Proporsi Piksel Semi-Transparan (Unknown)": df_eps["soft_alpha_ratio"].tolist()}
    ylabel_eps = "Proporsi Piksel Alpha (0.05 < alpha < 0.95)"
    if "mse_gt_200x200" in df_eps.columns:
        plot_series = {"MSE Alpha Matte (Unknown 200x200)": df_eps["mse_gt_200x200"].tolist()}
        ylabel_eps = "MSE Alpha Matte pada Wilayah Unknown (200x200)"
    save_ablation_plot(
        "outputs/figures/ablation_epsilon_plot.png",
        df_eps["epsilon"].tolist(),
        plot_series,
        xlabel="Regularisasi Closed-Form Matting (epsilon, skala log)",
        ylabel=ylabel_eps,
        title=f"Ablation Closed-Form Matting Epsilon ({ab_cfg['target_pair_id']})",
        x_log=True,
    )
    save_comparison_grid(
        "outputs/figures/ablation_epsilon_visual.png",
        eps_panels,
        title=f"Ablation Visual: Closed-Form Matting Epsilon ({ab_cfg['target_pair_id']})",
    )
    print("  [Ablation 3] Closed-Form Matting Epsilon selesai.")
    print("\nSelesai! Semua tabel tersimpan di outputs/tables/ dan gambar di outputs/figures/.")


if __name__ == "__main__":
    run_experiments()
