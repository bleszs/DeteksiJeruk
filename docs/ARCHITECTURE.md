# Arsitektur MVP

## Target cloud terbaru (D010)

Deployment utama yang diuji memakai Vercel (web operator dan proxy API), Railway (FastAPI satu worker dan YOLO11n ONNX CPU), PostgreSQL/Storage Supabase (data persisten dan foto privat), serta Blynk sebagai monitor ringkas. Colab menjadi tempat training/evaluasi/ekspor. Detail setup pada [CLOUD_DEPLOY.md](CLOUD_DEPLOY.md). Bagian laptop/SQLite berikut mendokumentasikan baseline cadangan.

Proxy Vercel mempertahankan cookie satu origin dan menambahkan secret server ke API Railway. Origin dashboard diizinkan secara eksplisit; kode akses kelompok minimal 16 karakter. Semua sesi, gate, analisis, kalibrasi, ledger dan high-water mark Blynk memakai schema privat PostgreSQL. Connection pool dibatasi tiga koneksi; advisory lock sesi mencegah dua pengirim Blynk. Gunakan Supabase Session pooler 5432. Runtime cloud tidak menggunakan SQLite sementara atau menginstal PyTorch.

Frame browser cloud dibatasi 3 MiB. Koleksi foto cloud diunggah ke bucket privat Storage; gambar deteksi tidak disimpan otomatis. Internet wajib untuk mode cloud. Bukti satu event lama dipindahkan dengan ID dan acknowledgement tetap sama tidak dianggap eksperimen buah baru atau hasil training Colab.

Status: rancangan inti diimplementasikan pada `app/main.py`, `storage.py`, `vision.py` dan `cloud.py`. Model kustom terlatih telah dimuat dan diuji melalui API; akses baca token/pin Blynk terverifikasi. Kamera HP fisik, ketelitian ukuran dan alur banyak buah masih memerlukan bukti.

## Komponen

| Komponen | Tanggung jawab | Lokasi awal |
| --- | --- | --- |
| Web responsif | Pairing sesi, kamera, ROI, hasil, simulasi, riwayat | Browser HP/laptop |
| FastAPI | Halaman satu origin, validasi input, API dan sesi | Laptop |
| Layanan inferensi | Muat checkpoint YOLO11n kustom, verifikasi kelas, prediksi | Laptop |
| Layanan ukur | Mask kulit, RGB, kontur, estimasi ukuran | Laptop |
| SQLite | Catatan keputusan, sesi, kalibrasi dan outbox | Laptop |
| Worker Blynk | Snapshot telemetri dan retry tanpa menggandakan counter | Laptop |
| Blynk | Cloud telemetri dan dashboard | Layanan eksternal |

Tidak perlu frontend framework, cloud database kedua, WebRTC, atau video streaming penuh pada MVP. Kirim frame terkompresi secara terbatas; preview lokal HP tetap berjalan. Batasi satu permintaan inferensi aktif per sesi, abaikan respons yang sudah usang, dan ukur latensi sebelum menetapkan frekuensi capture.

## Model dan pipeline pengukuran

1. Validasi sesi, tipe/ukuran file, resolusi, serta identitas frame.
2. Dekode gambar, normalkan orientasi, simpan transformasi koordinat.
3. Verifikasi checkpoint kustom dan pemetaan kelas saat startup.
4. Jalankan YOLO, terapkan confidence/NMS sesuai konfigurasi yang dicatat.
5. Hanya satu jeruk dalam area ukur yang boleh menghasilkan kandidat keputusan.
6. Buat mask kulit pada area deteksi untuk RGB/kontur. Kotak YOLO saja berisi latar dan bukan mask ukuran yang akurat.
7. Estimasikan diameter dari kontur dan profil kalibrasi, dengan kualitas ukur yang tercatat.
8. Agregasikan beberapa frame stabil. Satu frame keputusan dipilih; nilai klasifikasi, RGB, dan ukuran yang disimpan harus merujuk frame itu, sedangkan agregasi hanya menguji stabilitas.
9. Commit event dan outbox secara atomik. UI menampilkan catatan hasil commit; Blynk menerima snapshot hasil yang sama.

