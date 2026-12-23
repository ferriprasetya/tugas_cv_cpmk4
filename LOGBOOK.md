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

### 2026-12-22 (Perbaikan Pipeline, ROI Matting 1200px, Local Lab, & Evaluasi GT Alpha 200×200)
- **Yang dicoba / dikerjakan:**
  - Menganalisis penyebab cacat visual pada eksperimen awal (tepi objek terkikis/*black halo*, potongan 35% bawah objek di `save_zoom_grid`, dan warna objek berubah drastis pada *global Lab* `strength=1.0`).
  - Menaikkan resolusi kerja menjadi `max_dim=1200` dengan optimasi **ROI-accelerated matting** di `src/matting.py` (`pad=32`), serta memperbaiki seluruh 5 *trimap* (`src/make_trimaps.py`) menggunakan erosi/dilasi asimetris, GrabCut ketat pada `fg_05_kahf`, dan kontur 36 titik presisi pada `fg_01_botol_air`.
  - Memperbaiki `src/blending.py`: menambahkan ekstrapolasi warna FG keluar batas mask pada `alpha_blend_feather` untuk menghilangkan *black halo*, menurunkan default `feather_radius` menjadi `1`, serta menambahkan padding aman (`pad=12`) pada `poisson_blend_normal`.
  - Memperbaiki `src/harmonization.py` agar menerapkan *locality property* (statistik target diambil dari wilayah lokal BG di sekitar `bbox` penempatan objek), pembatasan rasio standar deviasi `[0.65, 1.45]`, dan bobot krominansi teredam (`chroma_weight=0.45`, default `strength=0.65`).
  - Memperbaiki bug pemotongan 35% bawah objek di `src/visualize.py` (`save_zoom_grid`) dan menyesuaikan skala `pair_03_boneka_kursi` menjadi `0.155`.
  - Membuat 3 crop `200×200` wilayah batas kritis beserta acuan GT alpha super-sampled dari resolusi penuh (`2268×4032`) di `data/gt_alpha/` (`src/make_gt_alpha_crops.py`) dan mengintegrasikan perhitungan **SAD & MSE** ke `run_all.py` serta *ablation* `epsilon`.
- **Hasil singkat:**
  - Tepi seluruh 5 objek menjadi tajam dan bebas *black halo*, zoom tampil utuh, dan warna asli objek (boneka biru, tutup botol putih) tetap terjaga pada `Alpha + Lab`.
  - `alpha_gt_metrics.csv` tergenerasi pada 3 crop `200×200`: `pair_03_boneka_kursi` (`SAD=194.94`, `MSE=0.01496`), `pair_04_pouch_lantai_gelap` (`SAD=456.00`, `MSE=0.05293`), `pair_01_botol_meja` (`SAD=367.23`, `MSE=0.09024`).
  - Pada `pair_05_kahf_gt` (`composite_gt_metrics.csv`), `alpha_feather_lab` meningkat PSNR-nya menjadi `22.97 dB` (setara `alpha_feather` `23.00 dB`), mengungguli `poisson_normal` (`22.21 dB`).
  - *Ablation* `epsilon` menunjukkan tren monoton `SAD: 194.94 → 584.92` (`MSE: 0.01496 → 0.05038`) untuk `epsilon` `1e-7` hingga `1e-1`.
- **Keputusan berikutnya:**
  - Mengisi `HIPOTESIS.md` secara mandiri, menjalankan survei $\ge 5$ responden, menulis analisis $\ge 3$ kasus gagal secara mandiri, lalu menyusun PPT 14 slide (`.pptx` + `.pdf`) dan merekam video demo ($\le 8$ menit) sebelum tenggat 23 Desember 2026.

### 2026-12-23 (Evaluasi Subyektif 11 Responden via Google Form)
- **Yang dicoba / dikerjakan:**
  - Menjalankan survei *blind-test* 5 kasus komposit (`pair_01`–`pair_05`) dengan 4 metode (`Alpha Blending`, `Alpha + Lab Harmonization`, `Poisson NORMAL_CLONE`, `Poisson + Lab Harmonization`) yang urutannya diacak (`seed=42`, label `Opsi A–D`) melalui Google Form.
  - Mengumpulkan **11 responden unik** (melebihi syarat minimum $\ge 5$ responden, total **55 pilihan**), mengekspor respons Google Sheets ke CSV, lalu memetakan kembali ke metode asli dan merekap ke `outputs/tables/user_study.csv` serta grafik `outputs/figures/user_study_summary.png`.
- **Hasil singkat:**
  - Total suara keseluruhan (55 pilihan): **`Alpha + Lab Harmonization` 26 suara (47.3%)**, **`Alpha Blending` 16 suara (29.1%)**, **`Poisson + Lab Harmonization` 8 suara (14.5%)**, dan **`Poisson NORMAL_CLONE` 5 suara (9.1%)**.
  - `Alpha + Lab Harmonization` mendominasi pada `pair_03_boneka_kursi` (8/11, 72.7%) dan `pair_05_kahf_gt` (8/11, 72.7%), `Alpha Blending` unggul pada `pair_04_pouch_lantai_gelap` (6/11, 54.5%), `Poisson + Lab Harmonization` unggul pada `pair_02_papan_dinding` (4/11, 36.4%), sedangkan `pair_01_botol_meja` berakhir seri tiga arah (`Alpha+Lab`, `Poisson`, `Poisson+Lab` masing-masing 3/11).
- **Keputusan berikutnya:**
  - Melengkapi Bagian 4 `HIPOTESIS.md` (perbandingan hipotesis vs. hasil) dan analisis $\ge 3$ kasus gagal secara mandiri, memfinalkan `AI_DECLARATION.md`, lalu menyusun PPT 14 slide (`.pptx` + `.pdf`) dan merekam video demo ($\le 8$ menit) sebelum tenggat 23 Desember 2026.

---

<!-- Template entri berikutnya:
### YYYY-MM-DD (Judul Singkat)
- **Yang dicoba / dikerjakan:** ...
- **Hasil singkat:** ...
- **Keputusan berikutnya:** ...
-->

