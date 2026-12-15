# Menjalankan JerukDeteksi

Pembaruan 15 Desember 2026. Aplikasi dan model terlatih berjalan. Satu catatan mentah di SQLite sudah cocok dengan kategori, counter, ID, RGB, waktu dan validitas pada akun Blynk nyata. Kamera Android fisik dan ketelitian ukuran tetap memerlukan bukti. Semua perintah PowerShell dijalankan dari `D:\JerukDeteksi`.

## 1. Environment dan startup lokal

Environment `.venv` Python 3.12 sudah dibuat pada mesin ini, paket terinstal, dan versi yang diperiksa disimpan di `requirements.lock.txt`. Untuk pemasangan ulang pada laptop lain:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock.txt
Copy-Item .env.example .env
```

Jangan menimpa `.env` yang sudah berisi konfigurasi. Pada mesin saat ini berkas tersebut sudah dibuat dan berisi isian pengguna; nilainya tidak ditampilkan dalam dokumentasi.

Jalankan:

```powershell
.\.venv\Scripts\python.exe run.py
```

Buka `http://127.0.0.1:8000` di laptop. Kode pairing hanya diperlihatkan melalui localhost, bukan kepada pengunjung jaringan. Klik Hubungkan untuk memakai laptop itu sendiri; masukkan kode yang sama saat memasangkan HP pada listener yang memakai database proyek yang sama. Kode berumur 12 jam. Kode dan sesi bukan token Blynk/Roboflow.

Jika port sudah dipakai oleh server yang sedang berjalan, buka halaman yang sudah tersedia atau hentikan proses lama di terminal dengan Ctrl+C. Worker cloud memakai OS lock agar hanya satu pengirim aktif untuk database yang sama. Gunakan satu server HTTPS untuk sesi demo akhir.

Checkpoint saat ini tersedia di `models/best.pt`, disertai metadata dan checksum. UI menampilkan **Checkpoint siap**. Jika checkpoint hilang/tidak cocok, status menjadi **Model belum siap** dan prediksi dinonaktifkan.

## 2. HTTPS untuk kamera Android

HP harus satu jaringan dengan laptop dan mengakses HTTPS yang dipercaya browser. Jangan memakai HTTP IP laptop sebagai jalur kamera. IP Wi-Fi teramati 15 Desember 2026 adalah **10.159.166.159**, berubah dari alamat sebelumnya. Sertifikat baru dibuat di `data/tls-20261215`; IP dapat berubah lagi.

File yang boleh dipindahkan ke HP untuk sertifikat saat ini adalah **`data/tls-20261215/ca.crt`**. File `ca.key` dan `server.key` tetap di laptop dan tidak dibagikan. Generator tidak memasang sertifikat ke trust store mana pun. CA lama berbeda dengan CA folder baru ini.

Pada Android yang dipakai demo, pasang CA melalui pengaturan keamanan/sertifikat pengguna yang tersedia pada perangkat. Letak menu berbeda menurut versi Android/pabrikan. Pada laptop, percayai CA itu melalui pengaturan sertifikat sistem/browser jika ingin mengakses localhost HTTPS tanpa peringatan. Konfigurasi trust merupakan langkah pada perangkat pengguna; belum dilakukan otomatis.

Untuk menghasilkan sertifikat pada IP baru, gunakan folder baru:

```powershell
.\.venv\Scripts\python.exe scripts/make_https.py --ip IP_LAN_LAPTOP --output data/tls-baru
```

Jalankan satu server demo:

```powershell
.\Mulai.ps1 --host 0.0.0.0 --port 8443 --cert data/tls-20261215/server.crt --key data/tls-20261215/server.key
```

Buka `http://127.0.0.1:8000` di laptop untuk melihat kode pairing, lalu `https://10.159.166.159:8443` pada HP setelah CA baru dipercaya. Jika IP berubah, buat sertifikat dengan IP baru. Kode juga dapat dibaca secara privat dari `data/runtime/pairing.json`; jangan mengunggah berkas itu.

Jika HP tidak dapat menjangkau laptop, periksa Wi-Fi, client isolation router dan Windows Firewall. Jika diperlukan, buat aturan masuk yang terbatas pada jaringan privat/LAN dan port demo, bukan mematikan firewall. Tidak ada perubahan firewall yang telah dilakukan oleh setup ini.

