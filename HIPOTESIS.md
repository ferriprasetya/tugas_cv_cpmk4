# Hipotesis Eksperimen (Track M — NRP 5054241019)

> **Catatan Wajib:** Dokumen ini harus ditulis sendiri dan **di-commit ke Git sebelum eksperimen dijalankan**.
> Bagian perbandingan *Hipotesis vs. Hasil* wajib ditulis sendiri oleh mahasiswa (dilarang ditulis oleh AI).

**Tanggal Penulisan:** *(isi sebelum commit)*  
**Target Metode:**
1. *Closed-form matting* (`pymatting`) dengan *trimap* buatan sendiri
2. *Alpha blending* (*feathering*) — *baseline*
3. *Poisson blending* (`cv2.NORMAL_CLONE`)
4. *Lab Color Harmonization* (pencocokan *mean* dan *std* per kanal `L`, `a`, `b`)

---

## 1. Prediksi Metode Blending (Alpha Blending vs. Poisson `NORMAL_CLONE`)

- **Kapan Alpha Blending (*feathering*) diprediksi unggul:**  
  *(Tuliskan prediksi Anda — misal terkait warna asli objek, objek bertepi halus seperti rambut/daun, atau latar dengan kontras batas tinggi.)*

- **Kapan Poisson Blending (`cv2.NORMAL_CLONE`) diprediksi unggul:**  
  *(Tuliskan prediksi Anda — misal terkait transisi gradien mulus dan adaptasi pencahayaan pada objek bertepi tegas.)*

- **Potensi kelemahan / kasus gagal yang diprediksi:**  
  *(Misal: color bleeding pada Poisson, ghosting/halo pada alpha blending, pelanggaran asumsi color line pada closed-form matting.)*

---

## 2. Prediksi Dampak Lab Color Harmonization

- **Pengaruh terhadap selisih statistik warna Lab ($\Delta \mu_L, \Delta \mu_a, \Delta \mu_b$ dan $\Delta \sigma$):**  
  *(Tuliskan prediksi Anda sebelum dan sesudah harmonization, khususnya pada pasangan FG–BG dengan pencahayaan berbeda.)*

- **Pengaruh terhadap metrik PSNR, SSIM, LPIPS dan persepsi visual:**  
  *(Tuliskan prediksi Anda — apakah harmonization selalu meningkatkan realisme atau bisa membuat warna objek terlalu ekstrem/terdistorsi?)*

---

## 3. Prediksi Eksperimen Ablation

- **Parameter yang diuji ($\ge 4$ nilai):** *(Tentukan parameter, misal: radius feathering / lebar pita unknown trimap / kekuatan harmonization $\lambda$ / epsilon closed-form matting)*
- **Prediksi tren metrik:**  
  *(Tuliskan prediksi bagaimana kurva SAD/MSE atau PSNR/SSIM/LPIPS berubah seiring perubahan nilai parameter.)*

---

## 4. Perbandingan Hipotesis vs. Hasil Akhir

*(ISI BAGIAN INI SETELAH EKSPERIMEN SELESAI — TULIS MANDIRI TANPA AI)*

| Aspek Hipotesis | Prediksi Awal | Hasil Aktual | Status (Benar/Sebagian/Salah) & Alasan |
| --- | --- | --- | --- |
| Alpha vs. Poisson | ... | ... | ... |
| Lab Harmonization | ... | ... | ... |
| Ablation Study | ... | ... | ... |

