# Rancangan antarmuka JerukDeteksi

## Konsol pemindaian

Antarmuka memakai [referensi dashboard visi komputer Figma](https://www.figma.com/resource-library/ai-projects-for-college-students/#8-computer-vision-monitoring-dashboard) untuk menempatkan kamera sebagai area utama. [Koleksi dashboard Figma](https://www.figma.com/templates/dashboard-designs/) memberi referensi hierarki panel dan navigasi. UI/UX Pro Max memberi arah kontras tinggi, grid yang tegas dan breakpoint responsif. Token dan keputusan visual ada di [sistem visual](design-system/jerukdeteksi/MASTER.md).

Navigasi horizontal muncul di atas. Pada laptop, sumber gambar dan pengaturan pemindaian berada di sisi kiri bingkai kamera. Pada HP, bingkai muncul di atas sumber gambar. Hasil pemindaian berada dalam satu pita data di bawahnya. Riwayat, koleksi foto, dan panduan memakai palet dan hierarki yang sama. Dialog masuk bisa dibuka dari header atau dari panel kamera.

Foto awal adalah ilustrasi posisi buah dari [Trac Vu di Unsplash](https://unsplash.com/photos/orange-fruit-on-black-table-YCowzuvCvMM). Saat pengukuran nyata, instruksi memakai alas putih polos. Kamera dan foto pengguna menggunakan `object-fit: contain` agar penanda penggaris mengikuti koordinat gambar.

## Alur operator

1. Aktifkan kamera atau pilih gambar. Tombol **Masuk** membuka dialog kode akses. Kontrol analisis tersedia setelah sesi masuk.
2. Lihat keputusan warna, diameter, kategori ukuran, RGB, dan skor model di bawah kamera.
3. Buka **Atur kalibrasi ukuran** jika perlu menghitung cm. Bekukan gambar, tandai dua garis penggaris, lalu lanjut ke isian jaraknya.
4. Catat satu hasil yang stabil. Angkat buah sebelum pemindaian berikutnya. Periksa sinkronisasi Blynk di riwayat.

Implementasi ada di [index.html](app/static/index.html), [style.css](app/static/style.css), dan [app.js](app/static/app.js). Kriteria operasional mengikuti [PRD.md](PRD.md) dan [rencana uji](docs/TEST_PLAN.md).