# Kamera dan ukuran cm: langkah untuk operator

Gunakan [dashboard JerukDeteksi](https://deteksijeruk-cloud.vercel.app) melalui Chrome atau Edge di HP Android/laptop. Halaman harus beralamat `https://`. Aplikasi Blynk hanya untuk melihat ringkasan hasil; kamera dan kalibrasi berada di dashboard JerukDeteksi.

## Membuka kamera

1. Dari **Ringkasan**, tekan **Mulai deteksi**. Pada halaman **Deteksi**, tekan **Aktifkan kamera**. Saat diminta, pilih **Izinkan kamera**. Jika status di atas gambar berbunyi **Pratinjau saja**, tekan **Masuk untuk deteksi**.
2. Masukkan nilai `JERUK_ACCESS_CODE` dari `.env.cloud` ke kolom **Kode proyek** dan tekan **Masuk**. Minta nilainya kepada pengelola proyek jika file itu ada di laptop kelompok. Gunakan kode lewat dashboard dan jangan bagikan di chat atau screenshot. Sesi cloud berlaku hingga 24 jam pada browser tersebut. Dalam mode laptop, gunakan kode enam digit pada **Hubungkan perangkat**.
3. Bila kamera tidak muncul, baca pesan di bawah tombol kamera. Periksa izin **Kamera** di pengaturan situs, lalu coba lagi. Tutup aplikasi lain yang memakai kamera. Tombol **Pilih foto** dapat dipakai untuk menganalisis gambar yang sudah ada.
4. Tekan **Hentikan kamera** setelah selesai. Meninggalkan tab browser, membuka Riwayat atau Panduan, atau menutup halaman juga menghentikan kamera.

Setelah masuk, kamera mengirim gambar untuk dianalisis secara otomatis. Arahkan kamera ke satu jeruk utuh di tengah bingkai, lalu tahan HP selama beberapa detik. Jika muncul **Jeruk belum terdeteksi**, dekatkan jeruk dan gunakan pencahayaan merata. Jika muncul **Angkat jeruk**, arahkan kamera ke alas kosong beberapa detik sebelum memasukkan jeruk berikutnya. Pada foto unggahan, tekan **Analisis foto** untuk memulai.

## Menghasilkan estimasi diameter

Status **Acuan belum disimpan** berarti server belum memiliki skala penggaris yang dibuat di dashboard. Foto di chat dapat digunakan untuk mengestimasi ukuran buah pada foto tersebut. Kamera langsung membutuhkan acuan dari posisi kameranya sendiri. Deteksi warna tersedia tanpa kalibrasi.

1. Sangga HP agar kamera menghadap lurus ke bawah. Siapkan satu jeruk, alas putih polos, dan cahaya merata. Tandai posisi buah. Ganjal penggaris dengan benda yang stabil hingga tanda pada penggaris kurang lebih setinggi bagian terlebar buah. Jarak penggaris dan bagian terlebar buah ke kamera perlu sedekat mungkin agar skala gambarnya sesuai.
2. Masuk dengan kode akses, lalu buka **Atur kalibrasi ukuran** di bawah nilai diameter. Pakai tombol **Pilih foto jeruk dan penggaris** jika fotonya sudah ada. Untuk kamera langsung, tekan **Aktifkan kamera untuk kalibrasi** dan arahkan kamera ke penggaris.
3. Jika memakai kamera, tekan **Tandai dua garis penggaris** untuk membekukan gambar. Saat memilih foto dari panel, penandaan langsung dimulai. Klik atau sentuh dua garis pada skala sentimeter, misalnya **2 cm** dan **12 cm**. Aplikasi menampilkan penanda **1** dan **2** pada gambar. Jika salah memilih gambar, tekan **Pilih foto jeruk dan penggaris** untuk menggantinya.
4. Setelah kedua tanda dipilih, buka **Isi jarak antara dua tanda**. Untuk 2 cm dan 12 cm, isi `10`. Catatan posisi kamera dan batas kategori ukuran dapat diisi melalui bagian opsional. Koordinat X/Y tersedia untuk pengguna yang sudah mengetahui posisi titik dalam piksel.
5. Periksa pratinjau skala dalam **px/cm**, lalu tekan **Simpan kalibrasi**. Keterangan berubah menjadi **Acuan tersimpan**. Foto unggahan hanya bisa memakai skala yang dibuat pada foto itu. Untuk pengukuran dari kamera, tandai acuan dari tangkapan kamera.
6. Tunggu hasil YOLO yang stabil. Pada HP, tekan **Lihat hasil** saat tautan tersedia. Periksa **Hasil analisis → Estimasi diameter**. Jika hasilnya “Tidak tersedia”, baca petunjuk di area kalibrasi pada panel hasil. Untuk masalah pada batas buah, pastikan seluruh jeruk terlihat, gunakan alas putih polos, dan singkirkan daun atau benda yang menyentuh buah. Bandingkan estimasi yang tersedia dengan penggaris pada jeruk yang sama dan catat selisihnya.
7. Tekan **Catat hasil** satu kali ketika siap. Periksa diameter pada **Riwayat** dan ID pada ekspor CSV. Hanya hasil yang sudah dicatat dikirim ke Blynk. Data lama tanpa kalibrasi tetap menyimpan status tanpa ukuran.
8. Di Blynk Console, buka device **Laptop Kelompok**. Dashboard template harus memiliki widget yang terhubung ke datastream **V3: Diameter valid terakhir**, bertipe **Double**, unit **cm**. Tambahkan widget Label/Value dan pilih V3 bila belum ada. Lihat juga **V12: Validitas data** dan waktu/ID hasil agar angka lama di V3 tidak dianggap ukuran buah terbaru. Nilai V3 tidak diperbarui ketika diameter hasil baru tidak valid; jangan mengisi `0` sebagai pengganti.

Kalibrasi melekat pada kamera dan resolusi gambar. Jika HP, jarak, zoom, orientasi, atau resolusi berubah, ulangi kalibrasi. Untuk pengujian tugas, ukur beberapa jeruk dengan penggaris dan bandingkan hasil cm; jangan mengklaim ketelitian sebelum data uji tersedia.

## Memeriksa skala yang tersimpan

1. Aktifkan kembali kamera pada posisi yang akan dipakai. Tempatkan penggaris setinggi bagian terlebar jeruk, di lokasi buah akan diukur.
2. Di panel **Kalibrasi ukuran**, tekan **Periksa skala dengan penggaris**. Tandai dua garis yang berbeda dari ruas kalibrasi. Contohnya, jika acuan semula 2–12 cm, periksa ruas 3–10 cm.
3. Tekan **Isi jarak antara dua tanda**, lalu isi panjang ruas. Untuk 3–10 cm, isi `7`. Aplikasi menampilkan perkiraan panjang dari skala tersimpan dan selisihnya terhadap acuan. Pemeriksaan ini hanya membaca skala.
4. Tekan **Selesai memeriksa** setelah membaca selisih. Jika selisih mengganggu kebutuhan uji, ulangi kalibrasi dengan **Tandai dua garis penggaris**. Jika hasilnya sesuai kebutuhan, lepaskan penggaris tanpa menggeser HP, nyalakan lagi kamera, dan letakkan satu jeruk pada bidang yang sama. Bandingkan diameter jeruk dengan pengukuran langsung untuk menilai ketelitian.
