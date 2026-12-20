# Rancangan antarmuka JerukDeteksi

## Ringkasan sortir

Ringkasan menjadi halaman pembuka. Warna krem dan bayangan halus mengikuti referensi pengguna, dengan aksen hijau kebiruan untuk grafik dan jingga untuk aksi **Mulai deteksi**. Kartu jumlah, grafik harian, komposisi, dan detail catatan terakhir memakai hasil tersimpan. Pada laptop, tombol di samping logo mengubah menu kiri menjadi deretan ikon dan menyimpan pilihan pada browser. Pada ponsel, kartu jumlah menjadi dua kolom, panel grafik ditumpuk secara vertikal, dan navigasi berada di bawah.

Logo dan ikon tab memakai gambar tangerine karya OpenMoji. PNG dari katalog EmojiTerra disimpan dengan nama lokal baru. [OpenMoji](https://github.com/hfg-gmuend/openmoji) · [Lisensi CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · [Sumber PNG](https://emojiterra.com/tangerine/)

Grafik memakai tanggal WIB dan dapat diganti antara 7 dan 30 hari. Angka yang sama tersedia sebagai tabel. Untuk membatasi waktu muat, grafik membaca maksimal 200 hasil terakhir dan memperlihatkan catatan jika riwayat dipotong. Kartu jumlah dan komposisi mengambil jumlah seluruh hasil dari server. Angka muncul setelah masuk. Diameter hanya ditampilkan jika tersedia pada catatan terakhir.

## Stasiun sortir

Antarmuka mengikuti rekomendasi UI/UX Pro Max untuk dashboard operasional, status tindakan, pemulihan kesalahan, dan fokus keyboard. Permukaan putih, latar abu-abu terang, dan aksen jingga membedakan area kerja dan tindakan utama. Token dan aturan penggunaan ada di [sistem visual](design-system/jerukdeteksi/MASTER.md).

Pada laptop, rel navigasi ada di kiri dan kamera berdampingan dengan hasil. Pada HP, navigasi ada di bawah dan kamera muncul lebih dulu di halaman Deteksi. Foto satu jeruk di panel kamera menunjukkan posisi buah sebelum operator membuka kamera. Aset ini adalah foto ilustrasi dari [Maria Victoria Portelles di Pexels](https://www.pexels.com/photo/orange-fruit-54369/).

## Alur operator

1. Buka kamera atau pilih foto melalui tombol di atas pratinjau. Jika belum masuk, status **Pratinjau saja** dan tombol **Masuk untuk deteksi** berada di atas gambar. Kesalahan izin, berkas, dan kode muncul di dekat kontrol masing-masing.
2. Kamera menganalisis otomatis setelah sesi aktif. Bingkai deteksi mengikuti area gambar, termasuk video potret. Status di atas gambar membantu memperbaiki penempatan buah saat deteksi berlangsung. Untuk foto, tekan **Analisis foto**. Kategori warna, diameter, dan status kestabilan tampil dahulu. Skor dan RGB tersedia di **Detail deteksi**. **Lihat hasil** mengarahkan fokus ke panel hasil pada HP.
3. **Atur kalibrasi ukuran** membuka panel acuan. Status **Acuan belum disimpan** muncul pada sesi yang belum punya profil. Tombol di panel dapat mengaktifkan kamera. Saat menandai, pratinjau menyebutkan titik berikutnya dan menyediakan aksi batal. **Isi jarak antara dua tanda** memfokuskan isian cm. Koordinat keyboard dan ambang ukuran ada pada bagian lanjutan.
4. Tekan **Catat hasil** ketika hasil siap. Konfirmasi atau kesalahan tampil di panel hasil. Jika respons terputus, percobaan ulang memakai ID pencatatan yang sama. Riwayat menyediakan ekspor CSV dan status Blynk.

Ukuran tampilan mengikuti konteks perangkat. Video menggunakan `object-fit: contain` agar batas gambar kamera dan koordinat pengukuran konsisten. Status diberi label teks, navigasi dan form dapat dioperasikan dengan keyboard, dan transisi menghormati preferensi gerakan berkurang.

Implementasi ada di [index.html](app/static/index.html), [style.css](app/static/style.css), dan [app.js](app/static/app.js). Kriteria operasional mengikuti [PRD.md](PRD.md) dan [rencana uji](docs/TEST_PLAN.md).
