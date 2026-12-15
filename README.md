# JerukDeteksi

Proyek klasifikasi warna kulit dan estimasi ukuran jeruk menggunakan kamera HP fisik, YOLO11n, dan Blynk Cloud. Tidak menggunakan ESP32, sensor elektronik tambahan, atau servo fisik.

**Aplikasi cloud aktif:** https://deteksijeruk-cloud.vercel.app — dashboard Vercel, backend YOLO11n ONNX di Railway, PostgreSQL/Storage Supabase dan Blynk. Render diganti Railway setelah permintaan service Free ditolak dengan HTTP 402. Login publik, riwayat/CSV, inferensi dan dashboard 1440/390 px telah diuji setelah server lokal dihentikan. Satu catatan lama dipertahankan. Model aktif masih baseline laptop. ZIP hasil training Colab sudah diterima dan parity lokal lulus 94/94 setelah koreksi NMS; keputusan sumber Colab 87/94, baseline laptop 93/94. Pembandingan pada jeruk fisik masih diperlukan sebelum mengganti model aktif. Lihat [Railway](docs/RAILWAY.md), [bukti cloud](docs/CLOUD_STATUS.md) dan [hasil model sumber](docs/MODEL_REPORT.md).

Notebook: [JerukDeteksi_Colab.ipynb](notebooks/JerukDeteksi_Colab.ipynb). Paket input dataset dibuat oleh `scripts/prepare_colab.py` di `data/colab/jeruk-colab-input.zip`. Notebook yang dibagikan tetap tidak memuat output hasil run pengguna. ZIP hasil Colab sudah tersimpan privat dan terverifikasi; lihat [panduan Colab](docs/COLAB.md) dan [audit pekerjaan](docs/AUDIT_MVP.md). Model deployment awal tetap dicatat berasal dari training laptop.

Mode lokal cadangan, jalankan dari PowerShell pada folder proyek:

```powershell
.\.venv\Scripts\python.exe run.py
```

Buka `http://127.0.0.1:8000` pada laptop. Untuk kamera Android, ikuti [panduan HTTPS dan menjalankan proyek](docs/RUNBOOK.md); HTTP IP laptop tidak cukup.

## Kesepakatan proyek

- Pengguna menyatakan pendekatan tanpa ESP32 dengan YOLO sudah dikonfirmasi ke dosen.
- Tiga kelas: `mentah` (hijau), `setengah_matang` (kuning bercampur hijau), dan `matang` (oranye).
- Istilah kematangan mengacu pada tampilan kulit; bukan pengukuran kadar gula atau bagian dalam buah.
- Pemindahan ke wadah divisualisasikan melalui simulasi. Jeruk nyata dipindahkan manual.
- Blynk dipertahankan sebagai layanan cloud sesuai dokumen tugas. Penerimaan detail pengganti servo, wiring, dan format penyerahan dicatat terpisah dari persetujuan YOLO.

## Rancangan awal

```mermaid
flowchart LR
    HP[Browser kamera Android / dashboard Vercel] -->|HTTPS proxy satu origin| APP[API FastAPI Railway]
    APP --> YOLO[YOLO11n ONNX tiga kelas]
    YOLO --> RESULT[Warna, estimasi ukuran, keputusan]
    RESULT --> DB[(Supabase PostgreSQL dan acknowledgement)]
    RESULT --> UI[Tampilan HP dan simulasi wadah]
    DB -->|HTTPS API| CLOUD[Blynk Cloud]
    CLOUD --> MONITOR[Dashboard web atau aplikasi Blynk]
```

Baseline awal dilatih pada RTX 2050 laptop; notebook Colab disiapkan sebagai jalur training berikutnya. Runtime cloud tidak menginstal PyTorch/Ultralytics, hanya ONNX Runtime CPU. Mode lokal masih tersedia. Model Android dan spesifikasi Legion belum diketahui.

## Peta dokumen

| Dokumen | Tujuan |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Aturan untuk agen yang mengerjakan repository |
| [PRD.md](PRD.md) | Lingkup, kebutuhan, dan kriteria penerimaan |
| [Arsitektur](docs/ARCHITECTURE.md) | Komponen, kontrak data, HTTPS, dan batas offline |
| [Dataset](docs/DATASET.md) | Label, pengambilan foto, training, dan pencegahan kebocoran data |
| [Riset dataset publik](docs/DATASET_RESEARCH.md) | Kandidat terverifikasi di halaman sumber dan batas pemeriksaan |
| [Blynk](docs/BLYNK.md) | Peran cloud, virtual pin, token, dan sinkronisasi |
| [Blynk untuk pemula](docs/BLYNK_SETUP.md) | Langkah saat ini: membuat widget setelah device dan token siap |
| [Kamera dan kalibrasi cm](docs/CAMERA_CALIBRATION.md) | Langkah membuka kamera HP/laptop, membuat estimasi diameter, dan melihat V3 di Blynk |
| [Deployment cloud](docs/CLOUD_DEPLOY.md) | Colab, ONNX, Supabase, Render, Vercel dan pengujian akun |
| [Data card](docs/DATA_CARD.md) | Sumber CC BY 4.0, kurasi 886 gambar dan batas dataset |
| [Hasil model](docs/MODEL_REPORT.md) | Konfigurasi training, metrik aktual dan keterbatasan |
| [Rencana uji](docs/TEST_PLAN.md) | Cara membuktikan fitur dan akurasi |
| [Roadmap](docs/ROADMAP.md) | Urutan kerja dan status sebenarnya |
| [Keputusan](docs/DECISIONS.md) | Alasan pemilihan teknologi dan asumsi terbuka |
| [Sumber](docs/SOURCES.md) | Asal kebutuhan dan referensi resmi |
| [Panduan menjalankan](docs/RUNBOOK.md) | Instalasi, kamera Android, HTTPS, dataset, training dan cloud |
| [Status implementasi](docs/IMPLEMENTATION_STATUS.md) | Hasil pemeriksaan software dan hal yang belum terbukti |

## Langkah pengerjaan berikutnya

1. Selesaikan training/evaluasi/ekspor Colab, lalu periksa ZIP hasil sebelum mengganti model cloud.
2. Coba foto jeruk kelompok di dashboard Vercel, catat hasil stabil, cocokkan ID/counter di Blynk.
3. Pratinjau kamera Android sudah dikonfirmasi pengguna pada domain Vercel. Uji penghentian kamera, analisis buah fisik, dan kalibrasi cm; CA lokal hanya untuk mode laptop cadangan.
4. Kalibrasi pada posisi kamera tetap, bandingkan estimasi diameter dengan penggaris.
5. Jalankan 9 uji warna, 9 uji ukuran, 15 buah integrasi dan 30 buah baru untuk evaluasi akhir.
6. Lengkapi laporan dan video dengan hasil nyata. Skor test sumber tidak menggantikan uji fisik.
