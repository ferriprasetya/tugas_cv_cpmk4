# PLAN Pengerjaan Tugas CPMK 4 — Computational Photography

- **Nama:** Ferri Adi Prasetya
- **NRP:** `5054241019`
- **Tenggat Pengumpulan:** 23 Desember 2026, 23.59 WIB (myITS Classroom)
- **Waktu Tersisa:** 11 hari (12 Des – 23 Des 2026)

---

## 0. Ringkasan Penugasan NRP (`5054241019`)

Tiga digit terakhir: `D3 = 0`, `D2 = 1`, `D1 = 9`.

| Komponen | Nilai & Aturan | Wajib Dikerjakan |
| --- | --- | --- |
| **Track** | `D1 = 9` (ganjil) | **Track M: Image Matting & Compositing** |
| **Matting (`D3`)** | `D3 = 0` (`0 mod 2 = 0`) | **Closed-form matting** (`pymatting`) menggunakan **trimap buatan sendiri** |
| **Blending Baseline** | Wajib Track M | **Alpha blending (*feathering*)** |
| **Blending Pembanding (`D2`)** | `D2 = 1` (`1 mod 3 = 1`) | **Poisson blending (`cv2.NORMAL_CLONE`)** |
| **Harmonization** | Wajib Track M | Pencocokan **mean & deviasi standar** per kanal ruang warna **CIE Lab** (`L`, `a`, `b`) |

---

## Fase 1: Pengumpulan Data Personal (12–13 Des 2026) — *PRIORITAS SEKARANG*

> **PENTING:** Karena Anda sedang mengumpulkan foto sekarang, pastikan seluruh syarat wajib dan kondisi sulit terpenuhi sejak awal agar tidak perlu memotret ulang.

### Checklist Wajib Pemotretan
- [ ] **Total ≥ 10 foto asli** (dipotret sendiri di kampus ITS dan/atau lingkungan pribadi).
  - Rekomendasi pembagian praktis agar seluruh syarat terpenuhi:
    - **5–6 foto Foreground (FG)** yang bervariasi (objek/subjek yang akan diekstrak).
    - **4–5 foto Background (BG)** di lokasi berbeda (termasuk lokasi ikonik ITS, ruangan indoor, outdoor siang/sore/malam).
    - **Minimal 1 foto Acuan (*Ground Truth* Komposit):** objek yang **sama** dipotret langsung secara nyata di lokasi target BG (dipakai untuk menghitung **PSNR, SSIM, LPIPS** citra komposit!).
- [ ] **Kondisi Sulit Wajib 1 — Tepi Halus (≥ 2 foto):**
  - Contoh: rambut manusia, bulu boneka/hewan, daun/tanaman pot, atau kain tipis/transparan.
  - Tips: potret di depan latar belakang yang relatif kontras agar *trimap* lebih bersih, atau sengaja sediakan 1 kasus latar agak mirip untuk bahan analisis **kasus gagal** (*color line assumption violation*).
- [ ] **Kondisi Sulit Wajib 2 — Perbedaan Pencahayaan Nyata (≥ 2 pasangan FG–BG):**
  - Contoh: FG di dalam kamar/ruangan lampu kuning (*warm indoor*) → BG luar ruangan siang hari (*cool daylight*), atau FG siang → BG sore/malam.
- [ ] **Frame Pendamping NRP:**
  - Setiap foto wajib punya 1 foto pendamping di lokasi yang sama berisi kertas bertuliskan **`5054241019` + tanggal pemotretan** (misal `12/12/2026`).
- [ ] **Keutuhan Metadata EXIF:**
  - Transfer foto via **kabel USB / Google Drive / AirDrop / LocalSend (tanpa kompresi)**.
  - **JANGAN** kirim lewat WhatsApp/Telegram biasa karena menghapus EXIF.
- [ ] **Izin Subjek:**
  - Jika memotret orang lain (atau teman), minta izin secara eksplisit dan catat pernyataannya di `README.md`.

