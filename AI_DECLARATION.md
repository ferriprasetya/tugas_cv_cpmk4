# Deklarasi Penggunaan AI (`AI_DECLARATION.md`)

Sesuai kebijakan mata kuliah EA234503 – Visi Komputer:
- AI hanya digunakan untuk membantu penulisan kode, *debugging*, setup struktur proyek, dan pemahaman materi.
- Foto data wajib, analisis kasus gagal, serta perbandingan hipotesis vs. hasil dikerjakan sepenuhnya secara mandiri oleh mahasiswa.

---

## 1. Tabel Penggunaan Alat AI

| Alat | Tujuan | Prompt Utama | Bagian dari AI | Yang Anda Ubah |
| --- | --- | --- | --- | --- |
| Antigravity (Gemini) | Setup struktur repositori minimal dan penyusunan `PLAN.md` berdasarkan ketentuan tugas & NRP | *"setup repo (buat folder baru, jangan di root ini), dengan minimal template dan PLAN.md berisi plan pengerjaan secara rinci"* | Struktur awal direktori, template `README.md`, `PLAN.md`, `HIPOTESIS.md`, `LOGBOOK.md`, `AI_DECLARATION.md`, placeholder `run_all.py` & `demo_cli.py` | Menyesuaikan nama folder menjadi `cpmk4-5054241019` dan menyiapkan isian mandiri untuk `HIPOTESIS.md` serta foto personal. |
| Antigravity (Gemini) | Implementasi modul *pipeline* Track M (`src/*.py`), `run_all.py`, `demo_cli.py`, dan skrip bantu *trimap* | *"kerjakan pada cpmk4-5054241019, commit dulu yang sudah ada, lalu lakukan langkah per-langkah, lalu commit tiap langkahnya"* | `src/check_exif.py`, `src/io_utils.py`, `src/make_trimaps.py`, `src/matting.py`, `src/blending.py`, `src/harmonization.py`, `src/metrics.py`, `src/visualize.py`, `configs/experiments.json`, `run_all.py`, `demo_cli.py` | Memeriksa dan meninjau seluruh kode baris demi baris, menyesuaikan posisi penempatan objek (`cx_ratio`, `cy_ratio`, `scale`) berdasarkan inspeksi visual, serta memverifikasi hasil demo CLI. |
| Antigravity (Gemini) | Audit cacat visual pipeline, perbaikan ROI matting `1200px`, blending bebas *black-halo*, *local Lab harmonization*, perbaikan *zoom*, serta skrip crop `200×200` evaluasi SAD/MSE | *"Lakukan analisis apakah pemilihan model dan penyusunan pipeline termasuk processing gambar sudah sesuai dengan tugas saya (NRP 019)... apa yang perlu dilakukan disini? buat plannya"* | Pembaruan `src/matting.py`, `src/make_trimaps.py`, `src/blending.py`, `src/harmonization.py`, `src/visualize.py`, `src/make_gt_alpha_crops.py`, `run_all.py`, `demo_cli.py`, `configs/experiments.json` | Memverifikasi hasil visual setiap pair, mengoreksi ulang kontur botol `pair_01` dan skala boneka `pair_03` (`0.155`), serta memastikan kesesuaian dengan teori materi kuliah. |

---

## 2. Catatan Saran AI yang Salah / Kurang Tepat

### 1. *Crash* `ZeroDivisionError` pada `epsilon = 1e-9` & Koordinat Awal Penempatan Meja
- **Konteks / Saran AI:** Pada rancangan awal *ablation study* untuk parameter regularisasi *closed-form matting* (`configs/experiments.json`), AI menyarankan daftar nilai `matting_epsilons` mulai dari `1e-9` hingga `1e-1` tanpa batas bawah di `src/matting.py`. Selain itu, koordinat awal penempatan objek pada `bg_01_meja_lab_indoor` (`cy_ratio = 0.72`, `scale = 0.36`) membuat objek sedikit melewati tepi depan meja.
- **Cara Mendeteksi:** Terdeteksi langsung saat eksekusi `python run_all.py` yang gagal dengan `ZeroDivisionError: division by zero` di dalam `pymatting/laplacian/cf_laplacian.py` ketika `epsilon = 1e-9` pada jendela lokal $3 \times 3$ yang memiliki variansi warna mendekati nol (matriks kovarians singular). Masalah penempatan terdeteksi melalui inspeksi visual pada `outputs/figures/pair_01_botol_meja_grid.png`.
- **Cara Memperbaiki:** Menambahkan pembatasan nilai aman `safe_eps = max(float(epsilon), 1e-7)` di `src/matting.py` agar *pipeline* dan `demo_cli.py` tidak pernah *crash* pada input baru, mengubah rentang *ablation* ke `[1e-7, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1]`, serta menyesuaikan `cx_ratio`, `cy_ratio`, dan `scale` di `configs/experiments.json` sehingga objek bertumpu rapi di permukaan meja.

