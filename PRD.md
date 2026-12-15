# PRD: JerukDeteksi

Versi: 0.6. Tanggal: 15 Desember 2026. Target terbaru diotorisasi pengguna: training Google Colab, YOLO11n ONNX pada Railway (menggantikan Render sesuai D011), ledger/Storage Supabase dan dashboard Vercel, tetap memakai Blynk. Deployment publik sudah diuji; model aktif berasal dari baseline laptop. ZIP training/evaluasi Colab telah diterima dan diverifikasi secara lokal setelah koreksi NMS; model produksi tetap baseline laptop sambil menunggu uji jeruk fisik. Mode lokal tetap cadangan. Lihat `docs/CLOUD_STATUS.md` dan `docs/COLAB.md`.

## 1. Masalah dan hasil yang dituju

Kelompok membutuhkan proyek penyortir jeruk berbasis cloud tanpa membeli komponen elektronik. HP fisik dipakai untuk mengambil gambar jeruk nyata. Software mendeteksi kategori warna kulit, memperkirakan ukuran setelah kalibrasi, menentukan wadah virtual, dan mencatat hasil yang dapat dipantau melalui Blynk.

Judul kerja: **Sistem Klasifikasi Warna Kematangan dan Estimasi Ukuran Jeruk Berbasis Kamera Smartphone, YOLO11n, dan Blynk Cloud dengan Simulasi Penyortiran.**

## 2. Fakta, sumber, dan batas persetujuan

| Hal | Status / asal |
| --- | --- |
| Tidak menggunakan ESP32 karena batas biaya | Instruksi pengguna |
| Kamera harus berasal dari HP fisik | Instruksi pengguna |
| Penggunaan YOLO telah dikonfirmasi ke dosen | Pernyataan pengguna, 14 Desember 2026 |
| Tiga warna: hijau, kuning bercampur sedikit hijau, oranye | Instruksi pengguna |
| YOLO11n, backend laptop dan SQLite | Baseline awal yang sudah berjalan; cadangan setelah migrasi |
| Colab, ONNX, Render, Supabase dan Vercel | Permintaan eksplisit pengguna, 15 Desember 2026; keputusan D010 |
| Blynk, warna, ukuran, pencatatan, uji integrasi dan akurasi | Dokumen soal; lihat `docs/SOURCES.md` |
| Rincian pengganti servo/wiring dan bentuk berkas akhir | Adaptasi yang harus dijelaskan; belum ada konfirmasi terpisah dalam percakapan |
| HP Android; laptop Acer Nitro/Lenovo Legion 5 Pro; tenggat dekat tanpa tanggal pasti | Pernyataan pengguna |
| Mesin workspace: Nitro ANV15-51, i5-13420H, RAM terbaca 15,7 GiB, RTX 2050 | Pemeriksaan lokal; training CUDA 30 epoch selesai |
| Dataset publik diminta pengguna | Sumber Roboflow resmi diperoleh; 886 gambar baseline setelah kurasi |
| Akun dan device Blynk | Laptop Kelompok dibuat pengguna; token/pin berhasil diperiksa baca |
| Model Android, spesifikasi Legion, tanggal akhir | Belum diketahui |

Tidak perlu meminta ulang persetujuan memakai YOLO. Jangan memperluas pernyataan persetujuan tersebut menjadi persetujuan semua perubahan tugas.

## 3. Kategori yang dikunci

| ID | Nama mesin | Label UI | Definisi visual |
| --- | --- | --- | --- |
| 0 | `mentah` | Mentah | Kulit dominan hijau |
| 1 | `setengah_matang` | Setengah matang | Kulit kuning bercampur hijau, termasuk hijau tinggal sedikit |
| 2 | `matang` | Matang | Kulit dominan oranye |

`tidak_terklasifikasi` adalah status penolakan, bukan kelas YOLO keempat. Buah ambigu tidak dipaksa menjadi oranye/matang. Batas visual detail disepakati melalui contoh foto berlabel dalam dataset.

## 4. Pengguna dan alur demo

Operator membuka dashboard Vercel di HP, masuk dengan kode akses kelompok, mengaktifkan kamera belakang, lalu melakukan kalibrasi. Frame dikirim melalui proxy Vercel ke Railway untuk inferensi ONNX. Satu jeruk diletakkan pada area ukur. Setelah stabil, satu hasil disimpan di PostgreSQL Supabase, counter berubah dan wadah simulasi tampil. Operator mengangkat jeruk sebelum pengukuran berikutnya. Mode lokal cadangan masih menggunakan pairing laptop dan SQLite.

Laptop menampilkan riwayat dan Blynk menampilkan telemetri cloud. Hasil manual dan mode pengumpulan dataset tersedia pada tahap awal; demo akhir mengutamakan pencatatan otomatis yang mencegah hitung ganda.

## 5. Kebutuhan fungsional MVP

