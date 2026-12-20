# Roadmap dan status kerja

Pembaruan 15 Desember 2026. Tenggat disebut dekat; tanggal pastinya belum diberikan.

## Perbaikan deteksi kamera setelah demo 20 Desember

- [x] Tinjau video pembanding 43,6 detik dan tiga tangkapan layar operator. Video memperlihatkan label langsung di kotak, serta beberapa deteksi keliru pada wajah dan HP. JerukDeteksi menampilkan perkiraan sejak frame pertama dan menyediakan pencatatan setelah pemeriksaan kestabilan.
- [x] Ekspor ulang bobot YOLO11n laptop pada input 384 px. Parity ONNX/PyTorch lulus pada 94 foto. Uji API pada 94 foto sumber menghasilkan 92 prediksi sesuai label dan 2 kasus beberapa objek pada masing-masing ukuran 416 dan 384 px. Lima cuplikan tanpa jeruk dari video pembanding tidak memunculkan deteksi pada uji lokal.
- [x] Pada kamera, hasil YOLO matang dengan sampel kulit dominan kuning dapat menjadi setengah matang. Kategori asal dan skor YOLO dicatat pada payload jika pemeriksaan warna mengubah kelas. Untuk satu kandidat berskor rendah, percobaan ulang dengan bayangan yang lebih terang hanya diterima jika kelas YOLO dan lokasi kandidat cocok. RGB dan diameter tetap dihitung dari frame asli.
- [x] Pada tiga tangkapan layar yang diputar ulang, Chrome lokal pada lebar 1440 dan 390 px menampilkan setengah matang, matang, dan mentah. Label pertama muncul 0,25–0,54 detik setelah klik kamera, dan pencatatan siap 1,09–2,01 detik setelah klik. Hasil ini berasal dari kamera sintetis pada laptop. Uji tidak menulis ke ledger produksi atau Blynk.
- [ ] Uji ulang pada kamera fisik dan pencahayaan lain. Pengukuran latensi hosting dan validasi warna pada buah baru masih diperlukan.

## Penandaan penggaris bertahap

- [x] Panel memilih foto yang sudah ada, menampilkan progres 0/2 sampai 2/2, dan membuka form cm setelah dua titik ditandai. Koordinat keyboard dan batas ukuran tersedia secara opsional.
- [x] Uji browser terisolasi mencakup titik pada gambar, koordinat, foto unggahan, penyimpanan, analisis setelah kalibrasi, dan pemeriksaan skala. Tampilan utama juga lulus pada enam ukuran layar. Build web dan dua tes proxy lulus.

## Menu samping, logo jeruk, dan status acuan

- [x] Tambahkan tombol ciutkan/buka menu laptop dengan pilihan tersimpan di browser. Ikon tetap dapat digunakan saat menu ringkas. Ganti logo dan ikon tab dengan gambar OpenMoji berlisensi CC BY-SA 4.0.
- [x] Pemeriksaan server menunjukkan profil kamera belum ada. Panel membedakan sesi belum masuk, acuan belum disimpan, dan acuan berbeda. Tombol kamera tersedia dari panel setelah masuk.
- [x] Build web dan dua tes proxy lulus. Chrome pada enam ukuran memeriksa navigasi, logo, menu saat dimuat ulang, dan akses kamera dari panel. Alur simpan dan periksa acuan lulus dengan kamera sintetis dan API uji terisolasi.

## Ringkasan analitik web (D019)

- [x] Halaman awal menampilkan total, tiga kelas warna, komposisi termasuk penolakan, aktivitas 7/30 hari dalam WIB, dan detail hasil terakhir. Tombol **Mulai deteksi** membuka halaman kamera.
- [x] Chrome lulus di enam ukuran layar antara 320 dan 1440 px, termasuk lanskap. Uji terisolasi mencakup login, penggantian periode, jumlah harian, kamera sintetis, riwayat, dan pemulihan setelah koneksi putus. Build web dan dua tes proxy lulus.

## Status deteksi langsung setelah laporan dari HP

