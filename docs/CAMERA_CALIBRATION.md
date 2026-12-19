# Kamera dan ukuran cm: langkah untuk operator

Gunakan [dashboard JerukDeteksi](https://deteksijeruk-cloud.vercel.app) melalui Chrome atau Edge di HP Android/laptop. Halaman harus beralamat `https://`. Aplikasi Blynk hanya untuk melihat ringkasan hasil; kamera dan kalibrasi berada di dashboard JerukDeteksi.

## Membuka kamera

1. Pada halaman **Pengukuran**, tekan **Aktifkan kamera**. Pratinjau dapat dibuka sebelum memasukkan kode akses. Ketika browser meminta izin, pilih **Izinkan kamera**. Frame belum dikirim untuk analisis sebelum login.
2. Jika gambar muncul, masukkan kode akses kelompok pada **Hubungkan perangkat**, lalu tekan **Hubungkan**. Tombol **Analisis foto** aktif ketika ada gambar dan sesi sudah masuk.
3. Bila kamera tidak muncul, baca pesan di atas panel kamera. Periksa izin **Kamera** untuk situs ini di ikon pengaturan situs pada bilah alamat, lalu muat ulang. Tutup aplikasi lain yang memakai kamera. Coba Chrome/Edge sebagai tab browser biasa, bukan browser kecil di dalam aplikasi lain. Tombol **Pilih foto** dapat dipakai sementara untuk menguji analisis, tetapi itu bukan bukti kamera langsung.
4. Tekan **Hentikan** setelah selesai. Pindah tab atau menutup halaman juga menghentikan track kamera.

## Menghasilkan estimasi diameter

1. Sangga HP agar kamera menghadap lurus ke bawah. Siapkan satu jeruk, alas putih polos, dan cahaya merata. Tandai posisi buah. Ganjal penggaris dengan benda yang stabil hingga tanda pada penggaris kurang lebih setinggi bagian terlebar buah. Jarak penggaris dan bagian terlebar buah ke kamera perlu sedekat mungkin agar skala gambarnya sesuai.
2. Masuk dengan kode akses. Aktifkan kamera, lalu buka tautan **Atur kalibrasi ukuran** yang berada tepat di bawah nilai diameter.
3. Letakkan acuan pada area gambar. Tekan **Tandai dua titik acuan** untuk membekukan gambar. Sentuh atau klik dua garis yang terlihat jelas. Ruas yang lebih panjang, misalnya dari tanda 2 cm ke 12 cm, mengurangi pengaruh salah sentuh.
4. Tekan **Isi jarak antara dua tanda**, lalu isi **Jarak dua tanda (cm)**. Untuk 2 cm dan 12 cm, isi `10`. Isi **Catatan posisi kamera**. Jika perlu menyesuaikan kategori ukuran, buka **Koordinat dan batas ukuran**.
5. Tekan **Simpan kalibrasi**. Keterangan berubah menjadi **Acuan tersimpan**. Lepaskan acuan tanpa menggeser HP, lalu tekan **Aktifkan kamera** lagi. Tempatkan satu jeruk pada bidang ukur yang sama.
6. Tunggu hasil YOLO yang stabil. Periksa **Hasil analisis → Estimasi diameter**. Jika hasilnya “Tidak tersedia”, baca pesan di bawah kamera. Untuk masalah pada batas buah, pastikan seluruh jeruk terlihat, gunakan alas putih polos, dan singkirkan daun atau benda yang menyentuh buah. Bandingkan estimasi yang tersedia dengan penggaris pada jeruk yang sama dan catat selisihnya.
7. Tekan **03 / Catat hasil** satu kali ketika siap. Periksa diameter dan ID pada **Riwayat hasil**. Hanya hasil yang sudah dicatat dikirim ke Blynk. Data lama tanpa kalibrasi tidak berubah menjadi memiliki ukuran.
8. Di Blynk Console, buka device **Laptop Kelompok**. Dashboard template harus memiliki widget yang terhubung ke datastream **V3: Diameter valid terakhir**, bertipe **Double**, unit **cm**. Tambahkan widget Label/Value dan pilih V3 bila belum ada. Lihat juga **V12: Validitas data** dan waktu/ID hasil agar angka lama di V3 tidak dianggap ukuran buah terbaru. Nilai V3 tidak diperbarui ketika diameter hasil baru tidak valid; jangan mengisi `0` sebagai pengganti.

Kalibrasi melekat pada kamera dan resolusi gambar. Jika HP, jarak, zoom, orientasi, atau resolusi berubah, ulangi kalibrasi. Untuk pengujian tugas, ukur beberapa jeruk dengan penggaris dan bandingkan hasil cm; jangan mengklaim ketelitian sebelum data uji tersedia.
