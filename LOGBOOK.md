# Logbook Pengerjaan Tugas CPMK 4

- **Nama:** Ferri Adi Prasetya
- **NRP:** 5054241019
- **Track:** Track M — Image Matting & Compositing

---

## Catatan Progres

### 2026-12-12 (Minggu 16 — Setup Awal & Persiapan Pengumpulan Data)
- **Yang dicoba / dikerjakan:**
  - Menghitung penugasan NRP `5054241019` (`D1=9` → Track M, `D2=1` → Poisson `NORMAL_CLONE`, `D3=0` → *Closed-form matting*).
  - Menginisialisasi repositori Git lokal `cpmk4-5054241019/` dengan struktur minimal, `PLAN.md`, `README.md`, `HIPOTESIS.md`, `LOGBOOK.md`, dan `AI_DECLARATION.md`.
  - Mulai proses pemotretan data personal (≥10 foto + *frame* NRP + EXIF utuh).
- **Hasil singkat:**
  - Struktur repositori dan rencana pengerjaan rinci (`PLAN.md`) selesai dibuat.
- **Keputusan berikutnya:**
  - Menyelesaikan pemotretan seluruh foto wajib (termasuk ≥2 foto tepi halus, ≥2 pasangan pencahayaan kontras, dan ≥1 foto acuan *ground truth* komposit di lokasi target).
  - Verifikasi metadata EXIF pada seluruh foto di `data/raw/`.
  - Menulis dan melakukan *commit* `HIPOTESIS.md` sebelum memulai implementasi dan eksperimen.

### 2026-12-16 (Minggu 16 — Integrasi Data Awal, Implementasi Pipeline, & Uji Progres)
- **Yang dicoba / dikerjakan:**
  - Memasukkan 6 pasang foto asli awal (4 FG + 2 BG beserta *frame* NRP) dari Lab GIGA ke `data/raw/` dengan verifikasi EXIF utuh (`Apple iPhone 12`, 13 tag EXIF) via `src/check_exif.py`.
  - Membuat 4 *trimap* *foreground* (`data/trimaps/`) dan memverifikasinya secara visual.
  - Mengimplementasikan seluruh modul inti Track M (`src/io_utils.py`, `src/matting.py`, `src/blending.py`, `src/harmonization.py`, `src/metrics.py`, `src/visualize.py`), `configs/experiments.json`, `run_all.py`, dan `demo_cli.py`.
  - Menjalankan eksperimen awal (5 pasangan FG–BG) dan 3 *ablation study* (`harmonize_strength`, `feather_radius`, `matting_epsilon`).
  - Memperbaiki *bug* `ZeroDivisionError` pada `pymatting` saat `epsilon = 1e-9` dengan batas aman `epsilon >= 1e-7`.
- **Hasil singkat:**
  - `run_all.py` berjalan penuh dalam ~20 detik, menghasilkan tabel metrik Lab & *ablation* di `outputs/tables/` serta visualisasi *side-by-side*, *zoom*, dan grafik *ablation* di `outputs/figures/`.
  - `demo_cli.py` berjalan lancar (~1–1.5 detik/citra) untuk mode `alpha`, `poisson`, dan `both`.
- **Keputusan berikutnya:**
  - Melengkapi sisa foto wajib: ≥ 2 foto FG tepi halus (daun/bulu/rambut), ≥ 2 BG beda pencahayaan (*outdoor* siang & malam), dan ≥ 1 set foto *ground truth* komposit (untuk PSNR, SSIM, LPIPS) + anotasi manual 2 crop `200×200` (untuk SAD & MSE).
  - Melengkapi `HIPOTESIS.md` secara mandiri sebelum eksperimen final, melakukan survei ≥ 5 responden, menulis analisis ≥ 3 kasus gagal secara mandiri, serta menyiapkan PPT 14 slide dan video demo.

---

<!-- Template entri berikutnya:
### YYYY-MM-DD (Judul Singkat)
- **Yang dicoba / dikerjakan:** ...
- **Hasil singkat:** ...
- **Keputusan berikutnya:** ...
-->

