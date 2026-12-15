# Bukti migrasi cloud — 15 Desember 2026

| Bagian | Bukti aktual | Status |
| --- | --- | --- |
| YOLO11n ONNX | Ekspor FP32 statis 416/opset 17, hash dan nama kelas diperiksa | Selesai |
| Parity ekspor | 94 gambar; kelas/jumlah sama, selisih skor <0,001 dan IoU kotak >0,99 terhadap PyTorch dengan letterbox sama | Lulus |
| Evaluasi ONNX sumber | 93/94 benar, satu tolak; bukan akurasi Android | Terukur |
| Runtime ringan | Tidak menginstal PyTorch/Ultralytics; sekitar 122,4 MiB peak working set untuk model pada Windows lokal | Terukur lokal, belum Render |
| Supabase database | Schema privat, RLS, login, event unik, retry idempoten, riwayat/CSV, gate setelah restart dan advisory lock diuji | Lulus pada schema uji terpisah |
| Migrasi ledger | Satu catatan lama dipindah; ID/sesi/acknowledgement tetap, tidak menciptakan hasil buah baru | Selesai |
| Supabase Storage | Bucket privat; unggah/baca sesuai byte, akses publik ditolak, objek sementara dibersihkan | Lulus |
| Proxy Vercel | Cookie diteruskan, body multipart dipertahankan, secret palsu diganti dan ukuran dibatasi | 2 test Node lulus |
| Dashboard cloud | Login, cookie satu origin, count, riwayat dan panduan cloud pada 1440/390 px | Lulus pada preview lokal dengan backend ONNX + Supabase nyata |
| Tes Python | 25 test termasuk integrasi PostgreSQL nyata; hasil stub hanya pada schema uji acak yang dihapus | Lulus |
| Google Colab | Notebook enam sel kode tervalidasi syntax dan paket input 35,1 MiB tersedia | Pengguna mulai menjalankan; hasil belum diterima |
| Render/Vercel publik | Konfigurasi hosting dan paket rilis disiapkan | Menunggu akses/publikasi dan pengujian URL sebenarnya |

Repo tujuan yang diberikan pengguna: `https://github.com/bleszs/DeteksiJeruk.git`. Credential tidak disalin ke repository, notebook atau laporan. `.env.example` sudah dikosongkan karena ditemukan isian credential; `.env` dan `.env.cloud` tetap privat.

Perbaikan selama migrasi: connection pool PostgreSQL, operasi database worker Blynk dipindah dari event loop, status memakai acknowledgement persisten, input login cloud memakai batas panjang yang benar, refresh dashboard tidak bertumpuk, dan salinan panduan UI menyesuaikan mode cloud.

Bukti berkas pada mesin kerja: `data/verification/onnx-report.json`, `cloud-runtime.json`, `cloud-migration.json`, `supabase-storage.json`, `cloud-browser.json`. Tidak ada klaim sudah diuji di server Render atau HP fisik hanya berdasarkan preview desktop.

Masih diperlukan: hasil run Colab nyata, deployment publik, pengujian kamera Android pada domain Vercel, pengukuran latensi/RAM Render, uji restart deployment, kalibrasi terhadap penggaris, 15 buah integrasi dan 30 buah uji akhir.
