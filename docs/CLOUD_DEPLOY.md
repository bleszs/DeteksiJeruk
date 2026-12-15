# Migrasi Colab, ONNX, Supabase, Render dan Vercel

Status terbaru: dashboard Vercel dan backend Railway/Supabase sudah diuji pada URL publik. Railway menggantikan Render setelah permintaan service Free Render ditolak HTTP 402. Langkah Render di bawah menjadi referensi alternatif; deployment aktif mengikuti [RAILWAY.md](RAILWAY.md). Pengguna mengonfirmasi instalasi Colab dan GPU berhasil setelah perbaikan Python 3.13; ikuti [COLAB.md](COLAB.md) untuk training sampai unduh hasil. Hasil training laptop tidak diganti namanya menjadi training Colab. Bukti lengkap: [CLOUD_STATUS.md](CLOUD_STATUS.md).

## Apa yang dijalankan di mana

```mermaid
flowchart LR
    C[Google Colab: training dan evaluasi] --> O[YOLO11n ONNX dan metadata]
    H[Android: kamera browser] --> V[Vercel: dashboard HTTPS]
    V --> P[Proxy API Vercel, cookie satu origin]
    P --> R[Render: FastAPI dan ONNX Runtime CPU]
    O --> R
    R --> S[(Supabase PostgreSQL: ledger dan state)]
    R --> F[Supabase Storage: koleksi foto privat]
    S --> B[Blynk: telemetri dan counter]
```

HP memerlukan internet; laptop tidak menjadi server pada deployment ini. Mode lokal masih tersedia sebagai cadangan. Satu stasiun sortir digunakan bergantian, bukan banyak kamera operator secara bersamaan. Semua gambar deteksi dikirim ke Render untuk inferensi; foto tidak otomatis disimpan kecuali operator memilih koleksi foto.

## 1. Training Google Colab

1. Buka Google Colab dengan akun Google.
2. Pilih membuka/mengunggah notebook, lalu pilih `notebooks/JerukDeteksi_Colab.ipynb`.
3. Pilih Runtime → Change runtime type → GPU. Ketersediaan GPU gratis mengikuti akun/kuota.
4. Jalankan sel dari atas. Pada sel upload, pilih **data/colab/jeruk-colab-input.zip** (sekitar 35 MiB).
5. Paket sudah memakai 886 gambar kurasi, audit, manifest hash dan atribusi sumber. Notebook memeriksa hash arsip/gambar, kemudian melatih run baru 30 epoch.
6. Jalankan evaluasi test sumber dan ekspor ONNX/parity. Angka keluaran run ini menjadi bukti Colab, bukan angka run laptop.
7. Unduh `jeruk-colab-output.zip` dan simpan notebook dengan outputnya ke Drive sebelum sesi Colab berakhir.
8. Ekstrak hasil ke folder eksperimen baru. Setelah evaluasi/parity lulus, gunakan **pasangan** `models/jeruk11n.onnx` dan `models/jeruk11n.json` dari run tersebut untuk mengganti deployment.

Pemeriksaan hasil otomatis tersedia: `python scripts/import_colab_output.py --zip PATH_HASIL_COLAB.zip`. ZIP Colab pertama menunjukkan satu perbedaan akibat NMS lama 0,7; gunakan `--recheck-parity` agar pemeriksa lokal yang sudah diperbaiki membandingkan ulang 94 gambar. Default memeriksa/staging hash, asal training, kelas, evaluasi dan laporan parity asli. Opsi `--apply` mengarsipkan model deployment sebelumnya sebelum mengganti pasangan ONNX/JSON. Model aktif tetap baseline laptop sampai pembandingan jeruk fisik; deployment hosting perlu diperbarui dan diuji kembali setelah model diganti.

Model ONNX yang disiapkan saat migrasi berasal dari run laptop yang sudah ada. Model itu dipakai untuk memeriksa kode deployment sembari menunggu training Colab yang benar-benar dijalankan. Notebook belum memiliki output training palsu. Test sumber tidak menggantikan uji 30 buah fisik.

## 2. Konfigurasi privat

