# Backend Railway untuk JerukDeteksi

Railway disiapkan sebagai alternatif Render setelah API Render meminta informasi pembayaran meskipun service yang diminta adalah Free. Gunakan paket Free yang tersedia pada akun; tidak mengaktifkan Hobby/Pro atau mengulang trial melalui banyak akun. Ketentuan resmi membatasi satu akun per orang; masalah pemindahan tautan GitHub diselesaikan lewat mekanisme akun Railway.

## Hubungkan GitHub lewat browser

1. Masuk ke akun Railway yang akan digunakan untuk proyek.
2. Klik New Project → Deploy from GitHub repo.
3. Jika diminta, pilih Connect GitHub / Configure GitHub App.
4. Di GitHub pilih bleszs → Only select repositories → DeteksiJeruk → Install/Authorize/Save.
5. Kembali ke Railway dan pilih bleszs/DeteksiJeruk. Jika ada pesan GitHub already linked, selesaikan hubungan akun melalui Railway; jangan menghapus repository proyek.

## Build dan environment

Repository memiliki **Dockerfile** Python/ONNX. Railway mendeteksinya otomatis; tidak perlu mengubah aplikasi menjadi Node. Docker image belum diklaim teruji sampai build Railway benar-benar selesai.

1. Gunakan root repository dan branch main.
2. Pada Variables / Raw Editor, isi variabel runtime dari `.env.render` lokal (nama berkas historis; isinya juga cocok untuk Railway). Jangan unggah berkas ini ke GitHub atau chat.
3. `JERUK_PUBLIC_ORIGINS=https://deteksijeruk-cloud.vercel.app` dan `PORT=8000`.
4. Untuk Docker container, `JERUK_MODEL_PATH=/app/models/jeruk11n.onnx`; path relatif models/jeruk11n.onnx juga bekerja dari WORKDIR /app.
5. Dockerfile sudah menentukan start command. Jika dashboard meminta custom start command, gunakan:

```sh
python -m uvicorn app.asgi:app --host 0.0.0.0 --port 8000 --workers 1 --no-access-log --no-proxy-headers
```

Pada custom start command Docker, variabel shell seperti `$PORT` tidak otomatis diekspansi. Gunakan angka 8000 seperti di atas, atau biarkan Dockerfile menjalankan CMD bawaan yang memakai shell. Domain publik dan healthcheck harus menargetkan port yang sama. Tidak perlu database atau volume Railway; data tetap PostgreSQL/Storage Supabase. Satu replica dan satu worker digunakan untuk satu stasiun sortir.

## URL dan Vercel

Setelah build berhasil, buka service Settings → Networking → Generate Domain, target port 8000. Simpan URL HTTPS Railway pada `JERUK_BACKEND_URL` di konfigurasi privat dan environment Vercel. Jalankan deployment Vercel, lalu periksa login, model ONNX, counter PostgreSQL dan Blynk. URL Railway tidak dimasukkan ke JavaScript sebagai tempat menaruh credential; proxy server tetap dipakai.

Deployment yang benar-benar diuji 15 Desember: backend `https://jerukdeteksi-api-production.up.railway.app`, dashboard `https://deteksijeruk-cloud.vercel.app`. CLI login telah diperbarui oleh pemilik akun; service terhubung ke repo bleszs/DeteksiJeruk dan satu replica. Healthcheck, login publik, cookie, riwayat/CSV dan ONNX telah diperiksa tanpa proses server lokal. Lihat [CLOUD_STATUS.md](CLOUD_STATUS.md).

Untuk akses CLI oleh agen, pengguna perlu menyelesaikan `railway login` pada akun yang sama. Sesi CLI lama di mesin ini terukur kedaluwarsa. Login browser/GitHub tetap membutuhkan tindakan pemilik akun.

## Batas yang diperiksa 15 Desember 2026

Railway Free mencantumkan kredit penggunaan US$5 per bulan, tanpa kartu, maksimum 0,5 GB RAM dan 1 vCPU per service. Service berhenti jika kredit habis; tidak ada jaminan uptime tanpa batas. Traffic outbound dan koneksi database/worker dapat menahan service tetap aktif, sehingga penggunaan aktual perlu dipantau pada dashboard. Pengukuran sekitar 122 MiB pada Windows adalah bukti runtime lokal, bukan ukuran RAM proses hosting sebenarnya.

Referensi: [Free plan](https://docs.railway.com/pricing/free-plan), [accounts](https://docs.railway.com/access/accounts), [Dockerfiles](https://docs.railway.com/builds/dockerfiles), [deploy FastAPI](https://railway.com/guides/fastapi).
