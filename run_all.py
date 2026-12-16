"""Entry point reproducibility untuk Tugas CPMK 4 (Track M - NRP 5054241019).

Menjalankan seluruh pipeline eksperimen dari data/raw/ hingga menghasilkan
tabel metrik di outputs/tables/ dan visualisasi di outputs/figures/.
"""

import random
import numpy as np

SEED = 42


def set_seed(seed: int = SEED) -> None:
    random.seed(seed)
    np.random.seed(seed)


def main() -> None:
    set_seed(SEED)
    print("[TODO] Pipeline run_all.py belum diimplementasikan.")
    print("Ikuti tahapan di PLAN.md: kumpulkan data -> commit HIPOTESIS.md -> implementasi src/.")


if __name__ == "__main__":
    main()