### Konvensi Penamaan File di `data/raw/`
Agar skrip `run_all.py` rapi dan otomatis:
- Foto foreground: `fg_01_daun.jpg`, `fg_02_boneka_bulu.jpg`, `fg_03_...jpg`
- Foto background: `bg_01_its_outdoor.jpg`, `bg_02_malam.jpg`, ...
- Foto acuan ground truth komposit: `gt_comp_01.jpg`
- Frame pendamping NRP: `nrp_fg_01_daun.jpg`, `nrp_bg_01_its_outdoor.jpg`, ...
- Data eksternal (opsional, hanya pembanding tambahan): `data/external/ext_<nama>.jpg`

### Verifikasi Fase 1
- [ ] Jalankan skrip pengecekan EXIF (akan dibuat di `src/check_exif.py`) untuk memastikan 100% file di `data/raw/` memiliki EXIF utuh (kamera, timestamp, resolusi).
- [ ] Catat progres di `LOGBOOK.md` dan lakukan `git commit` pertama (setup + metadata data).

---

## Fase 2: Persiapan Trimap, Anotasi Ground Truth, & Commit Hipotesis (14–15 Des 2026)

### 2.1 Pembuatan Trimap (`data/trimaps/`)
- Buat *trimap* manual untuk setiap foto FG dengan 3 nilai piksel standar:
  - `0` (hitam) = pasti *background*
  - `128` (abu-abu) = wilayah *unknown* (area tepi/rambut/daun/bulu)
  - `255` (putih) = pasti *foreground*
- Alat yang bisa dipakai: GIMP / Photoshop / Krita / skrip bantu berbasis mask kasar + morfologi (`cv2.erode` & `cv2.dilate`), lalu dipoles manual di area tepi halus.
- Simpan sebagai PNG *grayscale* 8-bit (`trimap_fg_01.png`, dst.) dengan resolusi identik dengan citra FG.

### 2.2 Anotasi Manual Alpha Matte Ground Truth (`data/gt_alpha/`)
- Syarat wajib metrik **SAD & MSE alpha matte**:
  - Pilih minimal **2 crop ukuran 200×200 piksel** pada wilayah kritis (*unknown*, misalnya tepi daun/rambut/bulu).
  - Buat anotasi *alpha matte* manual seteliti mungkin (atau gunakan juga tambahan dataset publik `ext_` sebagai pembanding sekunder jika ingin memperkuat analisis).
  - Simpan koordinat crop (`x, y, 200, 200`) di konfigurasi pasangan eksperimen agar `run_all.py` mereproduksi evaluasi secara deterministik.

### 2.3 Menulis & Commit `HIPOTESIS.md` (**WAJIB SEBELUM EKSPERIMEN!**)
- Isi `HIPOTESIS.md` secara mandiri berdasarkan teori dari `materi_image_mating_and_compositing.md`:
  - Prediksi kapan **Alpha Blending (*feathering*)** vs. **Poisson (`NORMAL_CLONE`)** unggul (kaitkan dengan *gradient domain consistency*, *color bleeding*, *ghosting*, *abrupt intensity change*).
  - Prediksi pengaruh **Lab Harmonization** pada pasangan pencahayaan berbeda (*incompatible illumination*).
  - Prediksi tren **Ablation Study**.
- **Commit `HIPOTESIS.md` ke Git sebelum menjalankan kode eksperimen apa pun**, lalu catat tanggal *commit*-nya (wajib tampil di Slide 4 presentasi!).

---

## Fase 3: Implementasi Pipeline Inti (`src/`) (15–17 Des 2026)

Struktur modul yang akan dibuat secara bertahap dan bersih:

1. **`src/matting.py` — Closed-Form Matting (`D3 = 0`)**
   - Menggunakan `pymatting.estimate_alpha_cf(image, trimap, laplacian_kwargs={"epsilon": ...})` pada citra `float64` rentang `[0, 1]`.
   - Ekstraksi warna *foreground* bersih (`estimate_foreground_ml` dari `pymatting`) untuk mencegah *color spill* dari latar asli pada piksel semi-transparan.
   - Catatan teori untuk Viva: pahami *Matting Laplacian* & *Color Line Model* (Levin et al., 2008) — mengasumsikan warna FG dan BG masing-masing berada pada garis lurus di ruang RGB dalam jendela lokal $3 \times 3$.