Keberhasilan verifikasi sertifikat dari laptop tidak membuktikan Android sudah mempercayainya. Menekan melewati peringatan sertifikat bukan bukti setup kamera aman selesai. Uji melalui browser Android sebenarnya dan catat hasilnya.

## 3. Pengumpulan foto sendiri

Hubungkan perangkat, aktifkan kamera atau pilih foto pada Pengukuran. Pada Koleksi foto, pilih kelas manual dan isi ID buah, lalu Simpan gambar saat ini. Berkas/metadata tersimpan di `data/runtime/captures/`.

Koleksi ini tidak menambah counter penyortiran. Foto dioptimalkan menjadi JPEG dan diberi status `needs_bounding_box_review`: label gambar belum sama dengan anotasi detector. Buat bounding box dan audit sebelum training. Foto-foto dari buah yang sama harus berada dalam split yang sama.

## 4. Ekspor dataset resmi

Isi **Private API Key** dari pengaturan Roboflow pada `ROBOFLOW_API_KEY=` di `.env` lokal. Publishable key berformat `rf_...` bukan credential ekspor dataset. Jangan kirim key ke chat dan jangan memasukkannya ke kode frontend.

```powershell
.\.venv\Scripts\python.exe scripts/download_dataset.py
```

Script memakai API resmi, tidak membuat akun/proyek atau mengunggah gambar, membatasi ukuran unduhan, dan tidak mencetak link/token privat. Jika autentikasi gagal, periksa jenis key dan izin workspace. Alternatifnya unduh ZIP format YOLO detection dari versi kandidat melalui fasilitas resmi, lalu gunakan path ZIP tersebut pada langkah berikutnya.

```powershell
.\.venv\Scripts\python.exe scripts/import_dataset.py --zip data/downloads/buah-jeruk-v1.zip
```

Impor membuat folder sumber yang dipertahankan, dataset hasil remapping, `audit.json`, dan manifest. Path traversal/symlink dalam ZIP ditolak. Urutan kelas proyek 0/1/2 tidak mengikuti asumsi ID sumber.

**Impor tidak otomatis meluluskan audit.** Periksa contoh setiap kelas, jumlah/anotasi, duplikasi dan identitas gambar induk. Perbaiki split/data bila perlu. Pada `audit.json`, catat reviewer, alasan, sumber/lisensi dan keputusan; ubah `visual_review` menjadi `passed` serta `training_allowed` menjadi `true` hanya setelah pemeriksaan nyata. Menandai flag tanpa memeriksa data akan membuat evaluasi tidak dapat dipercaya.

## 5. Training

Training baseline **sudah selesai**: 30 epoch, input 416, batch 4, seed 42 pada RTX 2050. Runtime `.venv` tetap CPU untuk aplikasi; `.venv-training` memakai PyTorch 2.5.1+cu121 yang sudah menjalankan operasi CUDA dan training. Driver sistem tidak diganti. Tidak perlu mengulang training untuk menyiapkan Blynk.

Untuk reproduksi di environment GPU tersebut, perintah run yang telah dipakai adalah:

```powershell
.\.venv-training\Scripts\python.exe scripts/train.py --data data/datasets/jeruk-reviewed-v1/data.yaml --audit data/datasets/jeruk-reviewed-v1/audit.json --epochs 30 --batch 4 --device 0 --imgsz 416
```

Reproduksi harus dilakukan pada salinan eksperimen: script menolak menimpa checkpoint deployment yang sudah ada. Paket GPU dicatat pada `requirements.training.lock.txt`; pemasangan ulang PyTorch CUDA memerlukan index wheel resmi `https://download.pytorch.org/whl/cu121`. Tidak ada unggah dataset atau training cloud berbayar. Run ada di `runs/jeruk11n`; checkpoint/metadata deployment di `models/best.pt` dan `models/best.json`.

Restart server setelah model tersedia. Aplikasi memeriksa metadata, checksum, task dan urutan nama kelas. Tetap lakukan evaluasi test dan jeruk/Android sendiri. Jangan menyalin skor model penerbit dataset sebagai hasil training ini.

## 6. Pengukuran dan kalibrasi

Satu jeruk diletakkan di area tengah, dengan posisi kamera dan cahaya tetap. Sistem meminta beberapa frame stabil. Tombol Catat hasil aktif setelah gate stabil; mode otomatis hanya tersedia bila kamera dan checkpoint siap.

