# Audit penyelesaian proyek JerukDeteksi

Pembaruan 15 Desember 2026. Keputusan D012 mempertahankan dua antarmuka: web Vercel untuk operator dan Blynk untuk pemantauan ringkas. Audit ini membedakan kode yang tersedia, bukti yang sudah diukur, dan uji yang masih dibutuhkan.

| Bagian | Kondisi yang dapat dibuktikan | Pekerjaan berikutnya |
| --- | --- | --- |
| Web Vercel dan API Railway | URL publik merespons, ONNX Runtime siap; login, riwayat/CSV dan satu inferensi sumber pernah diuji tanpa server laptop | Uji kamera Android nyata, izin kamera, analisis, pencatatan dan penghentian kamera pada domain publik |
| Model produksi | YOLO11n kustom ONNX hasil training laptop, tiga ID kelas benar; 94 gambar sumber menunjukkan parity pada model itu | Pertahankan sampai hasil Colab diverifikasi; jangan menyebutnya hasil Colab |
| Training Colab | Pengguna mengonfirmasi instalasi Python 3.13 dan GPU; evaluasi/ekspor dijalankan, pemeriksaan ONNX menemukan satu perbedaan pada 94 gambar, keputusan sumber ONNX 92,55% | Lihat skor, kelas dan kotak pada gambar yang berbeda; perbaiki penyebab, jalankan parity ulang, periksa ZIP model sebelum mengganti deployment |
| Ledger Supabase | Satu hasil lama dipertahankan dengan event ID dan acknowledgement Blynk; uji transaksi/idempotensi memakai schema terpisah | Uji banyak buah baru dan pemulihan gangguan, tanpa memasukkan mock ke ledger produksi |
| Blynk | Template V0–V14 dan token berfungsi; satu catatan mentah cocok pada 14 nilai; V3 kosong karena diameter tidak valid | Periksa tata letak widget device sebenarnya; cocokkan ID, waktu, kategori dan counter untuk hasil buah baru; uji retry dan 15 buah |
| Ukuran | Kode memakai kalibrasi; hasil tanpa kalibrasi tetap kosong | Pasang kamera tetap, kalibrasi terhadap acuan, bandingkan sedikitnya 9 jeruk dengan penggaris dan hitung error |
| Bukti tugas | Dataset publik terkurasi dan test sumber tersedia; draf laporan/presentasi ada | Uji 9 warna, 9 ukuran, 15 buah berurutan dan 30 buah baru; simpan foto, label manual, kondisi cahaya, hasil, screenshot Blynk dan video |
| Hosting gratis | Deployment berjalan; health publik saat audit HTTP 200, `mode=cloud`, ONNX siap | Ukur RAM/latensi hosting, perilaku restart, dan pantau kuota layanan dari akun sebenarnya |

Urutan praktis: (1) selesaikan masalah parity Colab, (2) jalankan alur kamera HP dan kalibrasi pada web, (3) cocokkan satu buah baru pada web/CSV/Blynk, (4) uji rangkaian 15 buah dan evaluasi 30 buah, (5) isi laporan hanya dari hasil nyata. Kode operator dan Blynk tidak perlu digabung menjadi satu dashboard; Blynk cukup menampilkan ringkasan.

Bukti teknis dan keterbatasan ada di [CLOUD_STATUS.md](CLOUD_STATUS.md), [COLAB.md](COLAB.md), [TEST_PLAN.md](TEST_PLAN.md), dan [ROADMAP.md](ROADMAP.md). File `data/verification/` di workspace memuat catatan pengujian; tidak semuanya disertakan dalam GitHub karena dapat berisi data lokal.
