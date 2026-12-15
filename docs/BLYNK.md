# Blynk Cloud untuk proyek software

Status 15 Desember 2026: token/server dan V0–V14 terverifikasi pada akun pengguna. Satu catatan mentah lokal cocok dengan 14 nilai pada Blynk, termasuk ID, counter, RGB dan waktu. Diameter tidak dikirim karena tidak valid. Pengguna menyatakan widget sudah dibuat; tata letak akhir belum terlihat langsung. Snapshot/retry/lock dan pemulihan status setelah restart juga diuji terisolasi. Uji 15 buah dan gangguan jaringan masih diperlukan.

## Blynk itu apa

Blynk adalah platform software: cloud menerima data, Blynk.Console menyediakan dashboard web, dan Blynk.Apps menyediakan aplikasi pemantauan di HP. Blynk bukan benda fisik yang harus dibeli. Backend Railway mengirim telemetri melalui Device HTTPS API; ESP32 tidak menjadi ketergantungan aplikasi kita.

Blynk tidak menjalankan YOLO. Kamera diakses web Vercel, gambar dianalisis oleh ONNX di Railway, hasil dicatat di PostgreSQL Supabase, lalu ringkasannya dikirim ke Blynk. Web adalah tempat operator bekerja; Blynk tempat memantau. Widget Blynk tidak perlu menyalin riwayat atau kalibrasi web.

## Rencana penyiapan

1. Pengguna masuk/membuat akun Blynk dengan paket gratis yang tersedia.
2. Buat satu template dan satu logical device untuk aplikasi laptop; periksa pilihan koneksi yang tersedia pada console aktual.
3. Buat datastream bertipe sesuai tabel berikut dan dashboard console.
4. Jika memakai aplikasi Blynk di Android, siapkan widget mobile yang tersedia; jangan mengasumsikan desain web otomatis identik pada mobile.
5. Simpan regional server hostname dan device token pada environment backend lokal. Jangan menaruh token di frontend atau meminta pengguna menempelkannya ke chat.
6. Uji telemetri sungguhan dan rekonsiliasi dengan catatan lokal sebelum menandai integrasi selesai.

Tidak ada akun, template, langganan atau publikasi yang dibuat dalam fase dokumentasi.

## Pemetaan virtual pin awal

Virtual pin adalah kanal data software, bukan pin GPIO fisik.

| Pin | Nama | Tipe rencana | Keterangan |
| --- | --- | --- | --- |
| V0 | R | Double | Rata-rata komponen merah kulit valid, 0-255 |
| V1 | G | Double | Rata-rata hijau kulit valid, 0-255 |
| V2 | B | Double | Rata-rata biru kulit valid, 0-255 |
| V3 | Diameter cm | Double | Hanya ukuran valid; grafik estimasi diameter |
| V4 | Kategori terakhir | String | Mentah / Setengah matang / Matang / Tidak terklasifikasi |
| V5 | Counter mentah | Integer | Nilai absolut dari sesi lokal |
| V6 | Counter setengah matang | Integer | Nilai absolut dari sesi lokal |
| V7 | Counter matang | Integer | Nilai absolut dari sesi lokal |
| V8 | Status simulasi | String | Contoh `Simulasi: wadah matang, 150 derajat` |
| V9 | Confidence | Double | Skor model 0-1; bukan akurasi |
| V10 | Counter tolak | Integer | Jumlah keputusan tolak; bukan kelas YOLO keempat |
| V11 | ID event terakhir | String | Untuk mencocokkan aplikasi dan cloud |
| V12 | Status data ukur | String | RGB valid/invalid; diameter valid/tanpa kalibrasi |
| V13 | Waktu pengukuran | String | Waktu catatan terbaru, tampil Asia/Jakarta |
| V14 | Sesi | String | Identitas sesi penghitung |

Sebelum membuat template, verifikasi datastream/widget/kuota pada paket akun. Jika jumlah/fitur kurang, kurangi widget tambahan sambil menjaga data wajib; catat keputusan. Jangan diam-diam membeli paket.

## Data tidak valid dan riwayat

Blynk numeric datastream tidak boleh diisi `0` untuk mengganti nilai `null`. Jika ukuran/RGB invalid, jangan mengirim angka palsu atau menampilkan angka sebelumnya sebagai hasil baru. Dashboard wajib memperlihatkan status validitas dan waktu terakhir yang terkait; bila widget tidak dapat menandai nilai lama, gunakan tampilan teks `Tidak tersedia` dan pisahkan grafik data valid. Perilaku ini harus dibuktikan pada dashboard akun nyata.

Riwayat Blynk merekam telemetri sesuai retensi paket; bukan ledger lengkap proyek. Snapshot terbaru dapat menyatukan beberapa event yang menunggu sinkronisasi. Waktu penerimaan cloud saat reconnect tidak otomatis sama dengan waktu pengukuran asli. PostgreSQL/CSV menyimpan seluruh event cloud dengan waktu aslinya; SQLite untuk mode lokal. Jangan menyebut replay grafik sempurna tanpa implementasi dan verifikasi tambahan.

## Pengiriman yang direncanakan

Backend memakai batch update HTTPS API resmi dan encoding parameter yang benar. Karena token berada pada query API resmi, redaksi penuh query diperlukan pada log/error/trace. Browser hanya berbicara ke API aplikasi kita, bukan langsung ke Blynk dengan token.

Worker mengambil snapshot lokal terbaru setelah commit. Gunakan timeout terbatas, retry bertahap, dan pembatasan laju; jangan mengirim semua frame kamera. Kirim counter absolut. Simpan nomor urut snapshot yang dikonfirmasi dan hindari request paralel yang dapat menimpa data baru dengan data lama. Respons error atau timeout tidak ditampilkan sebagai sinkron berhasil.

Satu request batch tidak menjamin dihitung satu message dalam semua kuota Blynk. Audit penggunaan akun setelah smoke test. Keadaan device `online/offline` Blynk mungkin mengikuti protokol koneksi yang berbeda; verifikasi perilaku HTTPS-only dan gunakan event ID/waktu data sebagai bukti telemetri masuk.

## Paket gratis dan bukti minimum

Halaman pricing yang diperiksa 14 Desember 2026 mencantumkan paket Free dengan 5 device, 1 user, retensi 1 minggu dan batas pesan. Angka/fitur dapat berubah; periksa lagi pada akun saat implementasi. Jangan mengandalkan akses bersama atau ekspor cloud berbayar untuk laporan. Lihat [pricing](https://www.blynk.io/pricing) dan [limits](https://docs.blynk.io/en/blynk.console/limits).

Bukti integrasi: satu hasil nyata dengan event ID, RGB/diameter valid, kategori dan counter yang sama pada aplikasi, PostgreSQL/CSV dan screenshot Blynk. Uji 15 jeruk berurutan, internet putus/pulih, retry timeout, dan pergantian sesi. Screenshot tidak boleh memperlihatkan device token.

Referensi API: [Device HTTPS API](https://docs.blynk.io/en/blynk.cloud/device-https-api), [batch update](https://docs.blynk.io/en/blynk.cloud/device-https-api/update-multiple-datastreams-api), [console web](https://docs.blynk.io/en/blynk.console/console-overview).