- [x] Model ONNX publik siap, akses tanpa sesi dibatasi, dan kode dari konfigurasi proyek diterima. Inferensi ONNX terhadap foto uji di database lokal terisolasi stabil dalam tiga frame; tidak membuat catatan produksi.
- [x] Tampilkan **Pratinjau saja** dan tombol **Masuk untuk deteksi** di atas gambar. Setelah masuk, tampilkan kategori, kondisi penempatan, dan arahan mengosongkan area ukur. Bingkai mengikuti letak gambar pada orientasi potret.
- [x] Uji Chrome terisolasi untuk sambungan ulang saat awal gagal, pratinjau, deteksi setelah masuk, beberapa kondisi hasil, sesi kedaluwarsa, dan kalibrasi. Dua tes proxy lulus.
- [ ] Pengguna mengulang deteksi jeruk fisik di HP setelah masuk dan memeriksa status di atas pratinjau.

## Perbaikan alur operator (D017)

- [x] Tempatkan tombol sumber sebelum pratinjau. Beri pesan izin kamera, kode akses, dan percobaan ulang pencatatan dekat kontrol terkait. Tampilkan kategori dan diameter sebelum detail RGB dan skor.
- [x] Uji Chrome di tujuh ukuran dari 320 sampai 1440 px, termasuk lanskap 844 × 390 px. Uji kegagalan izin, foto, fokus setelah login, dan percobaan ulang catatan dengan ID yang sama pada API uji. Alur kamera sintetis dan kalibrasi dua titik lulus di viewport HP.
- [x] 35 tes Python dan 2 tes proxy lulus. Referensi elemen, tautan panduan, dan enam pasangan kontras diperiksa.
- [x] Vercel READY dan Railway commit `d6d5ee4` SUCCESS. Dashboard publik menampilkan model ONNX siap. Chrome pada 1440 dan 390 px menggunakan kamera sintetis untuk memeriksa pratinjau, arah fokus ke kode akses, penghentian kamera saat membuka Panduan, dan fokus panel kalibrasi. Uji publik tidak menulis data.
- [ ] Evaluasi alur dengan operator pemula pada HP fisik dan ukur diameter jeruk terhadap penggaris.

## Pemeriksaan skala kalibrasi

- [x] Periksa notebook YOLOv8n pembanding. Notebook bisa mengonversi piksel ke cm dengan `px_per_cm`, tetapi tidak mengisi nilainya dalam eksperimen. JerukDeteksi menghitung skala dari panjang penggaris dan dua titik yang dipilih.
- [x] Tampilkan pratinjau dan status kecocokan skala. Operator bisa memeriksa ruas penggaris lain untuk melihat selisih tanpa mengubah skala tersimpan. Lihat [panduan kalibrasi](CAMERA_CALIBRATION.md).
- [x] Tolak acuan yang melebihi gambar. Cegah pencatatan diameter hasil lama setelah kalibrasi diganti atau dihapus, dan pertahankan hasil yang sudah dicatat saat request diulang.
- [x] 35 tes Python dan dua tes proxy lulus. Uji browser terisolasi memeriksa pratinjau, pengukuran ruas penggaris kedua melalui kamera sintetis, dan status saat sumber gambar berubah.
- [x] Vercel READY dan Railway commit `57945dd` SUCCESS. API publik mengembalikan HTTP 200 dengan YOLO11n ONNX siap. Panel kalibrasi versi baru terbuka di Chrome pada 1440 dan 390 px. Pemeriksaan publik tidak menambahkan hasil ke ledger.
- [ ] Uji ulang dengan kamera HP dan jeruk fisik. Bandingkan ukuran aplikasi dengan penggaris dan catat selisih serta pembacaan yang tidak tersedia.

## Pemulihan stasiun sortir terang (D016)

