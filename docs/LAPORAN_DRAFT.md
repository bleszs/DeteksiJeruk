# Draf laporan proyek JerukDeteksi

**Status:** draf berdasarkan implementasi nyata. Identitas kelompok, hasil pengujian HP/jeruk fisik, screenshot Blynk dan pembagian kerja anggota belum diisi. Draf ini tidak menyatakan seluruh penugasan sudah selesai.

Judul: **Sistem Klasifikasi Warna Kematangan dan Estimasi Ukuran Jeruk Berbasis Kamera Smartphone, YOLO11n, dan Blynk Cloud dengan Simulasi Penyortiran**.

Mata kuliah: Cloud Computing, S1 Ilmu Komputer, FASILKOMTI Universitas Sumatera Utara. Dosen pengampu mengikuti dokumen soal. Nama kelompok, anggota dan NIM: **diisi oleh kelompok**.

## BAB 1 — Pendahuluan

### Latar belakang

Proyek tugas awal mengusulkan penyortiran jeruk berdasarkan warna dan ukuran dengan ESP32, sensor, servo dan Blynk. Kelompok memilih model alternatif berbasis kamera smartphone karena keterbatasan biaya komponen elektronik. Pengguna telah menyatakan penggunaan YOLO dikonfirmasi ke dosen. Sistem dibangun sebagai perangkat lunak yang membaca citra buah nyata, mencatat keputusan dan mengirim telemetri ke cloud; gerakan ke wadah digambarkan sebagai simulasi.

### Rumusan masalah

1. Bagaimana menghubungkan kamera Android ke aplikasi laptop tanpa ESP32?
2. Bagaimana melatih detector untuk tiga kelas warna kulit dan menolak hasil yang tidak cukup meyakinkan?
3. Bagaimana mengestimasi diameter melalui kalibrasi gambar dan menghindari angka fisik yang tidak valid?
4. Bagaimana menjaga satu buah satu catatan serta konsistensi pencatatan lokal dan Blynk ketika jaringan terganggu?

### Tujuan dan manfaat

Membangun prototipe perangkat lunak yang dapat didemonstrasikan dan diuji dengan data nyata, memisahkan inferensi lokal dari layanan cloud, serta menyediakan catatan yang dapat diekspor dan ditelusuri. Pendekatan menggunakan perangkat HP/laptop yang sudah tersedia dan tidak memerlukan pembelian sensor/servo.

### Batasan

Satu jeruk pada satu waktu, posisi kamera tetap, latar sederhana dan cahaya merata. Tiga kategori mengacu pada warna kulit: hijau, kuning bercampur hijau, dan oranye. Sistem tidak mengukur gula, berat, penyakit atau kondisi bagian dalam buah. Diameter merupakan estimasi proyeksi melalui kalibrasi, bukan pengukuran tiga dimensi. Penyortiran fisik tetap manual; servo dalam tampilan adalah simulasi.

## BAB 2 — Dasar teori

### Kamera browser dan inferensi lokal

Browser memakai `getUserMedia` setelah izin operator. Akses dari HP menggunakan HTTPS yang dipercaya perangkat. Frame dikompresi dan dikirim ke laptop; preview lokal tidak berarti setiap frame video dianalisis. [Rujukan API kamera](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia).

### YOLO11n dan pembelajaran transfer