Jika mask gagal tetapi klasifikasi valid, simpan RGB/diameter `null` dan alasan kualitas. Jangan menampilkan nilai ukuran lama sebagai milik jeruk baru. Kalibrasi invalid memblokir klaim diameter cm, bukan memaksa angka perkiraan.

Implementasi RGB memakai piksel HSV pada patch tengah 60% crop untuk mengurangi cabang/latar yang menyatu dengan kontur. Patch tidak digunakan sebagai batas diameter. Jika patch tidak cukup berisi warna kulit, kontur kulit yang lolos kualitas dapat menjadi fallback RGB. Metode dicatat pada `rgb_method`; validitas kontur diameter dicatat terpisah pada `diameter_mask_status`. Kedua nilai tetap dapat null bila tidak memenuhi kualitas.

## State machine satu jeruk

Diagram berikut menjelaskan fase konseptual. Pada implementasi awal, fase penolakan direpresentasikan oleh payload `status=rejected`/`decision_status=rejected` dengan gate stabil yang sama; bukan kelas YOLO keempat atau string state persisten terpisah.

```mermaid
stateDiagram-v2
    [*] --> WAITING
    WAITING --> OBSERVING: satu jeruk dalam ROI
    OBSERVING --> WAITING: objek hilang sebelum stabil
    OBSERVING --> COMMITTING: kandidat valid stabil
    OBSERVING --> REJECTING: objek menetap namun ambigu atau tidak valid
    REJECTING --> COMMITTING: event penolakan dengan alasan
    COMMITTING --> WAIT_REMOVAL: simpan event satu kali
    COMMITTING --> COMMITTING: retry ID yang sama saat respons hilang
    WAIT_REMOVAL --> WAITING: ROI kosong stabil
```

Jangan mengembalikan state ke `WAITING` hanya karena timeout, perubahan kecil posisi, atau reconnect. Simpan state sesi yang diperlukan agar objek yang sama tidak langsung dihitung lagi setelah restart/reconnect. Parameter stabilitas/empty-window dipilih melalui validasi, bukan dianggap nilai final pada fase ini. Penolakan multi-object dicatat sebagai kejadian kualitas, tidak dianggap dua buah tersortir.

## Kontrak API implementasi awal

Semua endpoint selain bootstrap health/pairing memakai sesi/pairing terotorisasi. Nilai batas file, timeout, dan rate limit ditentukan dalam implementasi dan dicatat di konfigurasi.

| Endpoint | Tujuan | Aturan penting |
| --- | --- | --- |
| `GET /api/health` | Status layanan dan kesiapan model | Tidak membocorkan path rahasia/token |
| `POST /api/pair` | Pasangkan HP dengan sesi laptop | Kode singkat berumur terbatas, bukan akun Blynk |
| `POST /api/analyze` | Analisis frame tanpa menaikkan counter | Mengembalikan analysis ID terikat sesi/frame dan masa berlaku |
| `POST /api/events` | Commit hasil analisis milik server | Gunakan analysis ID dan event ID; jangan percaya label/RGB kiriman client |
| `GET /api/events` | Riwayat terhalaman | Hanya sesi yang diizinkan |
| `GET /api/events.csv` | Ekspor catatan asli | Tanpa token, data mock, atau formula CSV berbahaya |
| `POST /api/calibrations` | Simpan profil pengukuran | Versi, kamera, resolusi, setup dan hasil validasi |
| `GET /api/status` | Kesiapan model, cloud, counter dan kalibrasi | Cookie sesi wajib; tidak mengungkap token |
| `GET /api/local-pairing` | Kode pairing privat pada laptop | Hanya loopback dan hostname localhost |
| `POST /api/captures` | Simpan foto berlabel manual | Tidak menambah counter; box wajib direview |
| `DELETE /api/calibrations/current` | Batalkan skala saat setup berubah | Nilai cm menunggu kalibrasi baru |

Jika model belum siap, `/api/analyze` mengembalikan status eksplisit `model_not_ready` tanpa kelas/confidence palsu. Mode capture dataset dapat bekerja terpisah dari inferensi.

## Skema catatan inti