- [x] Pulihkan antarmuka dan aset D014 dari commit `7b60e36` sesuai pilihan pengguna.
- [x] Vercel READY dan Railway commit `ad2a849` SUCCESS. Uji Chrome pada domain publik di 1440 dan 390 px lulus untuk tampilan terang, pratinjau kamera sintetis, login, navigasi, dan pembukaan panel kalibrasi. Pengujian publik tidak menyimpan hasil pemindaian.

## Konsol pemindaian gelap (D015, arsip)

- [x] Terapkan struktur konsol baru dari referensi Figma dan UI/UX Pro Max. Kamera dan sumber gambar berada dalam satu konsol. Hasil menjadi pita data di bawah. Navigasi ada di atas dan login memakai dialog.
- [x] Uji tujuh ukuran Chrome dari 320 hingga 1440 px, termasuk 844 × 390 px. Pada lingkungan terisolasi, uji pratinjau kamera, dialog login dan Escape, analisis, pengisian dan simpan kalibrasi, serta perpindahan tab.
- [x] Vercel READY dan Railway commit `a82e69f` SUCCESS. Di domain publik, Chrome lulus uji pratinjau kamera sintetis dan penghentian, dialog dan login, navigasi, serta panel kalibrasi pada 1440 dan 390 px. Pemeriksaan publik membaca satu catatan lama tanpa menambah hasil.
- [ ] Uji kamera dan ketelitian ukuran pada Android fisik dengan jeruk nyata.

## Redesain stasiun sortir (D014)

- [x] Terapkan sistem visual UI/UX Pro Max pada pengukuran, koleksi foto, riwayat, dan panduan. Foto contoh penempatan tampil sebelum kamera aktif.
- [x] Permudah perpindahan antara kamera, hasil di HP, dan form kalibrasi. Isian jarak cm terbuka langsung setelah pengguna menandai dua titik.
- [x] Uji browser Chrome lokal pada lebar 320, 390, 768, 844 (lanskap), dan 1440 piksel. Uji kamera sintetis, login, analisis, dan simpan kalibrasi memakai API uji terisolasi. Tiga puluh tes Python lokal dan dua tes proxy lulus.
- [x] Publikasi Vercel READY dan Railway commit `7b60e36` SUCCESS. Uji Chrome pada alamat publik lulus pada 1440 dan 390 px untuk login, buka dan hentikan kamera sintetis, panel kalibrasi, serta navigasi. Pengujian publik hanya membaca riwayat setelah login. Jumlah catatan tetap satu.
- [x] Pulihkan akses saat DNS Windows gagal pada domain JerukDeteksi dan domain lain. DNS publik masih mengembalikan alamat JerukDeteksi dan endpoint Vercel merespons HTTP 200. Setelah menyambungkan ulang Cloudflare WARP dan membersihkan cache DNS, DNS Windows kembali berfungsi. Chrome membuka dashboard dan menampilkan model siap.
- [ ] Uji kegunaan redesain bersama operator di HP fisik dan ukur diameter terhadap penggaris.

## Kamera dan ukuran cm setelah laporan pengguna

- [x] Temukan penyebab tombol kamera tidak dapat ditekan sebelum login: kontrol sebelumnya mensyaratkan sesi, padahal pratinjau kamera berjalan lokal di browser. Tombol kamera kini aktif tanpa sesi; analisis dan pencatatan tetap memerlukan kode akses.
- [x] Tambahkan pesan izin/kamera yang lebih spesifik, penjelasan di dekat tombol analisis, dan tautan langsung ke panel kalibrasi dari nilai diameter.
- [x] Publikasikan deployment Vercel `dpl_5GKJGwv2KXzfNmZAMN5SGjwpBTuB` READY. Uji kamera sintetis pada browser publik 1440/390 px lulus mulai/henti/tautan kalibrasi tanpa POST atau error JavaScript. Uji login/riwayat/Blynk publik tetap lulus; ledger masih satu catatan.
- [x] Verifikasi jalur software: diameter tanpa kalibrasi tetap `null`, diameter valid masuk Blynk V3, V0–V14 terbaca melalui API Blynk. Panduan operator ada di [CAMERA_CALIBRATION.md](CAMERA_CALIBRATION.md).
- [x] Pengguna mengonfirmasi pratinjau kamera muncul pada HP Android fisik dan laptop setelah memuat ulang dashboard Vercel. Penghentian track pada perangkat fisik masih menunggu konfirmasi terpisah.
- [ ] Lakukan kalibrasi dengan penggaris, simpan hasil jeruk baru, lalu cocokkan diameter/ID/waktu di web dan Blynk V3/V12. Catatan lama tidak memiliki diameter dan tidak berubah otomatis.

