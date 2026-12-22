# Hipotesis Eksperimen (Track M — NRP 5054241019)

**Tanggal Penulisan:** *(isi sebelum commit)*  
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

*(Kolom Hasil Aktual dan Status & Alasan diisi setelah eksperimen selesai)*

| Aspek Hipotesis | Prediksi Awal | Hasil Aktual | Status (Benar/Sebagian/Salah) & Alasan |
| --- | --- | --- | --- |
| Alpha vs. Poisson | Alpha blending kemungkinan unggul pada objek bertepi halus atau kontras rendah; Poisson blending diprediksi unggul pada objek bertepi tegas dan kontras tinggi, tetapi berpotensi gagal pada kontras rendah. | ... | ... |
| Lab Harmonization | Selisih statistik Lab ($\Delta \mu_L, \Delta \mu_a, \Delta \mu_b, \Delta \sigma$) cenderung turun mendekati nol (kecuali ada *clipping*). Visual umumnya makin realistis, namun berisiko ekstrem/terdistorsi jika warna BG terlalu jauh. PSNR/SSIM cenderung naik dan LPIPS turun terhadap *ground truth* selaras (sebaliknya jika terjadi distorsi ekstrem atau dibandingkan ke FG awal). | ... | ... |
| Ablation Study | Uji radius *feathering* (`0`, `3`, `7`, `15`, `31` px). Titik optimal diprediksi di nilai kecil–menengah (`3`–`7` px) dengan PSNR/SSIM naik serta SAD/MSE dan LPIPS turun. Di `0` px tepi terlalu tajam/kasar, sedangkan di `15`–`31` px tepi terlalu kabur sehingga metrik cenderung memburuk kembali. | ... | ... |