`.env` tetap untuk mode lokal. `.env.cloud` adalah berkas privat terpisah dan tidak diunggah ke GitHub. `.env.cloud.example` adalah template kosong yang boleh dibagikan.

Kode akses kelompok dan proxy secret sudah dihasilkan secara acak pada `.env.cloud`; jangan kirim nilainya ke chat. Token Blynk yang sudah valid disalin secara privat ke konfigurasi cloud agar pin tetap sama.

| Variabel | Diisi di mana | Fungsi |
| --- | --- | --- |
| DATABASE_URL | Render | Koneksi PostgreSQL Supabase, **Session pooler port 5432** |
| JERUK_ACCESS_CODE | Render | Kode login kelompok, minimal 16 karakter |
| JERUK_PROXY_SECRET | Render dan Vercel, nilainya sama | Mengizinkan proxy resmi mengakses API |
| JERUK_PUBLIC_ORIGINS | Render | URL dashboard Vercel yang diizinkan, tanpa slash akhir; beberapa dipisah koma |
| JERUK_BACKEND_URL | Vercel | URL HTTPS Render, contoh bentuk `https://nama-api.onrender.com` |
| BLYNK_AUTH_TOKEN / BLYNK_SERVER | Render | Credential dan server Blynk |
| SUPABASE_URL | Render | Project URL Supabase |
| SUPABASE_SERVICE_ROLE_KEY | Render | Key server untuk bucket privat, jangan memakai anon/publishable key |
| SUPABASE_STORAGE_BUCKET | Render | `jeruk-captures` |

Jangan menaruh variabel rahasia pada prefix publik frontend atau file JavaScript. Proxy Vercel menyuntikkan secret di server dan meneruskan cookie HttpOnly/Secure; browser hanya berhubungan dengan domain dashboard sendiri.

## 3. Supabase PostgreSQL

1. Buka proyek Supabase yang akan dipakai.
2. Klik **Connect**.
3. Pilih **Session pooler**, port **5432**. Jangan memakai Transaction pooler port 6543 karena aplikasi memakai session advisory lock.
4. Salin connection string PostgreSQL. Ganti placeholder password dengan password database. Karakter khusus pada password harus di-percent-encode; jangan mengubah host/username berdasarkan tebakan.
5. Simpan pada `DATABASE_URL=` di `.env.cloud` lokal. Nilai ini nantinya disalin ke secret Render.
6. Aplikasi membuat schema privat `jeruk`, tabel dan RLS melalui `supabase/migrations/001_jeruk.sql`. Tabel tidak diekspos ke browser atau anon key. Skema public milik proyek tidak diubah.
7. Untuk membawa ledger lama, jalankan dry run `python scripts/migrate_sqlite.py`, lalu `--apply` setelah hasil diperiksa. Script menolak target dengan event yang berbeda; tidak menghapus SQLite sumber.

Satu catatan lama dipertahankan ID, sesi dan acknowledgement Blynk-nya; tidak dihitung sebagai pengukuran baru. Mode cloud gagal saat database tidak tersedia, tidak diam-diam menyimpan ledger pada filesystem sementara Render.

## 4. Supabase Storage untuk koleksi foto

1. Buka **Storage** pada proyek Supabase.
2. Buat bucket bernama **jeruk-captures**.
3. Pastikan bucket **Private**; jangan aktifkan Public bucket.
4. Pada pengaturan API proyek, salin Project URL dan key **service_role** server. Lokasi menu dapat berbeda menurut versi dashboard; key ini bukan anon/publishable key.
5. Simpan URL pada `SUPABASE_URL=` dan key pada `SUPABASE_SERVICE_ROLE_KEY=` di `.env.cloud`, kemudian sebagai secret Render.

Login dan deteksi tidak memerlukan Storage. Jika Storage belum disiapkan, fitur koleksi foto cloud mengembalikan pesan konfigurasi; foto tidak diklaim sudah tersimpan. Pengumpulan foto tidak menaikkan counter sortir. Metadata anotasi tetap `needs_bounding_box_review`.

## 5. Repository GitHub