## Rombak antarmuka operator (D013)

- [x] Ganti sidebar lama dengan navigasi horizontal laptop dan navigasi bawah HP; susun layar sesuai urutan kamera → hasil → catat, dengan ringkasan setelah area kerja.
- [x] Perbarui hierarki teks, tombol, status kosong, warna, tautan pemantauan Blynk, dan dokumentasi desain dari prinsip uupm.cc tanpa skill `impeccable`.
- [x] Uji build dan browser lokal pada 320/390/768/1440 px: tidak ada overflow atau error JavaScript pada keadaan awal dan sesi uji sintetis.
- [x] Publikasikan ulang Vercel: deployment READY pada domain produksi. Uji browser publik desktop/mobile lulus login, navigasi, riwayat dan status Blynk; tidak ada event sortir baru.
- [ ] Uji kegunaan dan kamera pada HP Android fisik bersama operator; screenshot viewport Chromium hanya pemeriksaan tata letak.

## Audit alur web dan Blynk

- [x] Pengguna memutuskan mempertahankan keduanya: web Vercel untuk operasi kamera/YOLO/kalibrasi/riwayat, Blynk untuk ringkasan pemantauan (D012).
- [x] Satu hasil lama sudah tercatat di ledger dan nilai Blynk cocok; dashboard cloud publik dan inferensi ONNX dasar berfungsi.
- [ ] Periksa langsung susunan widget device Blynk yang final dan bandingkan nilai/ID/waktu dari hasil buah baru pada web dan Blynk.
- [ ] Uji penghentian track kamera Android dan analisis satu jeruk fisik setelah pratinjau HTTPS berhasil.
- [ ] Kalibrasi ukuran dengan acuan dan penggaris pada setup kamera tetap; nilai diameter tanpa kalibrasi tetap kosong.
- [ ] Uji 15 buah berurutan, putus koneksi/pulih dan 30 buah baru; hasil sumber 94 gambar tidak mengganti bukti fisik.
- [x] Koreksi NMS ONNX dari 0,7 menjadi 0,5 sesuai default Ultralytics. Perbandingan ulang model Colab 94/94 dan baseline laptop 94/94 lulus; laporan asli satu perbedaan tetap disimpan.
- [ ] Bandingkan model Colab dan baseline pada jeruk fisik sebelum memilih deployment. Keputusan aplikasi pada 94 gambar sumber: Colab 87 benar, laptop 93 benar; model aktif tetap baseline laptop.
- [ ] Ukur RAM hosting dan latensi berulang; cek anggaran layanan berdasarkan penggunaan nyata.
- [ ] Ulangi test integrasi Supabase pada schema acak ketika koneksi stabil. Audit ini: 24 test lokal lulus; test database nyata gagal membuka schema pada run penuh dan pengulangan tertahan, walaupun koneksi SELECT 1 berhasil. Schema uji dari run yang dihentikan sudah dibersihkan. Hasil sebelumnya 25 test lulus tetap bukti historis, bukan hasil run terbaru.

## Target migrasi cloud (permintaan terbaru pengguna)