2. **`src/blending.py` — Alpha Blending (*Feathering*) vs. Poisson (`NORMAL_CLONE`)**
   - **Baseline — Alpha Blending (*Feathering*):**
     - Persamaan compositing: $I = \alpha F + (1 - \alpha) B$.
     - Implementasi *feathering* pada batas $\alpha$ (misal *Gaussian blur* / *distance-based feathering* dengan parameter `feather_radius`) sehingga bisa dibandingkan dan di-ablation.
   - **Pembanding (`D2 = 1`) — Poisson Blending (`cv2.NORMAL_CLONE`):**
     - Persiapan mask biner dari $\alpha$ (misal threshold $\alpha > \tau$) dan koordinat `center` penempatan objek di BG.
     - Pemanggilan `cv2.seamlessClone(src, dst, mask, center, cv2.NORMAL_CLONE)`.
     - Catatan penting: pastikan ROI tidak keluar batas citra BG (hindari *crash* OpenCV saat live demo!).

3. **`src/harmonization.py` — CIE Lab Color Harmonization**
   - Konversi FG (wilayah mask $\alpha > 0.5$) dan BG (atau wilayah lokal BG di sekitar penempatan objek) ke ruang warna **CIE Lab** (`cv2.cvtColor(..., cv2.COLOR_BGR2LAB)` dalam `float32`).
   - Hitung $\mu_{FG}, \sigma_{FG}$ dan $\mu_{BG}, \sigma_{BG}$ per kanal (`L`, `a`, `b`).
   - Transformasi Reinhard / *mean-std matching* per kanal:
     $$C'_{FG} = \frac{C_{FG} - \mu_{FG}}{\sigma_{FG} + \epsilon} \cdot \sigma_{BG} + \mu_{BG}$$
   - Dukungan parameter bobot $\lambda \in [0, 1]$ (`harmonize_strength`): $C_{\text{out}} = (1 - \lambda) C_{FG} + \lambda C'_{FG}$ (bagus untuk ablation & live demo!).
   - Clip ke rentang valid Lab lalu konversi kembali ke BGR sebelum/sesudah kompositing (uji urutan pipeline dan catat dampaknya!).

4. **`src/metrics.py` — Evaluasi Kuantitatif**
   - **Alpha Matte (pada wilayah *unknown* trimap = 128):**
     - **SAD** (*Sum of Absolute Differences*): $\sum_{i \in U} |\hat{\alpha}_i - \alpha_i|$
     - **MSE** (*Mean Squared Error*): $\frac{1}{|U|} \sum_{i \in U} (\hat{\alpha}_i - \alpha_i)^2$
   - **Citra Komposit (terhadap foto acuan *ground truth*):**
     - **PSNR** (`skimage.metrics.peak_signal_noise_ratio`)
     - **SSIM** (`skimage.metrics.structural_similarity`)
     - **LPIPS** (`lpips.LPIPS(net='alex')` — catat bahwa bobot otomatis terunduh ke cache PyTorch, tidak di-commit ke repo).
   - **Statistik Warna Lab (FG vs. BG, sebelum & sesudah harmonization):**
     - Selisih $|\mu_{FG} - \mu_{BG}|$ dan $|\sigma_{FG} - \sigma_{BG}|$ pada masing-masing kanal `L`, `a`, `b`.

5. **`src/visualize.py` — Visualisasi Kualitatif & Grafik**
   - Grid *side-by-side*: `[FG | BG | Trimap | Alpha Matte | Alpha Blending | Alpha + Harmonize | Poisson NORMAL_CLONE | Poisson + Harmonize | (GT jika ada)]`.
   - Potongan *zoom* (crop 2×–4×) pada wilayah kritis (tepi rambut/bulu/daun, sambungan objek-latar).
   - Grafik garis metrik untuk *ablation study*.

