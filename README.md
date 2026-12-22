# Tugas CPMK 4 — Image Matting & Compositing

- **Nama:** Ferri Adi Prasetya
- **NRP:** 5054241019
- **Mata Kuliah:** EA234503 – Visi Komputer (ITS)
- **Dosen Pengampu:** Anny Yuniarti

---

## 1. Penugasan Berbasis NRP (`5054241019`)

Tiga digit terakhir NRP: `D3 = 0`, `D2 = 1`, `D1 = 9`.

| Digit | Nilai | Aturan | Penugasan Wajib |
| --- | :---: | --- | --- |
| `D1` | `9` | Ganjil | **Track M: Matting & Compositing** (ekstraksi *alpha matte*, *alpha blending*/*feathering* baseline, *harmonization* mean & std kanal **Lab**) |
| `D2` | `1` | `1 mod 3 = 1` | **Poisson blending (`cv2.NORMAL_CLONE`)** sebagai metode *blending* kedua |
| `D3` | `0` | `0 mod 2 = 0` | **Closed-form matting** (`pymatting`) dengan *trimap* buatan sendiri |

---

## 2. Struktur Direktori

```text
cpmk4-5054241019/
├── README.md
├── PLAN.md
├── HIPOTESIS.md
├── LOGBOOK.md
├── AI_DECLARATION.md
├── requirements.txt
├── run_all.py            # Reproduksi seluruh tabel & gambar dari data/raw/
├── demo_cli.py           # CLI untuk live demo unseen input
├── src/                  # Modul matting, blending, harmonization, evaluasi
├── data/
│   ├── raw/              # Foto asli (≥10) + frame NRP + EXIF utuh
│   ├── trimaps/          # Trimap buatan sendiri (0=BG, 128=Unknown, 255=FG)
│   ├── gt_alpha/         # Anotasi manual alpha matte (≥2 crop 200x200)
│   └── external/         # (Opsional) Pembanding eksternal berawalan ext_
└── outputs/
    ├── figures/          # Grid side-by-side, zoom, grafik ablation
    └── tables/           # Tabel metrik evaluasi (CSV/Markdown)
```

---

## 3. Cara Menjalankan

### Instalasi Dependensi

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Reproduksi Seluruh Eksperimen

```bash
python run_all.py
```

### Live Demo (*Unseen Input*)

```bash
.venv/bin/python demo_cli.py \
  --fg data/raw/fg_01_botol_air.HEIC \
  --bg data/raw/bg_04_meja_target_gt.HEIC \
  --trimap data/trimaps/trimap_fg_01_botol_air.png \
  --method both \
  --feather-radius 1 \
  --harmonize \
  --harmonize-strength 0.65 \
  --out outputs/figures/demo_result.png
```

Argumen penting yang bisa diubah langsung saat demo: `--method {alpha,poisson,both}`, `--feather-radius`, `--epsilon`, `--harmonize`, `--harmonize-strength`, `--scale`, `--cx`, `--cy`, serta dukungan `--mask` (otomatis dikonversi menjadi *trimap*).

---

## 4. Pernyataan Izin Foto & Etika Data

- Seluruh foto utama di `data/raw/` dipotret langsung oleh **Ferri Adi Prasetya (5054241019)** tanpa manipulasi/generasi AI, dengan metadata EXIF asli dan *frame* pendamping NRP + tanggal.
- **Izin Subjek:** Seluruh foto di `data/raw/` hanya memuat objek benda mati (botol air, papan pemenang, boneka bulu, pouch kain, tube perawatan wajah, meja, kursi, dan dinding) di lingkungan kampus ITS dan kamar kos tanpa menampilkan wajah atau individu lain, sehingga tidak terdapat pelanggaran privasi subjek manusia.