YOLO11n digunakan untuk object detection, menghasilkan bounding box, kelas dan confidence. Checkpoint bawaan menjadi inisialisasi dan dilatih ulang untuk tiga label proyek. Model generik yang mengenali objek jeruk tidak langsung memiliki label tiga tingkat warna proyek. Confidence merupakan skor prediksi, bukan akurasi pengujian. [Rujukan YOLO11](https://docs.ultralytics.com/models/yolo11/), [training](https://docs.ultralytics.com/modes/train/).

### Warna dan estimasi ukuran

Mask HSV pada crop deteksi membantu memisahkan area kulit untuk rata-rata RGB dan kontur; ini bukan pengganti classifier YOLO. Rata-rata RGB tidak dihitung dari seluruh gambar agar latar tidak mendominasi. [Rujukan HSV/masking](https://docs.opencv.org/4.x/da/d97/tutorial_threshold_inRange.html).

Jika panjang acuan `L_cm` menempati `L_px`, skala gambar adalah `s=L_px/L_cm`. Estimasi diameter `D_cm=D_px/s`. Skala hanya berlaku pada setup/bidang yang sesuai. Perbedaan tinggi penanda meja dan bidang lebar buah menimbulkan error perspektif; kalibrasi harus diuji terhadap diameter manual.

### Cloud dan Blynk

Blynk menerima telemetri dari program laptop melalui HTTPS API. Dashboard menampilkan hasil terbaru, counter dan status. SQLite menyimpan ledger lengkap; cloud bukan tempat inferensi YOLO pada rancangan ini. Riwayat/retensi cloud mengikuti paket akun. [Rujukan Blynk HTTPS](https://docs.blynk.io/en/blynk.cloud/device-https-api).

## BAB 3 — Perancangan

### Diagram blok

```mermaid
flowchart LR
    A[Kamera Android] -->|HTTPS| B[FastAPI di laptop]
    B --> C[YOLO11n tiga kelas]
    C --> D[Mask RGB dan estimasi diameter]
    D --> E[Gate stabil dan keputusan]
    E --> F[(SQLite)]
    E --> G[Simulasi wadah pada web]
    F --> H[Worker telemetri]
    H --> I[Blynk Cloud]
```

### Alur sortir

Pasangkan perangkat → aktifkan kamera → letakkan satu jeruk pada area ukur → analisis beberapa frame → tunggu kestabilan → simpan satu keputusan → tampilkan wadah simulasi → kirim snapshot cloud → tunggu jeruk diangkat → siap buah berikutnya.

Event UUID unik dan constraint database mencegah hitung ganda ketika request dikirim ulang. Analisis terkait client/frame dan memiliki masa berlaku. State menunggu pengangkatan disimpan agar restart tidak langsung menghitung objek yang sama lagi. Ukuran tidak mengubah wadah warna; matang kecil tetap masuk wadah matang dan beratribut kecil.

### Tabel pengganti wiring

| Jalur software | Muatan |
| --- | --- |
| HP → API analisis | Gambar, identitas kamera/resolusi, waktu capture |
| Layanan inferensi → keputusan | Kotak, kelas, confidence, versi model |
| Pengukuran → keputusan | RGB valid, diameter atau null, kalibrasi |
| Keputusan → ledger | ID event, waktu, kelas/status, wadah simulasi |
| Ledger → Blynk | Snapshot hasil dan counter absolut V0–V14 |

Tidak ada tabel pin GPIO atau foto rangkaian fisik dalam versi software. Penyesuaian ini dijelaskan sebagai bagian model alternatif, bukan dibuat seolah-olah rangkaian telah dirakit.

### Dataset dan kalibrasi

Dataset publik CC BY 4.0 dari Roboflow dipertahankan sebagai sumber. Dari 1.458 gambar sumber, baseline setelah penyaringan dan review menggunakan 886 gambar: 614 train, 178 validasi, 94 test. Label diremap ke 0 mentah, 1 setengah_matang, 2 matang. Pengelompokan kemiripan/flip mengurangi kebocoran gambar, tetapi tidak membuktikan identitas buah fisik berbeda. Rincian ada di [dataset card](DATA_CARD.md).

## BAB 4 — Implementasi

Kode sumber dijelaskan melalui modul, bukan listing palsu `.ino`:

| Modul | Fungsi |
| --- | --- |
| `app/main.py` | API, pairing, upload, gate stabil, commit, capture dan ekspor |
| `app/vision.py` | Validasi gambar/checkpoint, YOLO, mask RGB dan estimasi ukuran |
| `app/storage.py` | Transaksi SQLite, idempotensi, riwayat dan snapshot konsisten |
| `app/cloud.py` | Pengiriman Blynk serialized, retry dan redaksi error |
| `app/static/` | Antarmuka Android/laptop, kamera dan simulasi |
| `scripts/` | Akuisisi/audit data, training, evaluasi dan sertifikat lokal |

Environment aplikasi dan training dipisahkan. Baseline training menggunakan RTX 2050 melalui CUDA; aplikasi dapat melakukan inferensi CPU. Versi paket sebenarnya tercatat dalam lockfile masing-masing dan metadata model. Input model, seed, hash audit/dataset/checkpoint disimpan untuk penelusuran.

Hasil cloud dikirim setelah transaksi lokal selesai. Counter dikirim sebagai nilai absolut; retry tidak menambah jumlah. Ketika internet putus tetapi LAN tetap berjalan, ledger tetap menerima hasil. Ketika jalur HP–laptop putus, inferensi baru berhenti. HTTPS tunnel internet tidak dipakai sebagai bukti offline LAN.

## BAB 5 — Pengujian dan analisis

### Bukti software yang sudah tersedia

22 test otomatis menguji auth/origin, model belum siap, input rusak, nilai null tanpa kalibrasi, multi-object, penolakan confidence, event ganda, analisis usang/ownership, gate setelah restart, retry/lock worker cloud terisolasi, ZIP tidak aman, dan evaluator yang menghitung penolakan dalam penyebut.

Browser desktop 1440px dan viewport mobile 390px telah diperiksa dengan model siap untuk pairing, upload/analisis, navigasi, akses keyboard dan overflow. Kamera start/stop diuji dengan sumber uji browser, bukan kamera Android fisik. Token/server dan V0–V14 pada akun Blynk nyata berhasil diperiksa melalui API baca; pengiriman pengukuran dan screenshot dashboard nyata belum dibuktikan. Retry cloud diuji dengan mock terisolasi.

### Hasil model

Training 30 epoch pada RTX 2050 menghasilkan checkpoint kustom dengan input 416. Evaluasi 94 gambar test sumber menghasilkan 93 keputusan benar dan 1 penolakan (98,94%), precision detector 99,30%, recall 100%, mAP50 100% dan mAP50–95 75,90%. Angka berasal dari `data/evaluation/source-baseline/metrics.json`, dirinci dalam [MODEL_REPORT.md](MODEL_REPORT.md). Kurasi warna jelas dan identitas buah yang tidak diketahui membatasi kesimpulan; skor dapat optimistis. Evaluasi gambar sumber terpisah dari 30 buah fisik yang diminta tugas dan tidak menjadi klaim akurasi kamera kelompok.

### Pengujian lapangan yang masih diperlukan

| Uji | Sampel | Status draf |
| --- | --- | --- |
| Warna | Minimal 9 buah, 3 per kelas | Belum ada data jeruk kelompok |
| Ukuran | Minimal 9 buah berbeda ukuran | Belum ada pembandingan diameter manual |
| Integrasi | 15 jeruk berurutan | Belum dibuktikan pada perangkat fisik/cloud |
| Akurasi akhir | 30 buah baru, 10 per kelas | Belum dilakukan |
| Offline LAN | HP tetap menjangkau laptop, internet putus | Belum diuji pada HP |

Akurasi end-to-end = benar / seluruh buah uji × 100%. Penolakan dan tidak terdeteksi tetap masuk penyebut. Matriks 3×3 menampilkan prediksi tiga kelas; tambahkan kolom tolak untuk matriks 3×4 sehingga semua sampel terwakili. MAE diameter hanya dihitung untuk estimasi valid, dengan jumlah invalid tetap dilaporkan.

### Sumber kesalahan yang perlu dianalisis dengan data

Hipotesis awal: cahaya/white balance mengubah warna; pose dan jarak memengaruhi ukuran; domain kebun dan label publik berbeda dari jeruk meja kelompok. Ini hipotesis, bukan tiga kesalahan terbesar yang sudah terukur. Pilih kesalahan terbesar dari log/foto pengujian aktual, lalu jelaskan solusi dan hasil perbaikannya.

## BAB 6 — Penutup

Kesimpulan sementara: jalur aplikasi dan alat eksperimen sudah diimplementasikan; prototipe memisahkan kamera, inferensi, pengukuran, ledger dan cloud. Kesimpulan tentang akurasi, ketelitian ukuran, keberhasilan Blynk dan pemenuhan demo fisik menunggu bukti pengujian yang disebutkan.

Saran awal: tambah foto jeruk/Android milik kelompok, perbaiki anotasi ambigu, ukur error perspektif, dan pertimbangkan inferensi browser hanya setelah baseline ini tervalidasi. Jangan menulis saran seolah-olah fitur yang belum ada sudah dibuat.

## Lampiran yang harus dilengkapi

Identitas/NIM dan pembagian kerja nyata anggota; kode program; data card dan atribusi lisensi; konfigurasi/hash model; tabel hasil manual; screenshot Blynk tanpa token; foto setup HP; link video demo maksimal 3 menit jika tersedia; panduan instalasi/run dan batas sistem.