6. **`run_all.py` & `demo_cli.py`**
   - `run_all.py`: membaca daftar pasangan eksperimen dari `configs/experiments.json`, mengeksekusi seluruh pipeline dengan `SEED = 42`, menyimpan tabel ke `outputs/tables/` dan gambar ke `outputs/figures/`.
   - `demo_cli.py`: menerima `--fg`, `--bg`, `--trimap` (atau `--mask`), `--method`, `--feather-radius`, `--epsilon`, `--harmonize`, `--harmonize-strength`, `--scale`, `--offset-x`, `--offset-y`, `--out` untuk *live demo unseen input*.

---

## Fase 4: Eksperimen, Ablation Study, & Survei Responden (17–19 Des 2026)

### 4.1 Eksperimen Utama
- Jalankan `python run_all.py` pada seluruh pasangan foto personal (termasuk ≥2 kasus tepi halus, ≥2 kasus beda pencahayaan, dan ≥1 kasus acuan GT komposit).
- Simpan seluruh tabel metrik (SAD, MSE, PSNR, SSIM, LPIPS, selisih Lab sebelum/sesudah harmonization).

### 4.2 Ablation Study (≥ 1 Parameter, ≥ 4 Nilai Berbeda)
Pilih minimal 1 (atau 2 agar lebih kuat) parameter untuk diuji dengan ≥ 4 nilai:
- **Opsi A (Matting):** Lebar pita *unknown* pada trimap (erosi/dilasi `{5, 15, 30, 50}` piksel) atau regularisasi `epsilon` `{1e-9, 1e-7, 1e-5, 1e-3, 1e-1}` → plot grafik terhadap **SAD & MSE**.
- **Opsi B (Harmonization / Blending):** Kekuatan *Lab harmonization* `lambda` `{0.0, 0.25, 0.5, 0.75, 1.0}` atau *feather radius* `{0, 3, 9, 15, 25}` → plot grafik terhadap **PSNR, SSIM, LPIPS, dan $\Delta\mu_{\text{Lab}}$**.

### 4.3 Evaluasi Subyektif (≥ 5 Responden)
- Siapkan 4–6 pasang perbandingan visual (misal: Alpha vs. Alpha+Lab vs. Poisson vs. Poisson+Lab).
- **Acak urutan tampilan** metode di tiap soal (gunakan *blind label* A, B, C, D) agar tidak bias.
- Minta **≥ 5 responden** (teman/keluarga) memilih hasil paling realistis via Google Form / langsung.
- Rekap jumlah suara per metode ke tabel di `outputs/tables/user_study.csv`.

---

## Fase 5: Analisis Mandiri (Kasus Gagal & Hipotesis vs. Hasil) (19–20 Des 2026)

> **ATURAN KERAS KEBIJAKAN AI:** Bagian ini **WAJIB ditulis sendiri oleh mahasiswa**, dilarang menggunakan AI untuk menulis analisis kasus gagal atau perbandingan hipotesis vs. hasil!

1. **Minimal 3 Kasus Gagal (dengan gambar + potongan *zoom*):**
   - Analisis penyebab merujuk teori (misal: *color line violation* saat warna FG ≈ BG pada *closed-form matting*, *color bleeding* / pergeseran warna ekstrem pada Poisson `NORMAL_CLONE` saat kontras batas tinggi, *ghosting/halo* pada *alpha feathering*, atau *missing shadow* / objek tampak melayang sesuai `materi_image_mating_and_compositing.md`).
   - Tuliskan usulan perbaikan konkret untuk masing-masing kasus.
2. **Perbandingan Hipotesis vs. Hasil:**
   - Lengkapi Bagian 4 di `HIPOTESIS.md`: prediksi mana yang terbukti benar/salah dan mengapa berdasarkan angka metrik & observasi visual.
3. **Lengkapi `AI_DECLARATION.md`:**
   - Pastikan tabel 5 kolom lengkap + **minimal 1 contoh saran AI yang salah/kurang tepat**, cara mendeteksinya, dan cara memperbaikinya.

---

## Fase 6: Deliverables — Presentasi, Video Demo, & Persiapan Live Demo (21–22 Des 2026)

