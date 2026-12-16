"""CLI untuk Live Demo Unseen Input (Track M - NRP 5054241019).

Menerima path citra foreground, background, trimap/mask, serta parameter
yang dapat diubah langsung saat demo di hadapan dosen.
"""

import argparse


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Live Demo CLI: Closed-Form Matting, Alpha/Poisson Blending, dan Lab Harmonization"
    )
    parser.add_argument("--fg", type=str, required=True, help="Path citra foreground")
    parser.add_argument("--bg", type=str, required=True, help="Path citra background")
    parser.add_argument("--trimap", type=str, required=True, help="Path trimap (0=BG, 128=Unknown, 255=FG)")
    parser.add_argument(
        "--method",
        type=str,
        choices=["alpha", "poisson"],
        default="alpha",
        help="Metode blending: alpha (feathering) atau poisson (NORMAL_CLONE)",
    )
    parser.add_argument("--feather-radius", type=int, default=5, help="Radius feathering untuk alpha blending")
    parser.add_argument("--epsilon", type=float, default=1e-7, help="Parameter regularisasi closed-form matting")
    parser.add_argument("--harmonize", action="store_true", help="Aktifkan Lab color harmonization")
    parser.add_argument("--harmonize-strength", type=float, default=1.0, help="Bobot blending harmonization (0.0-1.0)")
    parser.add_argument("--out", type=str, default="outputs/demo_result.png", help="Path file output")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    print(f"[TODO] demo_cli.py belum diimplementasikan. Argumen diterima: {vars(args)}")


if __name__ == "__main__":
    main()

