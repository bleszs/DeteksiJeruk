# Bukti migrasi cloud — 15 Desember 2026

| Bagian | Bukti aktual | Status |
| --- | --- | --- |
| YOLO11n ONNX | Ekspor FP32 statis 416/opset 17, hash dan nama kelas diperiksa | Selesai |
| Parity ekspor | 94 gambar; kelas/jumlah sama, selisih skor <0,001 dan IoU kotak >0,99 terhadap PyTorch dengan letterbox sama | Lulus |
| Evaluasi ONNX sumber | 93/94 benar, satu tolak; bukan akurasi Android | Terukur |
| Runtime ringan | Tidak menginstal PyTorch/Ultralytics; sekitar 122,4 MiB peak working set untuk model pada Windows lokal | Terukur lokal, belum Railway |
| Supabase database | Schema privat, RLS, login, event unik, retry idempoten, riwayat/CSV, gate setelah restart dan advisory lock diuji | Lulus pada schema uji terpisah |
| Migrasi ledger | Satu catatan lama dipindah; ID/sesi/acknowledgement tetap, tidak menciptakan hasil buah baru | Selesai |
| Supabase Storage | Bucket privat; unggah/baca sesuai byte, akses publik ditolak, objek sementara dibersihkan | Lulus |
| Proxy Vercel | Cookie diteruskan, body multipart dipertahankan, secret palsu diganti dan ukuran dibatasi | 2 test Node lulus |
| Dashboard cloud | Login, cookie satu origin, count, riwayat dan panduan cloud pada 1440/390 px | Lulus pada URL Vercel publik + backend Railway/Supabase, server lokal dihentikan |
| Tes Python | 25 test termasuk integrasi PostgreSQL nyata; hasil stub hanya pada schema uji acak yang dihapus | Lulus |
| Google Colab | Notebook enam sel kode tervalidasi syntax; paket input 35,1 MiB tetap sama. Pin ONNX 1.17.0 diganti 1.19.1 yang memiliki wheel Linux/Python 3.13. ZIP hasil nyata diterima; metadata mencatat Python 3.13.18, Ultralytics 8.4.238, Torch 2.14.1+cu130 dan asal google_colab; hash PT/ONNX cocok. Laporan asli satu perbedaan karena NMS ONNX 0,7 vs PyTorch 0,5. Setelah koreksi, parity lokal 94/94 lulus | Artefak terverifikasi; keputusan aplikasi sumber Colab 87/94 vs baseline 93/94. Model cloud tetap baseline sampai pembandingan jeruk fisik |
| Render | Pembuatan service Free lewat API ditolak HTTP 402 karena verifikasi pembayaran | Tidak membuat service/paket berbayar; diganti Railway |
| Railway publik | Service jerukdeteksi-api, satu replica, port 8000; deployment SUCCESS dan healthcheck lulus | Aktif |
| Vercel publik | Project deteksijeruk-cloud, deployment READY, frontend dan proxy API | Aktif |
| Uji inferensi publik | Satu gambar sumber nyata lewat API Vercel -> Railway, HTTP 200 detected, sekitar 1.288 ms round-trip pada satu request | Tidak melakukan commit; ledger tetap satu |

Repo tujuan yang diberikan pengguna: `https://github.com/bleszs/DeteksiJeruk.git`. Credential tidak disalin ke repository, notebook atau laporan. `.env.example` sudah dikosongkan karena ditemukan isian credential; `.env` dan `.env.cloud` tetap privat.

Dashboard utama: **https://deteksijeruk-cloud.vercel.app**. Backend: **https://jerukdeteksi-api-production.up.railway.app**. Login memakai JERUK_ACCESS_CODE dari konfigurasi privat, bukan pairing lokal enam digit. API backend langsung tanpa proxy mengembalikan 403; dashboard tanpa sesi 401; login benar 200 dengan cookie Secure/HttpOnly. CSV memuat event ID lama yang sama. Seluruh proses server/preview lokal dihentikan sebelum uji publik ini.

Perbaikan selama migrasi: connection pool PostgreSQL, operasi database worker Blynk dipindah dari event loop, status memakai acknowledgement persisten, input login cloud memakai batas panjang yang benar, refresh dashboard tidak bertumpuk, dan salinan panduan UI menyesuaikan mode cloud.

Rombak UI 15 Desember (D013): dashboard Vercel memakai navigasi atas di laptop, navigasi bawah di HP, alur kamera → hasil → catat, dan tautan Blynk di header. Build lokal lulus; browser pada 320/390/768/1440 px tidak overflow/error JS. Deployment Vercel `dpl_BYgv6Mz9nibcs6MtExGf6wiS1s8s` READY pada domain produksi. Uji browser publik 1440/390 px lulus login, navigasi, riwayat dan status Blynk tanpa menambah event. Setelah perbaikan berikutnya, pengguna mengonfirmasi pratinjau kamera HP fisik dan laptop; lihat pembaruan di bawah.

Bukti berkas pada mesin kerja: `data/verification/onnx-report.json`, `cloud-runtime.json`, `cloud-migration.json`, `supabase-storage.json`, `cloud-browser.json`, `public-cloud.json`, `public-inference.json`. Viewport mobile bukan bukti kamera Android fisik. Angka RAM 122,4 MiB tetap pengukuran Windows, bukan pengukuran RAM Railway.

Masih diperlukan: pembandingan model Colab/baseline pada jeruk fisik, pengujian kamera Android pada domain Vercel, pengukuran RAM Railway dan latensi berulang, uji restart deployment, kalibrasi terhadap penggaris, 15 buah integrasi dan 30 buah uji akhir. Model aktif masih hasil training laptop yang diekspor ONNX; tidak diganti label menjadi hasil Colab.

Perbaikan setelah pengguna melaporkan tombol kamera tidak merespons: kontrol kamera tidak lagi menunggu login karena pratinjau berjalan lokal di browser; analisis dan penyimpanan tetap memerlukan sesi. Pesan izin kamera diperjelas, dan hasil diameter mempunyai tautan langsung ke kalibrasi. Deployment Vercel `dpl_5GKJGwv2KXzfNmZAMN5SGjwpBTuB` READY. Kamera sintetis Chromium pada URL publik lulus di viewport laptop/HP, termasuk hentikan track, buka panel kalibrasi, dan nol POST sebelum login. Uji browser publik login/riwayat/Blynk tetap lulus dengan satu catatan lama. Unit test memastikan diameter `null` tanpa kalibrasi dan diameter valid dipetakan ke Blynk V3; V0?V14 terverifikasi lewat API baca. Pengguna mengonfirmasi pratinjau kamera HP fisik dan laptop muncul setelah memuat ulang versi baru; penghentian track pada perangkat fisik dan nilai cm pada jeruk miliknya belum teruji karena ia belum mengalibrasi. Lihat [panduan operator](CAMERA_CALIBRATION.md).
