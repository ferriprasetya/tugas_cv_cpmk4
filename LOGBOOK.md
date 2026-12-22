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

### 2026-12-22 (Dataset Final 10 Foto, Evaluasi GT Komposit PSNR/SSIM/LPIPS, & Eksperimen Lengkap)
- **Yang dicoba / dikerjakan:**
  - Mengganti 3 pasang foto lama yang kurang sesuai dengan 7 foto baru (`dataset-v2`) sehingga total dataset di `data/raw/` genap **10 foto asli + 9 frame NRP (19 file `.HEIC`, 100% EXIF utuh)**, memenuhi syarat tepi halus (`fg_03_boneka_bulu`, `fg_04_pouch_kain`), pencahayaan kontras (`bg_02_dinding_gelap`, `bg_03_kursi_kayu_hangat`), dan **Ground Truth komposit** (`fg_05_kahf` + `bg_04_meja_target_gt` → `gt_comp_01_kahf`).
  - Membuat dan memverifikasi *trimap* untuk 3 *foreground* baru (`data/trimaps/`).
  - Menjalankan `run_all.py` untuk seluruh 6 pasangan eksperimen + 3 *ablation study* (`pair_03_boneka_kursi`).
- **Hasil singkat:**
  - `composite_gt_metrics.csv` berhasil menghitung **PSNR, SSIM, dan LPIPS** pada `pair_06_kahf_gt`: *Alpha feathering* mencapai PSNR tertinggi (`23.13 dB`, SSIM `0.7709`), *Alpha + Lab* mencapai LPIPS terbaik (`0.2142`), sementara *Poisson `NORMAL_CLONE`* mengalami *color bleeding* dari dinding biru (`PSNR 22.27 dB`, `LPIPS 0.2271`).
  - Pada pasangan pencahayaan kontras (`pair_03_boneka_kursi` dan `pair_05_papan_dinding_gelap`), *Lab Harmonization* menurunkan jarak *mean* Lab secara signifikan (`70.27 → 0.80` dan `121.20 → 1.05`).
- **Keputusan berikutnya:**
  - Melengkapi anotasi manual 2 crop `200×200` untuk metrik SAD/MSE *alpha matte* di `data/gt_alpha/`.
  - Menjalankan survei ≥ 5 responden (menggunakan gambar individual di `outputs/figures/`), menulis perbandingan hipotesis vs. hasil di `HIPOTESIS.md` serta analisis ≥ 3 kasus gagal secara mandiri, lalu menyelesaikan PPT 14 slide dan video demo sebelum tenggat 23 Desember 2026.

---

<!-- Template entri berikutnya:
### YYYY-MM-DD (Judul Singkat)
- **Yang dicoba / dikerjakan:** ...
- **Hasil singkat:** ...
- **Keputusan berikutnya:** ...
-->