### 6.1 Presentasi (`.pptx` & `.pdf` — Template `IF_PPT_Template_1`, 14 Slide Wajib)
- [ ] **Slide 1:** Judul, subjudul (*Track M: Image Matting & Compositing*), Ferri Adi Prasetya, `5054241019`, Visi Komputer.
- [ ] **Slide 2:** Penugasan NRP (`D1=9, D2=1, D3=0`) & metode wajib.
- [ ] **Slide 3:** Kolase ≥ 10 foto personal + bukti *frame* NRP.
- [ ] **Slide 4:** Hipotesis (dari `HIPOTESIS.md` + tanggal *commit* Git).
- [ ] **Slide 5–6:** Metode: persamaan compositing, *closed-form matting* (*color line* & Matting Laplacian), *alpha feathering* vs. Poisson `NORMAL_CLONE`, *Lab harmonization*, dan diagram *pipeline*.
- [ ] **Slide 7–8:** Hasil kuantitatif (tabel SAD/MSE, PSNR/SSIM/LPIPS, $\Delta\text{Lab}$, hasil survei ≥ 5 responden) & kualitatif (grid *side-by-side* + *zoom*).
- [ ] **Slide 9:** *Ablation study* (grafik + interpretasi).
- [ ] **Slide 10:** Perbandingan Hipotesis vs. Hasil (benar/salah & alasannya).
- [ ] **Slide 11–12:** Minimal 3 Kasus Gagal (gambar + *zoom*, penyebab teoritis, usulan perbaikan).
- [ ] **Slide 13–14:** Deklarasi AI, kesimpulan, refleksi etika, referensi.
- [ ] Ekspor ke `.pptx` dan `.pdf`.

### 6.2 Video Demo (Maks. 8 Menit)
- [ ] Wajah dan suara tampil jelas.
- [ ] *Screen recording* menjalankan `run_all.py` dan/atau `demo_cli.py` (`input → proses → output`).
- [ ] **Jelaskan 1 fungsi inti baris per baris** (misal: fungsi `lab_harmonize` atau `closed_form_matting` + `alpha_blend`).

### 6.3 Latihan Live Demo *Unseen Input* (Bobot K1 = 50%!)
- [ ] Uji `demo_cli.py` dengan foto & trimap baru yang belum pernah masuk `data/raw/` (termasuk ukuran berbeda, rasio aspek berbeda, dan objek dekat pinggir citra).
- [ ] Pastikan mampu memprediksi dampak perubahan parameter saat ditanya dosen:
  - Apa yang terjadi jika `feather_radius` diperbesar? (batas lebih halus, tapi detail halus kabur / muncul *halo*/*ghosting*)
  - Apa yang terjadi jika `epsilon` di *closed-form matting* diperbesar? (alpha matte lebih halus tapi kurang tajam di rambut/daun; jika terlalu kecil lebih sensitif terhadap noise)
  - Apa yang terjadi jika `harmonize_strength` diubah dari `0.0` ke `1.0`? (warna FG mendekati distribusi Lab BG, mengurangi *incompatible illumination* namun berisiko *over-shift* jika warna BG ekstrem)
  - Mengapa Poisson `NORMAL_CLONE` bisa mengubah warna objek secara drastis? (karena menyelesaikan persamaan Poisson di domain gradien dengan kondisi batas Dirichlet dari piksel BG)
- [ ] Pahami setiap baris kode di `src/` untuk sesi *viva* (±6 menit).

---

## Fase 7: Verifikasi Akhir & Pengumpulan (23 Des 2026, sebelum 23.59 WIB)

- [ ] Uji *clean run*: jalankan `python run_all.py` dari awal dan pastikan semua tabel & gambar tergenerasi tanpa error.
- [ ] Pastikan tidak ada bobot model (`.pth`/`.ckpt`) ter-commit di Git.
- [ ] Pastikan riwayat *commit* Git bertahap (bukan *commit* tunggal!) dan `HIPOTESIS.md` ter-commit sebelum *commit* eksperimen.
- [ ] Push ke repositori Git remote (GitHub/GitLab) dan pastikan aksesnya bisa dibuka dosen.
- [ ] Kumpulkan di myITS Classroom: **tautan repositori Git**, **tautan video demo**, serta **file presentasi (`.pptx` dan `.pdf`)**.