Gunakan repository privat milik kelompok. Paket rilis akan berisi kode, model ONNX, metadata dan konfigurasi hosting. Jangan unggah folder proyek mentah yang memuat `.env`, virtual environment, database dan dataset.

Sertakan `models/jeruk11n.onnx` dan `models/jeruk11n.json` dari paket yang sudah diperiksa. `.env.cloud`, token, dataset, sertifikat privat dan checkpoint training tidak menjadi isi deployment frontend.

## 6. Render

1. Pilih **New → Web Service**, hubungkan repository GitHub privat.
2. Pilih runtime Python dan paket Free yang tersedia; jangan mengaktifkan paket berbayar.
3. Build command: `pip install -r requirements.cloud.txt`.
4. Start command: `python -m uvicorn app.asgi:app --host 0.0.0.0 --port $PORT --workers 1 --no-access-log --no-proxy-headers`.
5. Python: 3.12.6. Konfigurasi deklaratif juga tersedia pada `render.yaml`.
6. Isi environment Render dari tabel bagian 2. Set `JERUK_MODE=cloud`, `JERUK_MODEL_PATH=models/jeruk11n.onnx`, dan `JERUK_DATA_DIR=/tmp/jeruk-runtime`.
7. Deploy. Periksa `/api/health`: model harus siap dan runtime `onnxruntime`. Endpoint lain sengaja menolak akses langsung tanpa proxy resmi.
8. Salin URL HTTPS Render untuk konfigurasi Vercel.

Render menjalankan ONNX Runtime CPU tanpa PyTorch/Ultralytics pada requirements runtime. Batas RAM/kecepatan server sebenarnya tetap harus diukur saat deploy. Server gratis dapat tidur; buka beberapa saat sebelum demo.

## 7. Vercel

1. Pilih **Add New → Project**, hubungkan repository GitHub yang sama.
2. Framework preset **Other**. Root directory tetap akar repository.
3. Build command **npm run build**, output directory **web-dist**. Konfigurasi tersedia pada `vercel.json`.
4. Isi environment server `JERUK_BACKEND_URL` (URL HTTPS Render) dan `JERUK_PROXY_SECRET` (sama dengan Render).
5. Deploy, lalu salin URL production Vercel.
6. Di Render, isi `JERUK_PUBLIC_ORIGINS` dengan URL Vercel production tersebut dan restart/deploy ulang konfigurasi. URL preview tidak otomatis diizinkan.
7. Buka dashboard Vercel di Android, masukkan **JERUK_ACCESS_CODE** dari pengelola kelompok, lalu izinkan kamera.

Tidak perlu memasang sertifikat CA laptop untuk URL Vercel. Input foto cloud dibatasi 3 MiB agar muat melalui proxy; frame kamera dikompresi sebelum dikirim. Inferensi bukan video penuh dan latensi tetap perlu diukur pada koneksi pengguna.

## 8. Pemeriksaan sebelum dinyatakan selesai

- Login salah ditolak; token database/proxy/Blynk tidak muncul pada bundle/Network browser.
- Model ONNX siap dan hash/kelas sesuai; hasil diuji pada jeruk kelompok.
- Satu jeruk stabil -> satu event PostgreSQL -> counter/ID yang sama pada Blynk.
- Refresh/restart Render mempertahankan ledger, kalibrasi, gate dan acknowledgement.
- Foto koleksi tersedia pada bucket privat dan metadata PostgreSQL; bukan filesystem Render.
- Internet putus menghentikan deteksi cloud dan tidak membuat hasil baru; setelah pulih retry tidak menambah event ganda.
- Uji ukuran, 15 buah integrasi dan 30 buah fisik diselesaikan terpisah.

Referensi: [koneksi Supabase](https://supabase.com/docs/guides/database/connecting-to-postgres), [FastAPI di Render](https://render.com/docs/deploy-fastapi), [batas gratis Render](https://render.com/docs/free), [fungsi Node Vercel](https://vercel.com/docs/functions/runtimes/node-js), [Colab FAQ](https://research.google.com/colaboratory/faq.html).