### 2. *Black Halo* Feathering, Global Lab Harmonization, & Bug Crop Zoom
- **Konteks / Saran AI:** Pada implementasi awal `src/blending.py`, `src/harmonization.py`, dan `src/visualize.py`, AI menerapkan `GaussianBlur` dengan `feather_radius = 5` (kernel `11×11`) di atas `canvas_fg` yang dipadding hitam `(0,0,0)` pada resolusi `800px`, menghitung statistik Lab dari seluruh gambar latar belakang (`strength = 1.0`), serta memotong tampilan `save_zoom_grid` hingga `int(h * 0.65)`.
- **Cara Mendeteksi:** Terdeteksi langsung melalui inspeksi visual pada seluruh gambar `outputs/figures/*_zoom.png` dan `*_grid.png`: tepi objek tampak tergerus terlalu dalam dengan lingkaran bayangan hitam (*dark halo*), boneka lumba-lumba biru berubah menjadi abu-abu gelap dan botol putih menjadi biru pekat pada `Alpha + Lab`, serta 35% bagian bawah objek terpotong di gambar *zoom*.
- **Cara Memperbaiki:** Menambahkan ekstrapolasi warna FG di luar mask pada `alpha_blend_feather` dan menurunkan default `feather_radius = 1` pada resolusi `1200px`, mengubah `harmonize_lab` agar memakai statistik lokal BG di sekitar `bbox` (*locality property*) dengan pembatasan rasio `std` `[0.65, 1.45]` dan `chroma_weight = 0.45`, serta menghapus pemotongan `int(h * 0.65)` di `save_zoom_grid`.

### 3. Kontur Trimap Botol (`pair_01_botol_meja`) Masih Kelebihan & Tidak Presisi
- **Konteks / Saran AI:** Setelah perbaikan pertama pada `src/make_trimaps.py`, AI masih mempertahankan poligon manual 18 titik dengan pita *unknown* (`erode_px=9, dilate_px=11`) untuk `fg_01_botol_air` tanpa mengecek kesesuaiannya terhadap lekukan asli botol.
- **Cara Mendeteksi:** Terdeteksi melalui inspeksi visual hasil `pair_01_botol_meja_zoom.png` dan gambar individual `pair_01`: pinggiran botol (terutama lengkungan bahu, tutup, dan dasar botol yang berkontras rendah terhadap meja krem) masih terlihat kelebihan potongan/menyisakan pinggiran latar asal. Diverifikasi lebih lanjut dengan memplot overlay *trimap* dan grid koordinat ternormalisasi di atas foto asli botol.
- **Cara Memperbaiki:** Mengganti `build_trimap_botol` di `src/make_trimaps.py` dari 18 titik kasar menjadi kontur presisi 36 titik yang mengikuti lekukan asli tutup, bahu, dinding, dan dasar botol, serta mempersempit pita *unknown* menjadi `erode_px=5, dilate_px=7` agar *Closed-Form Matting* menghasilkan tepi botol yang bersih.

### 4. Skala Penempatan Boneka (`pair_03_boneka_kursi`) Terlalu Besar
- **Konteks / Saran AI:** Saat menaikkan skala objek di `configs/experiments.json` agar detail bulu lebih terlihat, AI menyarankan `scale = 0.22` untuk `pair_03_boneka_kursi`.
- **Cara Mendeteksi:** Terdeteksi melalui inspeksi visual proporsi geometris (*unreasonable scale*) pada hasil komposit penuh `pair_03_boneka_kursi`: ukuran boneka lumba-lumba tampak terlalu besar dan tidak proporsional terhadap lebar bilah kursi kayu.
- **Cara Memperbaiki:** Menurunkan nilai `scale` untuk `pair_03_boneka_kursi` di `configs/experiments.json` menjadi `0.155` (~0,7× dari ukuran sebelumnya) dan menjalankan ulang `run_all.py` sehingga ukuran boneka di atas kursi terlihat natural.