| Kelompok | Field dan ketentuan |
| --- | --- |
| Identitas | `event_id` UUID unik, `session_id`, `sequence` urutan server, `fruit_id` opsional |
| Waktu | `captured_at` dari perangkat, `committed_at` dari server; simpan UTC, tampil Asia/Jakarta |
| Model | `model_version`, `model_sha256`, `class_id`, `class_name`, `confidence`, `decision_status` |
| Gambar | `frame_id`, `bbox_xyxy`, `image_width`, `image_height`, `mask_status` |
| Ukuran | `rgb_mean` atau `null`, `diameter_cm` atau `null`, `size_class` atau `null`, `calibration_id`, alasan invalid |
| Keputusan | `virtual_bin`, `simulated_servo_angle_deg`, `actuator_mode=simulation`, `rejection_reason` |
| Sinkronisasi | `cloud_status`, `cloud_snapshot_sequence`, `last_attempt_at`, `last_error_code` tanpa rahasia |

Simpan data mentah pengujian/ground truth terpisah dari prediksi agar label asli tidak tertimpa hasil model. Gambar disimpan lokal hanya pada mode dataset/dokumentasi yang dipilih operator, dengan path terkelola dan metadata yang dapat ditelusuri.

## Persistensi dan sinkronisasi

Satu transaksi menyimpan event unik, pembaruan ringkasan sesi, state `WAIT_REMOVAL`, dan penanda outbox. Constraint `event_id` memastikan retry identik tidak menggandakan jumlah; payload berbeda untuk ID sama ditolak.

Worker tunggal mengirim **snapshot terbaru** dengan nomor urut monoton. Counter Blynk selalu dikirim sebagai nilai absolut, tidak di-increment lewat retry. Snapshot lama yang belum terkirim boleh digabung ke yang terbaru; catatan per buah tetap utuh di SQLite. Snapshot aktif diselesaikan/retry sebelum snapshot lebih baru diproses, dan permintaan lama tidak dijalankan paralel. Timeout ambigu harus direkonsiliasi dengan snapshot terbaru sebelum status sinkron dianggap berhasil. Blynk bukan database transaksi; kesesuaian akhir perlu diuji.

## HTTPS dan kondisi koneksi

- Browser meminta kamera belakang melalui `getUserMedia`, dengan izin eksplisit.
- `localhost` di HP merujuk HP sendiri. HTTP ke IP laptop tidak memenuhi rancangan akses kamera aman.
- Demo online: HTTPS endpoint/tunnel yang terproteksi dapat diteruskan ke aplikasi laptop. Belum disiapkan/publikasikan pada fase ini.
- Demo tanpa internet: gunakan HTTPS lokal dengan sertifikat yang dipercaya HP dan koneksi LAN tetap aktif. Langkah konfigurasi mengikuti perangkat yang benar-benar dipakai.
- HTTPS tunnel yang bergantung internet tidak menjadi bukti offline LAN.
- Jika HP kehilangan koneksi laptop, tampilkan status putus dan hentikan keputusan baru. Preview kamera yang masih terlihat bukan bukti inferensi masih berjalan.
- Jika hanya Blynk/internet yang putus, aplikasi laptop tetap memproses dan menyimpan; cloud ditandai tertunda.

## Struktur kode yang direncanakan

```text
app/
  main.py
  api/
  services/       # inference, measurement, counting, cloud sync
  storage/        # schema, migrations, repository
  static/         # HTML, CSS, JavaScript
configs/          # konfigurasi non-rahasia
scripts/          # validasi dataset, training, evaluasi
tests/            # test perilaku penting
data/             # foto, SQLite, ekspor; tidak masuk version control
models/           # checkpoint dan metadata; artefak besar terkelola
```

Struktur folder di atas tetap arah pengembangan. Pada iterasi awal, service/storage dipisah sebagai modul `vision.py`, `cloud.py`, dan `storage.py` di dalam `app/` agar struktur kecil mudah dijalankan. `app/main.py` menyatukan API; `static/`, `scripts/`, `tests/` dan `configs/` sudah dibuat. Token dan sertifikat privat tidak masuk version control. Tentukan lisensi kode proyek secara terpisah; jangan mengasumsikan lisensi dependency/model otomatis sama dengan kode sendiri.