- [x] Catat D010 dan perbarui lingkup: Colab, ONNX, Supabase, Render, Vercel dan Blynk.
- [x] Ekspor dan bandingkan ONNX pada 94 gambar; tidak ada perbedaan di luar toleransi.
- [x] Runtime cloud tanpa PyTorch/Ultralytics terpasang dan inferensi berjalan.
- [x] Notebook Colab dan paket input terkurasi tersedia; pengguna mulai menjalankan.
- [x] Supabase PostgreSQL nyata: private schema/RLS, transaksi/idempotensi/state/lease diuji.
- [x] Satu catatan lama dipindah dengan ID dan acknowledgement sama.
- [x] Bucket Storage privat diuji upload/read/anon-denial serta cleanup.
- [x] Dashboard/proxy Vercel dan konfigurasi Render disiapkan; 25 test Python dan 2 test Node lulus.
- [x] Login/dashboard cloud 1440/390 px diperiksa pada preview lokal memakai backend ONNX dan database Supabase nyata.
- [x] Terima ZIP training/evaluasi Colab dan verifikasi checksum/asal/kelas serta parity setelah koreksi NMS; deployment model Colab menunggu pembandingan jeruk fisik.
- [x] Publikasikan paket bersih ke repo GitHub bleszs/DeteksiJeruk.
- [x] Render API Free ditolak HTTP 402; Railway dipilih pengguna sebagai alternatif.
- [x] Railway SUCCESS + Vercel READY; uji health/login/riwayat/CSV/inferensi publik tanpa server lokal.
- [x] Perbaiki instalasi Colab Python 3.13: ONNX 1.19.1; pengguna mengonfirmasi instalasi berhasil dan GPU terdeteksi.
- [x] Verifikasi hasil training/evaluasi/ekspor dari run Colab nyata secara lokal; parity asli gagal satu gambar karena NMS tidak sesuai, laporan ulang lulus 94/94.
- [ ] Uji restart deployment serta RAM hosting dan latensi berulang.
- [ ] Uji kamera Android, ukuran dan rangkaian buah sesuai tugas.

Rincian: [CLOUD_DEPLOY.md](CLOUD_DEPLOY.md), [CLOUD_STATUS.md](CLOUD_STATUS.md). Milestone laptop di bawah adalah baseline/cadangan, bukan target deployment utama yang terbaru.

## M0: Fondasi — selesai

- [x] Baca dokumen soal dan 14 slide, catat persetujuan YOLO yang dilaporkan pengguna.
- [x] Kunci full software, tiga ID kelas, YOLO11n, laptop, Android, SQLite dan Blynk.
- [x] Buat PRD, aturan agen, arsitektur, keputusan, sumber dan rencana uji.

## M1: Aplikasi — kode dan browser terverifikasi, HP menunggu

- [x] FastAPI/web, pairing, kamera, unggah, koleksi foto dan lifecycle.
- [x] Browser desktop/mobile, akses keyboard dan responsif diperiksa dengan model siap.
- [x] HTTPS dan CA lokal dibuat serta diverifikasi dari laptop.
- [ ] Pasang CA publik pada HP target dan buktikan kamera Android fisik.

## M2: Dataset dan baseline — selesai untuk test sumber

- [x] Unduh ekspor resmi 1.458 gambar, lisensi/checksum dicatat.
- [x] Audit anotasi, remap dan kurasi warna jelas; baseline 886 gambar.
- [x] Kelompokkan kemiripan/flip, tidak ada kelompok/exact hash melintasi split final.
- [x] Training CUDA 30 epoch dan simpan checkpoint/metadata/hash.
- [x] Evaluasi 94 gambar sumber: 93 benar, 1 tolak; laporan aktual tersedia.
- [x] Muat model di runtime CPU dan uji API tanpa mengubah ledger.
- [ ] Evaluasi pada jeruk kelompok/Android dan identifikasi perbedaan domain.

Kurasi meninjau contact sheet dan grup ambigu, bukan audit ahli setiap buah. Identitas buah fisik sumber tidak diketahui; test sumber dapat optimistis.

## M3: Pengukuran dan pencatatan — kode teruji, ketelitian menunggu

