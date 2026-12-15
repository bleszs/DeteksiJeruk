# JerukDeteksi

Proyek klasifikasi warna kulit dan estimasi ukuran jeruk menggunakan kamera HP fisik, YOLO11n, dan Blynk Cloud. Tidak menggunakan ESP32, sensor elektronik tambahan, atau servo fisik.

**Target terbaru:** Google Colab untuk training, ONNX/Render untuk inferensi, Supabase untuk ledger/foto privat, Vercel untuk dashboard, dan Blynk untuk telemetri. Model ONNX dari baseline laptop sudah diekspor dan diperiksa pada 94 gambar sumber tanpa perbedaan prediksi di luar toleransi. Satu catatan lama sudah dipindahkan ke Supabase tanpa mengubah ID/counter. Training Colab dan publikasi hosting masih memerlukan run/akses akun nyata; belum diklaim online. Lihat [panduan cloud lengkap](docs/CLOUD_DEPLOY.md), [status implementasi](docs/IMPLEMENTATION_STATUS.md) dan [hasil model sumber](docs/MODEL_REPORT.md).

Notebook: [JerukDeteksi_Colab.ipynb](notebooks/JerukDeteksi_Colab.ipynb). Paket input dataset dibuat oleh `scripts/prepare_colab.py` di `data/colab/jeruk-colab-input.zip`. Output notebook kosong sampai benar-benar dijalankan di Colab. Model deployment awal tetap dicatat berasal dari training laptop.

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
    HP[Browser kamera Android / dashboard Vercel] -->|HTTPS proxy satu origin| APP[API FastAPI Render]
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

1. Buat widget dashboard Blynk sesuai panduan pemula; template, pin dan token sudah siap.
2. Coba foto jeruk kelompok di aplikasi laptop, catat hasil stabil, cocokkan ID/counter di Blynk.
3. Percayai CA lokal pada Android dan buktikan kamera HP lewat HTTPS.
4. Kalibrasi pada posisi kamera tetap, bandingkan estimasi diameter dengan penggaris.
5. Jalankan 9 uji warna, 9 uji ukuran, 15 buah integrasi dan 30 buah baru untuk evaluasi akhir.
6. Lengkapi laporan dan video dengan hasil nyata. Skor test sumber tidak menggantikan uji fisik.
