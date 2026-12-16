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
python demo_cli.py \
  --fg path/to/foreground.jpg \
  --bg path/to/background.jpg \
  --trimap path/to/trimap.png \
  --method poisson \
  --harmonize \
  --out outputs/demo_result.png
```

*(Argumen CLI akan disesuaikan kembali setelah implementasi modul `src/` selesai.)*

---

## 4. Pernyataan Izin Foto & Etika Data

- Seluruh foto utama di `data/raw/` dipotret langsung oleh **Ferri Adi Prasetya (5054241019)** tanpa manipulasi/generasi AI, dengan metadata EXIF asli dan *frame* pendamping NRP + tanggal.
- **Izin Subjek:** *(Lengkapi setelah pengumpulan foto selesai — nyatakan apakah tidak ada orang lain dalam foto, atau tuliskan pernyataan izin dari individu yang tampil dalam foto.)*