- [x] RGB dari kulit; kontur diameter terpisah; null bila pengukuran tidak valid.
- [x] Beri ruang di luar kotak YOLO dan tolak pengukuran saat kontur terpotong, menyatu dengan latar, atau bentuknya meragukan. Uji regresi JPEG sintetis mencakup kotak terlalu sempit, jeruk lonjong, latar cokelat, latar persegi hijau, buah terpotong, dan daun menempel.
- [x] Panduan kalibrasi menjelaskan alas putih, tinggi penggaris dan cara mengisi jarak antara dua tanda. Form meminta panjang yang ditandai secara eksplisit.
- [x] Publikasi terverifikasi pada 19 Desember 2026. Railway `8b1c022` SUCCESS, Vercel READY, health HTTP 200 dengan model siap, dan panel kalibrasi publik lulus di Chrome pada 1440 dan 390 px. Sebelum publikasi, 32 tes Python dan 2 tes proxy lulus.
- Pemeriksaan tambahan pada 94 foto sumber dengan kotak dari anotasi menghasilkan 0 kontur yang lolos pemeriksaan baru. Foto sumber didominasi latar kebun. Pemeriksaan tersebut mengukur ketersediaan kontur saja karena foto sumber tidak punya skala cm. Verifikasi kondisi meja dengan jeruk fisik tetap diperlukan.
- [x] Gate stabil, penolakan confidence, transaksi unik/idempoten dan menunggu pengangkatan persisten.
- [x] Simulasi wadah dan CSV.
- [ ] Kalibrasi pada setup tetap, 9 uji warna dan 9 uji ukuran terhadap penggaris.

## M4: Blynk — satu hasil cocok, integrasi 15 buah menunggu

- [x] Pengguna membuat template JerukDeteksi, V0–V14, device Laptop Kelompok dan menyimpan token lokal.
- [x] API baca memverifikasi token/server dan semua pin; saluran teks kosong sebelum nilai pertama diterima.
- [x] Retry, snapshot konsisten, counter absolut dan lock worker diuji terisolasi.
- [x] Panduan pemula memuat langkah rinci menambahkan Label dan melihat dashboard device.
- [x] Pengguna menyatakan widget sudah dibuat; susunan akhir belum terlihat langsung oleh agen.
- [x] Cocokkan satu catatan mentah dengan Blynk: 14 nilai sesuai, termasuk ID/counter/RGB/waktu/validitas; diameter memang tidak tersedia.
- [x] Perbaiki status menunggu yang keliru setelah restart; 23 test software lulus.
- [ ] Buktikan konsistensi 15 buah pada aplikasi/CSV/Blynk.
- [ ] Uji internet putus/reconnect dan putus HP–laptop secara terpisah.

## M5: Pengumpulan — draf tersedia, bukti fisik menunggu

- [x] Draf laporan BAB 1–6, rancangan presentasi/demo dan evaluator hasil fisik tersedia.
- [ ] Evaluasi 30 buah baru, 10 per kelas; penolakan tetap masuk penyebut akurasi.
- [ ] Hitung confusion matrix, error ukuran, latensi dan analisis kegagalan.
- [ ] Lengkapi identitas, kontribusi nyata, screenshot, PDF/presentasi dan video dari bukti aktual.
- [ ] Uji paket pada laptop anggota kelompok.

## Prioritas berikutnya

Publikasi Railway/Vercel sudah diuji. Instalasi Colab dan GPU dikonfirmasi berhasil oleh pengguna setelah ONNX diperbarui untuk Python 3.13; tunggu hasil run untuk verifikasi model. ZIP input tidak dibuat ulang agar hash pada notebook yang sedang dijalankan tetap cocok. Panduan lanjutan ada di [COLAB.md](COLAB.md). Berikutnya buktikan kamera Android dan kalibrasi pada domain cloud. Versi laptop/SQLite tetap cadangan. Tidak ada catatan percobaan yang ditambahkan ke ledger produksi selama migrasi; satu catatan lama dipertahankan. Lanjutkan 9 uji warna, 9 uji ukuran, 15 buah integrasi dan 30 buah evaluasi. Bukti rinci ada di [CLOUD_STATUS.md](CLOUD_STATUS.md).