| ID | Kebutuhan | Kriteria penerimaan |
| --- | --- | --- |
| F01 | Kamera HP nyata | Kamera belakang berfungsi lewat HTTPS di HP target; izin ditolak ditangani dengan pesan yang jelas |
| F02 | Model tiga kelas | Checkpoint kustom dengan pemetaan ID tepat; checkpoint absen/salah label menonaktifkan prediksi |
| F03 | Deteksi stabil | Satu jeruk valid di ROI; tidak ada objek/multi-object/ambigu menghasilkan status jelas tanpa keputusan palsu |
| F04 | Nilai warna | RGB dihitung dari mask area kulit pada frame keputusan, bukan seluruh gambar atau label kelas |
| F05 | Estimasi ukuran | Diameter cm hanya tersedia dengan profil kalibrasi valid; bandingkan dengan pengukuran manual |
| F06 | Kategori ukuran | Kecil/sedang/besar memakai ambang terkonfigurasi dan tercatat; ambang final berdasarkan sampel |
| F07 | Wadah virtual | Kematangan menentukan wadah; ukuran tetap atribut terpisah; animasi berlabel simulasi |
| F08 | Satu buah satu catatan | Objek menetap tidak dihitung ulang; retry event yang sama mengembalikan catatan sama |
| F09 | Penyimpanan | PostgreSQL Supabase menyimpan hasil/state/acknowledgement secara atomik; counter konsisten setelah restart. SQLite hanya mode lokal |
| F10 | Cloud Blynk | RGB, diameter valid, kategori, counter, dan status simulasi tampil konsisten dengan snapshot lokal |
| F11 | Gangguan internet | Mode cloud menghentikan inferensi/pencatatan baru saat koneksi putus; hasil yang sudah tersimpan tetap ada. Mode lokal cadangan dapat berjalan bila LAN tetap aktif |
| F12 | Putus HP-server | Tidak menyatakan ada inferensi baru; hentikan auto-commit, tampilkan gangguan, retry tidak membuat event ganda |
| F13 | Riwayat dan CSV | Setiap hasil punya ID, waktu, versi model/kalibrasi; ekspor sesuai catatan asli dan tanpa rahasia |
| F14 | Tolak dan kualitas | Confidence rendah atau hasil tidak stabil dapat ditolak; total tolak ditampilkan terpisah |
| F15 | Bukti akademik | Tabel uji, confusion matrix, kasus salah, screenshot, demo, kode dan laporan dari hasil nyata |

## 6. Data minimum setiap keputusan

`event_id`, `session_id`, `fruit_id` bila tersedia, waktu pengambilan dan penyimpanan, nomor urut server, versi/hash model, versi kalibrasi, kotak deteksi, RGB valid, diameter estimasi atau `null`, kategori ukuran atau `null`, kategori prediksi/status tolak, confidence atau `null`, wadah virtual, sudut servo simulasi atau `null`, alasan penolakan, dan status sinkronisasi.

Ukuran tidak mengubah kelas warna. Contoh: `matang` + `kecil` menuju wadah matang. Sudut simulasi awal: 30 derajat mentah, 90 derajat setengah matang, 150 derajat matang. Sudut ini representasi visual, bukan bukti gerakan servo fisik.

## 7. Kualitas dan biaya

- Tidak membutuhkan pembelian hardware atau langganan berbayar untuk rancangan MVP.
- Target deployment memakai CPU Railway dengan ONNX Runtime; RAM, latensi dan kapasitas layanan gratis harus diukur, bukan dijanjikan. Training Colab memakai GPU bila tersedia.
- Target kerja awal akurasi klasifikasi minimal 85% pada uji terpisah. Ini target internal, bukan syarat nilai dosen atau hasil yang sudah diperoleh.
- Target kerja awal MAE diameter maksimal 0,5 cm pada setup tetap. Ini target eksperimen, harus direvisi jujur bila tidak tercapai.
- Privasi: frame kamera dikirim ke Railway untuk inferensi; penyimpanan foto hanya atas aksi koleksi operator pada bucket privat. Blynk menerima telemetri, bukan frame.
- Paket gratis Blynk memiliki batas pesan/fitur/retensi. Arsip lokal dan CSV tetap diperlukan.

## 8. Batas lingkup

Di luar MVP: servo/conveyor nyata, berat/kadar gula, deteksi penyakit, banyak jeruk sekaligus, aplikasi Android/iOS native, komputasi GPU cloud berbayar, dan inferensi YOLO langsung di browser HP. PWA/offline penuh di HP dapat dievaluasi setelah MVP berhasil, bukan syarat awal.

## 9. Definisi selesai

F01-F15 dibuktikan sesuai `docs/TEST_PLAN.md`; model, data dan konfigurasi dapat ditelusuri; pengujian dilakukan pada HP fisik; hasil 15 jeruk berurutan dan minimal 30 jeruk uji tersedia; kesalahan dilaporkan; batas simulasi/offline ditulis jelas; paket laporan, kode, dokumentasi dan video disiapkan. Target yang gagal tetap dilaporkan, tidak diubah menjadi hasil lulus.
