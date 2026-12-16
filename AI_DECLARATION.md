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

---

## 2. Contoh Saran AI yang Salah / Kurang Tepat

> **Wajib diisi minimal 1 contoh** selama proses implementasi/eksperimen berlangsung.

- **Konteks / Saran AI:** Pada rancangan awal *ablation study* untuk parameter regularisasi *closed-form matting* (`configs/experiments.json`), AI menyarankan daftar nilai `matting_epsilons` mulai dari `1e-9` hingga `1e-1` tanpa batas bawah di `src/matting.py`. Selain itu, koordinat awal penempatan objek pada `bg_01_meja_lab_indoor` (`cy_ratio = 0.72`, `scale = 0.36`) membuat objek sedikit melewati tepi depan meja.
- **Cara Mendeteksi:** Terdeteksi langsung saat eksekusi `python run_all.py` yang gagal dengan `ZeroDivisionError: division by zero` di dalam `pymatting/laplacian/cf_laplacian.py` ketika `epsilon = 1e-9` pada jendela lokal $3 \times 3$ yang memiliki variansi warna mendekati nol (matriks kovarians singular). Masalah penempatan terdeteksi melalui inspeksi visual pada `outputs/figures/pair_01_botol_meja_grid.png`.
- **Cara Memperbaiki:** Menambahkan pembatasan nilai aman `safe_eps = max(float(epsilon), 1e-7)` di `src/matting.py` agar *pipeline* dan `demo_cli.py` tidak pernah *crash* pada input baru, mengubah rentang *ablation* ke `[1e-7, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1]`, serta menyesuaikan `cx_ratio`, `cy_ratio`, dan `scale` di `configs/experiments.json` sehingga objek bertumpu rapi di permukaan meja.

