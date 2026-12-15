# Status implementasi dan bukti

## Deployment cloud dan uji lapangan

Deployment utama memakai Vercel/Railway/ONNX/Supabase/Blynk; keputusan D011 dan D012 menjelaskan penggantian Render dan pembagian peran web/Blynk. ONNX lulus parity 94 gambar; PostgreSQL/Storage Supabase dan dashboard publik telah diuji. Satu catatan lama dipertahankan, bukan pengukuran baru. Hasil training/evaluasi Colab telah diterima dan parity diperiksa; model aktif tetap baseline laptop. Pengguna mengonfirmasi pratinjau kamera Android fisik dan laptop pada Vercel setelah perbaikan tombol. Analisis buah fisik, penghentian track di HP, dan cm terkalibrasi belum terverifikasi. Lihat [CLOUD_STATUS.md](CLOUD_STATUS.md) dan [CLOUD_DEPLOY.md](CLOUD_DEPLOY.md). Bagian di bawah mencatat baseline lokal sebelumnya.

Pembaruan 15 Desember 2026. Aplikasi dan baseline model tersedia; satu hasil lokal sudah sesuai dengan Blynk. Pengujian Android dan ketelitian ukuran masih diperlukan.

## Pemeriksaan terbaru: 15 Desember

Satu catatan yang sudah ada memuat mentah, RGB 117,9/143,5/88,3 dan diameter null. Pembacaan Blynk cocok pada 14 nilai yang dikirim, termasuk ID, counter, sesi, waktu dan validitas. V3 tidak dibandingkan karena diameter tidak valid. Sumber metadata adalah kamera, tetapi model perangkat/Android tidak dapat dibuktikan dari metadata itu saja. Tidak ada event baru dibuat oleh pemeriksaan ini.

Dashboard lokal benar pada desktop 1440 dan mobile 390: mentah 1, lainnya 0, pending 0, tersinkron, riwayat satu baris; tanpa error JavaScript/overflow. Screenshot aktual ada di `data/verification/desktop-live-dashboard.png` dan `mobile-live-dashboard.png`, laporan `live-dashboard-report.json`. Pengujian upload/kamera browser dijalankan terpisah dengan database sementara dan token Blynk kosong. 23 test perilaku lulus, termasuk status cloud setelah restart tanpa pengiriman ulang.

IP Wi-Fi berubah menjadi 10.159.166.159. HTTPS lokal diverifikasi dari laptop menggunakan CA di `data/tls-20261215/ca.crt`; pemasangan CA dan kamera Android pada jalur lokal itu belum dibuktikan. Pratinjau kamera Android pada Vercel sudah dikonfirmasi terpisah. Pengguna melaporkan widget dibuat, tetapi tampilan akun Blynk akhir tidak tersedia melalui token device. Bukti rekonsiliasi data ada di `data/verification/blynk-reconciliation.json`.

## Sudah diimplementasikan

- FastAPI dengan pairing lokal, cookie HttpOnly, pemeriksaan origin, batas percobaan dan validasi upload.
- Web responsif: kamera, unggah foto, koleksi dataset, kalibrasi dua titik/koordinat, riwayat, CSV dan wadah simulasi.
- YOLO11n kustom tiga kelas; checksum/metadata/kelas diperiksa sebelum inferensi. Model generik tidak dipakai sebagai prediksi tiga kelas.
- RGB dari bagian kulit terpilih pada crop, bukan dari label. Kontur diameter diperiksa terpisah; tanpa kalibrasi valid diameter tetap null.
- Gate stabil, event unik, TTL/ownership, transaksi idempoten dan state menunggu pengangkatan yang bertahan restart.
- SQLite ledger dan Blynk snapshot dengan counter absolut, retry, waktu WIB dan satu worker aktif per database melalui OS lock.
- Akuisisi resmi dataset, audit/remapping, kurasi, training/evaluasi dan generator sertifikat HTTPS lokal.

## Bukti aktual

| Pemeriksaan | Hasil |
| --- | --- |
| Dataset | 1.458 gambar sumber resmi; baseline kurasi 886: 614 train, 178 validasi, 94 test |
| Lisensi | CC BY 4.0; atribusi dan keterbatasan di DATA_CARD.md |
| Training | YOLO11n, 30 epoch, input 416, batch 4, seed 42, RTX 2050 CUDA |
| Test gambar sumber | 93/94 benar, 1 tolak; 98,94% keputusan, mAP50–95 75,90% |
| Deployment CPU | Model siap; API pada tiga referensi held-out berbeda kelas menghasilkan kategori benar dan RGB; diameter null tanpa kalibrasi |
| Pengujian perilaku | 23 test lulus; stub/mock hanya di folder sementara, tidak masuk ledger/Blynk produksi |
| Dependensi/syntax | pip check, kompilasi Python dan node --check lulus |
| Browser 1440px / 390px | Pairing, unggah/analisis dengan model siap, navigasi, keyboard file picker/koordinat lulus; tanpa error JavaScript/overflow |
| HTTPS lokal | Sertifikat diverifikasi client laptop; pairing lintas listener dan Secure/HttpOnly diperiksa |
| Blynk akun nyata | Token/server dan keberadaan V0–V14 terverifikasi lewat API baca; saluran teks kosong normal sebelum hasil pertama |

Environment inferensi `.venv` menggunakan PyTorch CPU. Environment `.venv-training` menggunakan PyTorch 2.5.1+cu121/torchvision 0.20.1+cu121; operasi CUDA dan training benar-benar dijalankan tanpa mengganti driver sistem.

Bukti tersimpan pada `data/verification/browser-report.json`, `model-api.json`, `blynk-readiness.json`, `data/evaluation/source-baseline/metrics.json`, `models/best.json` dan lockfile. Laporan model ada di [MODEL_REPORT.md](MODEL_REPORT.md).

## Belum dibuktikan

Pratinjau kamera Android fisik pada Vercel telah dikonfirmasi pengguna. Yang belum: trust CA pada HP untuk mode lokal, penghentian track dan analisis buah fisik pada HP, ketelitian diameter terhadap penggaris, tampilan akhir widget Blynk, gangguan jaringan pada HP, 9 uji warna, 9 uji ukuran, 15 buah berurutan dan minimal 30 buah baru (10 per kelas). Pengiriman satu catatan dan kecocokan datanya sudah terbukti.

Skor 98,94% berasal dari gambar sumber setelah kurasi warna jelas, bukan akurasi lapangan. Pengelompokan kemiripan tidak menjamin buah fisik yang berbeda. Browser mobile adalah viewport Chromium desktop; sumber kamera uji browser tidak menjadi bukti HP fisik.

Pemeriksaan API model awal tidak melakukan commit (ledger saat itu 0). Pada review 15 Desember, ledger berisi satu catatan pengguna dan tetap satu sebelum/sesudah pemeriksaan. Pemeriksaan Blynk hanya membaca; tidak mengirim angka sensor contoh. Rekonsiliasi nilai dan ID yang sama menjadi bukti satu hasil, bukan sekadar status configured/synced.

## Catatan antarmuka

Pemeriksa independen menemukan kebutuhan akses keyboard pada file picker dan kalibrasi. Keduanya telah diperbaiki dan diperiksa melalui browser. Perbaikan tipografi/kontras juga diterapkan. Putusan pemeriksaan hanya berlaku pada lingkup itu, bukan validasi model/HP/Blynk.
