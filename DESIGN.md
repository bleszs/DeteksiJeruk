# Rancangan antarmuka JerukDeteksi

Pembaruan 15 Desember 2026. Pengguna meminta rombak total tampilan web agar lebih matang dan mudah dipakai pada laptop serta HP. Referensi pilihan warna, tipografi, hierarki, pola responsif, dan aksesibilitas: [UI/UX Pro Max](https://uupm.cc/). Ini adalah adaptasi untuk alur kerja proyek, bukan salinan halaman referensi dan tidak menggunakan skill `impeccable`.

## Tugas utama pengguna

1. Masuk dengan kode akses kelompok.
2. Ambil gambar satu jeruk dari kamera HP atau pilih foto.
3. Lihat kategori dan validitas pengukuran. Kalibrasi dibuka bila ingin mengukur diameter.
4. Catat satu hasil; angkat jeruk sebelum buah berikutnya.
5. Periksa ringkasan di web, riwayat/CSV, dan pemantauan Blynk.

Web adalah tempat operator bekerja. Blynk adalah monitor ringkas. Tautan ke Blynk tampil di header, tanpa token pada browser. Informasi “simulasi” dan angka ukuran yang belum tersedia tetap ditulis jelas.

## Hierarki dan perangkat

Layar pertama menampilkan judul, urutan **ambil gambar → periksa hasil → catat**, lalu kamera dan hasil. Pada laptop keduanya berdampingan; pada HP kamera berada di atas hasil agar urutan baca sesuai tugas. Ringkasan tiga kelas berada setelah area kerja, bukan mengambil ruang kamera. Navigasi laptop ada di header horizontal; navigasi HP tetap mudah dijangkau pada bagian bawah. Tombol kamera dan pencatatan berukuran setidaknya 44 px dan punya status nonaktif yang terlihat.

Kalibrasi adalah panel disclosure agar operator pemula tidak harus membaca formulir koordinat sebelum mengaktifkan kamera. Saat tak ada hasil, komponen menampilkan keadaan kosong; saat model/koneksi tidak siap, teks status menjelaskan penyebab. Kategori selalu punya nama, bukan hanya warna. Skor confidence diberi keterangan sebagai skor model, bukan akurasi. Ikon dan warna hanya pendukung teks.

## Sistem visual

Tipografi Manrope lokal dengan fallback sistem; judul besar, label bagian jelas, metadata lebih ringan. Dasar warna kertas hangat `#f6f4ee`, panel `#fffefa`, teks utama `#172b26`, aksi utama `#15372f`, aksi catat `#c76131`. Hijau/kuning/oranye hanya menjadi penanda kategori dengan label. Jarak panel dan batas tipis membantu pemisahan tanpa sidebar gelap yang mendominasi. Tidak ada ketergantungan font/CDN tambahan.

Fokus keyboard memakai outline 3 px yang tampak; kontrol mempertahankan elemen native. Media kamera memakai `object-fit: contain` agar gambar tidak terpotong. Animasi hormati `prefers-reduced-motion`. Teks dan layout diuji pada 320, 390, 768, dan 1440 px. Screenshot browser sintetis hanyalah bukti responsif, bukan bukti kamera Android fisik atau keakuratan model.

Implementasi ada di [index.html](app/static/index.html), [style.css](app/static/style.css), dan [app.js](app/static/app.js). Kriteria operasional tetap mengikuti [PRD.md](PRD.md) dan [TEST_PLAN.md](docs/TEST_PLAN.md).
