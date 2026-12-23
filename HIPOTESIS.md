# Hipotesis Eksperimen (Track M — NRP 5054241019)

**Tanggal Penulisan:** 16 Desember 2026 
**Target Metode:**
1. *Closed-form matting* (`pymatting`) dengan *trimap* buatan sendiri
2. *Alpha blending* (*feathering*) — *baseline*
3. *Poisson blending* (`cv2.NORMAL_CLONE`)
4. *Lab Color Harmonization* (pencocokan *mean* dan *std* per kanal `L`, `a`, `b`)

---

## 1. Prediksi Metode Blending (Alpha Blending vs. Poisson `NORMAL_CLONE`)

- **Kapan Alpha Blending (*feathering*) diprediksi unggul:**  
  Alpha Blending kemungkinan akan unggul pada objek-objek bertepi halus atau tidak terlalu kontras dengan backgroundnya.

- **Kapan Poisson Blending (`cv2.NORMAL_CLONE`) diprediksi unggul:**  
  Poisson Blending akan unggul pada objek-objek yang memiliki kontras tinggi dengan backgroundnya serta memiliki tepi yang tegas.

- **Potensi kelemahan / kasus gagal yang diprediksi:**  
  Poisson blending akan gagal pada objek-objek yang memiliki kontras rendah dengan backgroundnya. 

---

## 2. Prediksi Dampak Lab Color Harmonization

- **Pengaruh terhadap selisih statistik warna Lab ($\Delta \mu_L, \Delta \mu_a, \Delta \mu_b$ dan $\Delta \sigma$):**  
  Sebelum *harmonization*, selisih rata-rata ($\Delta \mu_L, \Delta \mu_a, \Delta \mu_b$) dan standar deviasi ($\Delta \sigma$) cenderung cukup besar, terutama pada pasangan FG–BG dengan pencahayaan yang berbeda. Sesudah *harmonization*, selisih statistik tersebut kemungkinan akan turun drastis hingga mendekati nol karena nilai *mean* dan *std* tiap kanal pada *foreground* sudah disesuaikan ke statistik warna *background* (meskipun tetap bisa sedikit bergeser jika terjadi *clipping* pada batas nilai piksel).

- **Pengaruh terhadap metrik PSNR, SSIM, LPIPS dan persepsi visual:**  
  Secara visual, *harmonization* umumnya meningkatkan realisme pada pasangan FG–BG dengan pencahayaan berbeda karena tampilan objek jadi lebih menyatu dengan lingkungannya. Namun, metode ini tidak selalu membuat hasil lebih bagus; kalau statistik warna *background* terlalu ekstrem atau jauh berbeda dari warna asli objek, hasil pencocokan warna bisa terlihat terlalu ekstrem dan terdistorsi. Untuk metrik evaluasi, jika dibandingkan terhadap *ground truth* yang pencahayaannya selaras, PSNR dan SSIM kemungkinan akan naik dan LPIPS turun. Sebaliknya, jika dibandingkan terhadap *foreground* awal atau saat terjadi pergeseran warna ekstrem, PSNR dan SSIM justru cenderung turun dan LPIPS bisa naik.

---

## 3. Prediksi Eksperimen Ablation

- **Parameter yang diuji ($\ge 4$ nilai):** Radius *feathering* pada *alpha blending* dengan 5 nilai: `0`, `3`, `7`, `15`, dan `31` piksel (`0` sebagai *baseline* tanpa *feathering*).
- **Prediksi tren metrik:**  
  Pada radius `0` piksel, tepi objek kemungkinan masih terlihat kasar dan transisi warnanya tajam, sehingga nilai PSNR/SSIM cenderung lebih rendah dan SAD/MSE serta LPIPS lebih tinggi. Saat radius naik ke nilai kecil–menengah (`3`–`7` piksel, tergantung resolusi citra), kurva diprediksi berada di titik paling optimal (PSNR/SSIM cenderung naik, SAD/MSE dan LPIPS turun) karena batas objek menjadi lebih halus. Namun, jika radius terlalu besar (`15`–`31` piksel), tepi objek kemungkinan akan terlalu kabur hingga detail halus hilang dan warna *background* merembes ke dalam objek, sehingga PSNR/SSIM cenderung turun kembali dan SAD/MSE serta LPIPS naik lagi.

---
## 4. Perbandingan Hipotesis vs. Hasil Akhir

*(Diisi berdasarkan hasil eksperimen final di `outputs/tables/` dan survei 11 responden di `outputs/tables/user_study.csv`)*

