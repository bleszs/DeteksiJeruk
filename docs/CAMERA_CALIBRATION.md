# Kamera dan ukuran cm: langkah untuk operator

Gunakan [dashboard JerukDeteksi](https://deteksijeruk-cloud.vercel.app) melalui Chrome atau Edge di HP Android/laptop. Halaman harus beralamat `https://`. Aplikasi Blynk hanya untuk melihat ringkasan hasil; kamera dan kalibrasi berada di dashboard JerukDeteksi.

## Membuka kamera

1. Pada halaman **Pengukuran**, tekan **Aktifkan kamera**. Pratinjau dapat dibuka sebelum memasukkan kode akses. Ketika browser meminta izin, pilih **Izinkan kamera**. Frame belum dikirim untuk analisis sebelum login.
2. Jika gambar muncul, masukkan kode akses kelompok pada **Hubungkan perangkat**, lalu tekan **Hubungkan**. Tombol **Analisis foto** aktif ketika ada gambar dan sesi sudah masuk.
3. Bila kamera tidak muncul, baca pesan di atas panel kamera. Periksa izin **Kamera** untuk situs ini di ikon pengaturan situs pada bilah alamat, lalu muat ulang. Tutup aplikasi lain yang memakai kamera. Coba Chrome/Edge sebagai tab browser biasa, bukan browser kecil di dalam aplikasi lain. Tombol **Pilih foto** dapat dipakai sementara untuk menguji analisis, tetapi itu bukan bukti kamera langsung.
4. Tekan **Hentikan** setelah selesai. Pindah tab atau menutup halaman juga menghentikan track kamera.

## Menghasilkan estimasi diameter

1. Taruh HP pada penyangga dengan posisi tetap. Siapkan satu jeruk, latar polos, dan cahaya merata. Siapkan penggaris atau acuan dengan panjang yang **diketahui**; letakkan di bidang yang sejajar dengan bagian tengah jeruk, bukan jauh di atas/bawahnya.
2. Masuk dengan kode akses. Aktifkan kamera, lalu buka tautan **Atur kalibrasi ukuran** yang berada tepat di bawah nilai diameter.
3. Letakkan acuan pada area gambar. Tekan **Tandai dua titik acuan**; aplikasi membekukan frame. Sentuh/klik dua ujung ruas acuan yang ingin diukur, misalnya tanda 0 cm dan 5 cm pada penggaris. Gunakan titik yang terlihat jelas.
4. Isi **Panjang acuan (cm)** dengan panjang sebenarnya ruas tadi. Nilai `5` yang awalnya tampil di formulir hanya contoh isian; ubah jika ruas yang ditandai berbeda. Isi **Catatan posisi kamera** dan sesuaikan batas ukuran kecil/besar bila kelompok punya batas dari sampel.
5. Tekan **Simpan kalibrasi**. Keterangan berubah menjadi **Acuan tersimpan**. Lepaskan acuan tanpa menggeser HP, lalu tekan **Aktifkan kamera** lagi. Tempatkan satu jeruk pada bidang ukur yang sama.
6. Tunggu hasil YOLO yang stabil. Di **Hasil analisis → Estimasi diameter**, angka seperti `6,42 cm` hanya muncul jika kontur kulit buah dan kalibrasi untuk kamera/resolusi tersebut valid. Nilai ini **estimasi**, bukan pengukuran fisik langsung. Bandingkan dengan penggaris pada jeruk yang sama dan catat selisihnya.
7. Tekan **03 / Catat hasil** satu kali ketika siap. Periksa diameter dan ID pada **Riwayat hasil**. Hanya hasil yang sudah dicatat dikirim ke Blynk. Data lama tanpa kalibrasi tidak berubah menjadi memiliki ukuran.
8. Di Blynk Console, buka device **Laptop Kelompok**. Dashboard template harus memiliki widget yang terhubung ke datastream **V3: Diameter valid terakhir**, bertipe **Double**, unit **cm**. Tambahkan widget Label/Value dan pilih V3 bila belum ada. Lihat juga **V12: Validitas data** dan waktu/ID hasil agar angka lama di V3 tidak dianggap ukuran buah terbaru. Nilai V3 tidak diperbarui ketika diameter hasil baru tidak valid; jangan mengisi `0` sebagai pengganti.

Kalibrasi melekat pada kamera dan resolusi gambar. Jika HP, jarak, zoom, orientasi, atau resolusi berubah, ulangi kalibrasi. Untuk pengujian tugas, ukur beberapa jeruk dengan penggaris dan bandingkan hasil cm; jangan mengklaim ketelitian sebelum data uji tersedia.
