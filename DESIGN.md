# Rancangan antarmuka JerukDeteksi

## Stasiun sortir

Redesain ini mengikuti rekomendasi sistem visual dan pedoman interaksi dari skill **UI/UX Pro Max**. Minimalisme Swiss diterapkan melalui judul yang jelas, grid yang teratur, dan angka berhuruf monospace. Nuansa putih hangat, aksen jingga, dan hijau gelap mengikuti konteks JerukDeteksi. Token dan aturan penggunaan ada di [sistem visual](design-system/jerukdeteksi/MASTER.md).

Pada laptop, rel navigasi ada di kiri dan kamera berdampingan dengan hasil. Pada HP, navigasi ada di bawah dan kamera muncul lebih dulu. Ringkasan sortir menggunakan data sesi setelah masuk. Foto satu jeruk di panel kamera menunjukkan posisi buah sebelum operator membuka kamera. Aset ini adalah foto ilustrasi dari [Maria Victoria Portelles di Pexels](https://www.pexels.com/photo/orange-fruit-54369/).

## Alur operator

1. Buka pratinjau kamera atau pilih satu foto. Masukkan kode kelompok untuk memulai analisis dan menyimpan hasil.
2. Pantau kategori warna, diameter, dan status kestabilan. Saat hasil siap di HP, tautan **Lihat hasil** membawa pengguna ke panel pencatatan.
3. Untuk diameter cm, buka **Atur kalibrasi ukuran**. Tombol penanda membekukan gambar dan memindahkan layar ke dua titik acuan. Setelah menandai keduanya, **Isi jarak antara dua tanda** memfokuskan isian cm. Koordinat keyboard dan ambang ukuran ada pada panel lanjutan.
4. Catat hasil stabil sekali. Angkat jeruk sebelum buah berikutnya. Riwayat menyediakan ekspor CSV dan status Blynk.

Ukuran tampilan mengikuti konteks perangkat. Video menggunakan `object-fit: contain` agar batas gambar kamera dan koordinat pengukuran konsisten. Status diberi label teks, navigasi dan form dapat dioperasikan dengan keyboard, dan transisi menghormati preferensi gerakan berkurang.

Implementasi ada di [index.html](app/static/index.html), [style.css](app/static/style.css), dan [app.js](app/static/app.js). Kriteria operasional mengikuti [PRD.md](PRD.md) dan [rencana uji](docs/TEST_PLAN.md).