Sesudah commit, angkat jeruk sampai seluruh gambar kosong dari deteksi selama beberapa frame. Memindahkannya sedikit ke luar kotak tengah bukan bukti jeruk sudah diganti. State menunggu pengangkatan disimpan saat restart, sehingga reconnect tidak langsung menghitung ulang.

Untuk acuan ukuran, bekukan gambar melalui Tandai dua titik acuan. Pilih dua titik dengan sentuhan/mouse atau masukkan empat koordinat X/Y melalui keyboard. Isi panjang acuan, batas ukuran dan catatan setup, lalu simpan. Batas 6/8 cm adalah nilai awal form yang harus disesuaikan dengan kebijakan/sampel kelompok.

Kalibrasi melekat pada kamera/resolusi; foto unggahan baru memakai identitas baru. Jika posisi/jarak/zoom atau setup fisik berubah, batalkan dan ulangi kalibrasi. Penanda meja belum tentu sebidang dengan lebar maksimum jeruk; bandingkan terhadap penggaris dan laporkan MAE. Tanpa acuan valid diameter tetap kosong.

## 7. Blynk

Ikuti [BLYNK_SETUP.md](BLYNK_SETUP.md), bagian paling atas, untuk widget setelah template/device siap. Pengguna sudah mengisi token lokal; API baca berhasil memverifikasi server dan V0–V14. Server sudah direstart. UI hanya menunjukkan status konfigurasi/sinkronisasi, tidak menampilkan token.

Pemeriksaan baca dapat diulang melalui `.\.venv\Scripts\python.exe scripts/check_blynk.py`. Pesan saluran belum memiliki nilai pertama adalah normal sebelum catatan pertama; ini berbeda dari pin tidak ada. Pemeriksaan tidak mengirim pengukuran contoh.

Worker mengirim telemetri setelah hasil benar-benar disimpan. Counter adalah nilai absolut. Snapshot tertunda boleh digabung ke terbaru; semua event tetap tersimpan lokal. Blynk tidak menyimpan ledger transaksi lengkap yang sama persis dengan SQLite atau menjalankan YOLO.

Tanpa token, status tetap **Blynk belum dikonfigurasi** dan catatan tidak dianggap terkirim. HTTP/timeouts tidak diklaim sukses. Widget numeric harus memperlihatkan status validitas/waktu agar nilai lama tidak disalahartikan sebagai ukuran buah baru.

## 8. Pemeriksaan yang dapat diulang

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m pip check
node --check app/static/app.js
```

Dengan server HTTP lokal di port 8000, pemeriksaan browser:

```powershell
.\.venv\Scripts\python.exe scripts/browser_check.py
```

Browser check menyesuaikan ekspektasi dengan status model dan isi riwayat. Untuk analisis/kamera uji, gunakan listener terisolasi dengan database sementara dan token Blynk kosong; opsi `--base-url` memilih listener itu. Pemeriksaan dashboard produksi yang hanya membaca tampilan/counter adalah `.\.venv\Scripts\python.exe scripts/check_live_dashboard.py`. Screenshot dan JSON tersimpan di `data/verification/`. Stub test tidak dicampur ledger proyek atau dikirim ke Blynk. `scripts/check_model_api.py` perlu gate kosong sebelum memeriksa referensi; jangan mereset state pengangkatan produksi demi menjalankan tes.

Untuk evaluasi akhir, isi salinan `configs/evaluation-template.csv` dari label manual dan hasil aktual satu baris per buah. `prediction` menerima tiga nama kelas, `tolak` atau `tidak_terdeteksi`. Jangan mengisi template dengan angka contoh lalu melaporkannya sebagai pengujian.

```powershell
.\.venv\Scripts\python.exe scripts/evaluate_results.py data/evaluation/hasil-aktual.csv
```

Script menghitung matriks 3x3 dan 3x4, akurasi dengan penolakan tetap dalam penyebut, jumlah buah per kelas, serta MAE ukuran jika nilai manual dan estimasi tersedia.

## 9. Batas bukti saat ini

23 test perilaku, browser desktop/mobile dan evaluasi model pada gambar sumber lulus. Satu catatan nyata di ledger cocok dengan 14 nilai Blynk; diameter tidak dibandingkan karena tidak valid. Uji HP fisik, ketelitian ukuran, 15 buah integrasi dan 30 buah uji masih harus dibuktikan. Lihat [ROADMAP.md](ROADMAP.md), [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md) dan [MODEL_REPORT.md](MODEL_REPORT.md).