| Aspek Hipotesis | Prediksi Awal | Hasil Aktual | Status (Benar/Sebagian/Salah) & Alasan |
| --- | --- | --- | --- |
| Alpha vs. Poisson | Alpha blending kemungkinan unggul pada objek bertepi halus atau kontras rendah; Poisson blending diprediksi unggul pada objek bertepi tegas dan kontras tinggi, tetapi berpotensi gagal pada kontras rendah. | **Survei 11 responden (55 suara):** Berbasis Alpha meraih **76.4%** (42/55: `Alpha + Lab` 26 [47.3%], `Alpha` 16 [29.1%]) vs. Poisson **23.6%** (13/55: `Poisson + Lab` 8 [14.5%], `Poisson` 5 [9.1%]). Alpha unggul telak pada objek tepi halus (`pair_03_boneka_kursi` 72.7% `Alpha + Lab`; `pair_04_pouch_lantai_gelap` 54.5% `Alpha`) dan kasus kontras tinggi (`pair_05_kahf_gt` 72.7% `Alpha + Lab`, Poisson 0%). `Poisson + Lab` unggul pada `pair_02_papan_dinding` (36.4%) dan seri 3-arah di `pair_01_botol_meja` (27.3%). **Metrik GT (`pair_05_kahf_gt`):** `alpha_feather` (`PSNR 23.00 dB`, `SSIM 0.7671`, `LPIPS 0.2568`) dan `alpha_feather_lab` (`22.97 dB`, `0.7664`, `0.2569`) mengungguli `poisson_normal` (`22.21 dB`, `0.7654`, `0.2664`) dan `poisson_normal_lab` (`22.10 dB`, `0.7649`, `0.2651`). | **Sebagian Benar.** Prediksi keunggulan Alpha pada objek bertepi halus terbukti kuat. Namun, prediksi bahwa Poisson unggul pada kontras tinggi justru berbalik pada `pair_05_kahf_gt`: perbedaan warna batas yang besar (dinding biru vs. tube hijau-putih) memicu *color bleeding* akibat kondisi batas Dirichlet pada Poisson `NORMAL_CLONE`. Poisson justru lebih baik saat warna tepi relatif serasi (`pair_02_papan_dinding` dengan `Poisson + Lab`). |
| Lab Harmonization | Selisih statistik Lab ($\Delta \mu_L, \Delta \mu_a, \Delta \mu_b, \Delta \sigma$) cenderung turun mendekati nol (kecuali ada *clipping*). Visual umumnya makin realistis, namun berisiko ekstrem/terdistorsi jika warna BG terlalu jauh. PSNR/SSIM cenderung naik dan LPIPS turun terhadap *ground truth* selaras (sebaliknya jika terjadi distorsi ekstrem atau dibandingkan ke FG awal). | **Statistik Lab (`local Lab`, `strength=0.65`, `chroma_weight=0.45`):** Jarak `mean_l2` dan `std_l2` turun konsisten di seluruh 5 pasangan (misal `pair_01`: `62.87 → 27.20`; `pair_03`: `54.83 → 25.91`; `pair_05`: `49.76 → 17.88`). **Survei 11 responden:** Metode dengan Lab meraih **61.8%** suara (34/55), menaikkan preferensi Alpha (`16 → 26`) dan Poisson (`5 → 8`), sangat dominan di `pair_03` (72.7%) dan `pair_05` (72.7%); namun pada latar gelap (`pair_04`), `Alpha` tanpa Lab (54.5%) lebih disukai dibanding `Alpha + Lab` (36.4%). **Metrik GT (`pair_05_kahf_gt`):** `alpha_feather_lab` (`PSNR 22.97 dB`, `LPIPS 0.2569`) praktis setara dengan `alpha_feather` (`23.00 dB`, `0.2568`). | **Sebagian Benar.** Penurunan jarak statistik Lab, peningkatan realisme visual pada beda pencahayaan, dan risiko pergeseran warna terlalu gelap pada latar ekstrem (`pair_04`) terbukti sesuai prediksi. Jarak Lab tidak turun hingga nol karena *strength* sengaja diredam ke `0.65` (uji awal `1.0` memang memicu distorsi warna ekstrem seperti diprediksi). Pada GT `pair_05`, PSNR/SSIM tidak naik signifikan karena sensitif terhadap selisih luminansi kecil meski persepsi manusia jauh lebih memilih `Alpha + Lab` (8 vs. 3 suara). |
| Ablation Study | Uji radius *feathering* (`0`, `3`, `7`, `15`, `31` px). Titik optimal diprediksi di nilai kecil–menengah (`3`–`7` px) dengan PSNR/SSIM naik serta SAD/MSE dan LPIPS turun. Di `0` px tepi terlalu tajam/kasar, sedangkan di `15`–`31` px tepi terlalu kabur sehingga metrik cenderung memburuk kembali. | **Ablation `feather_radius` (`0, 1, 3, 7, 15` px pada `pair_03_boneka_kursi`):** Gradien rata-rata tepi (`boundary_grad_mean`) turun monoton dari `66.05` (`r=0`) → `63.22` (`r=1`) → `58.96` (`r=3`) → `51.76` (`r=7`) → `44.18` (`r=15`). Secara visual `r=1` px paling bersih, sedangkan `r=7–15` px mulai kabur dan menimbulkan *halo*. **Ablation tambahan:** `harmonize_strength` (`0.0–1.0`) menurunkan `mean_l2` monoton (`54.83 → 15.53`); `matting_epsilon` (`1e-7` s/d `1e-1` pada GT alpha `200×200`) menaikkan error monoton (`SAD 194.94 → 584.92`, `MSE 0.01496 → 0.05038`). | **Sebagian Benar.** Tren yang diprediksi terbukti: `r=0` paling tajam/kasar dan radius besar (`7–15` px) membuat tepi terlalu kabur hingga latar merembes (*halo*). Perbedaannya, rentang uji final disesuaikan ke `{0, 1, 3, 7, 15}` px dan titik optimal visual bergeser ke radius lebih kecil (`1` px, bukan `3–7` px) karena *alpha matte* dari *closed-form matting* sudah memiliki transisi tepi halus alami. |