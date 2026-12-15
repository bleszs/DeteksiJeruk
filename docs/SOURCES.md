# Sumber dan asal kebutuhan

Dibaca/diperiksa: 14 Desember 2026. Ketentuan di dokumen akademik adalah referensi tugas; instruksi terbaru pengguna menentukan pekerjaan yang diotorisasi. Informasi web yang berubah perlu diperiksa lagi saat implementasi. Nomor versi paket dan metrik performa belum ditentukan lewat eksperimen proyek.

## Sumber primer proyek

### S01: Dokumen soal DOCX

Lokasi asli yang diberikan pengguna:

```text
C:\Users\NITRO V15\Downloads\1. Soal-Proyek-Akhir-Semester-Penyortir-Jeruk-Berbasis-Cloud-FASILKOMTI-USU.docx
```

Teks paragraf/tabel dibaca langsung dari OOXML. Bagian relevan:

- Informasi Proyek: model/judul alternatif boleh diusulkan, kamera YOLO disebut sebagai contoh, konfirmasi dosen diminta.
- A-B: warna, ukuran, servo, pencatatan terukur dan Blynk adalah rancangan hardware asli.
- C tahap 2: minimal 9 jeruk uji warna, 3 per kategori; pembacaan rata-rata dan analisis ambang/kasus salah.
- C tahap 3: minimal 9 jeruk uji ukuran dan pembandingan ukuran/kategori.
- C tahap 5: integrasi 15 jeruk berturut-turut, konsistensi data alat/cloud, bukti dashboard serta offline.
- C tahap 6: minimal 30 jeruk, 10 per kategori; akurasi, confusion matrix 3x3, analisis kesalahan.
- D-E: BAB 1-6, kode, screenshot, pembagian kerja, presentasi sekitar 10 menit, video maksimal 3 menit bila ada, pengumpulan saat UAS. Tanggal kalender UAS tidak diberikan dalam teks yang dibaca.

### S02: Materi PPTX

```text
C:\Users\NITRO V15\Downloads\15. MODIL 15- Penyortir-Jeruk-ESP32-Warna-+-Ukuran,-Otomatis-&-Terukur.pptx
```

Teks semua 14 slide dibaca langsung dari OOXML. Slide 2/8 menekankan satu jeruk, satu pengukuran, satu keputusan; slide 10 meminta kalibrasi terhadap mistar; slide 12 menekankan data tampil sama dengan yang dipakai memutuskan; slide 14 membahas kalibrasi dan uji 30 jeruk.

Pada slide 7 Blynk disebut opsional dalam contoh setup, sedangkan DOCX secara jelas meminta Blynk dan uji cloud. Baseline proyek mempertahankan Blynk dan mengikuti kebutuhan cloud pada soal. Angka contoh ambang diameter pada slide bukan hasil kalibrasi kelompok.

Gambar/diagram tertanam tidak dianalisis secara menyeluruh. Tidak membuat klaim detail visual slide di luar teks yang diekstrak.

### Pernyataan pengguna

- Meminta full software dan kamera HP fisik, tanpa ESP32 karena biaya.
- Menyatakan penggunaan YOLO sudah dikonfirmasi ke dosen.
- Menentukan warna hijau, kuning bercampur hijau, dan oranye.
- Mengizinkan pengerjaan memakai Markdown sebagai pengarah agar fokus dan tidak mengarang.
- Menyebut Android, Acer Nitro/Lenovo Legion 5 Pro, tenggat dekat tanpa tanggal pasti, belum punya dataset dan akan membeli jeruk percobaan.
- Meminta pencarian dataset publik yang sesuai.

Pernyataan ini bukan alasan untuk mengarang identitas anggota, NIM, tanggal akhir, GPU Legion atau isi persetujuan dosen lainnya.

## Referensi teknis resmi

| ID | Sumber | Dipakai untuk |
| --- | --- | --- |
| S03 | [YOLO11](https://docs.ultralytics.com/models/yolo11/) | Nama checkpoint, task, varian dan kemampuan model |
| S04 | [Daftar model Ultralytics](https://docs.ultralytics.com/models/) | Membedakan YOLO11 baseline dari keluarga lebih baru |
| S05 | [Ekspor model](https://docs.ultralytics.com/modes/export/) | Kemungkinan ONNX pada tahap pengembangan, bukan kewajiban MVP |
| S06 | [YOLO dataset format](https://docs.ultralytics.com/datasets/detect/) | Format box, ID kelas dan konfigurasi dataset |
| S07 | [Training custom data](https://docs.ultralytics.com/modes/train/) | Fine-tuning, checkpoint dan pencatatan run |
| S08 | [Blynk.Console](https://docs.blynk.io/en/blynk.console/console-overview) | Blynk sebagai aplikasi dashboard web |
| S09 | [Device HTTPS API](https://docs.blynk.io/en/blynk.cloud/device-https-api) | Pengiriman telemetri dari program |
| S10 | [Batch update](https://docs.blynk.io/en/blynk.cloud/device-https-api/update-multiple-datastreams-api) | Rencana pembaruan beberapa datastream |
| S11 | [Blynk pricing](https://www.blynk.io/pricing) | Paket gratis dan keterbatasannya |
| S12 | [Blynk limits](https://docs.blynk.io/en/blynk.console/limits) | Batas fitur/API yang perlu dicek pada akun |
| S13 | [MDN getUserMedia](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia) | Izin kamera dan secure context HTTPS |
| S14 | [OpenCV inRange/HSV](https://docs.opencv.org/4.x/da/d97/tutorial_threshold_inRange.html) | Dasar masking warna; bukan pengganti YOLO yang disembunyikan |

## Sumber dataset dan lisensi

| ID | Sumber | Hasil pemeriksaan |
| --- | --- | --- |
| S15 | [buah jeruk](https://universe.roboflow.com/tugas-mata-kuliah-deep-learning/buah-jeruk-ufe2l) | Kandidat utama; tiga nama kelas cocok, CC BY 4.0 pada halaman |
| S16 | [buah jeruk versi 1](https://universe.roboflow.com/tugas-mata-kuliah-deep-learning/buah-jeruk-ufe2l/dataset/1) | Versi ekspor dan format; belum ada arsip lengkap lokal |
| S17 | [fruit-detect BANGKIT](https://universe.roboflow.com/bangkit-2wmvx/fruit-detect-djncd) | Kandidat cadangan; memuat kelas non-target |
| S18 | [Orange Ripeness](https://universe.roboflow.com/rafis-workspace-9tp3d/orange-ripeness) | Ditolak sebagai utama: rotten bukan setengah matang |
| S19 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Rujukan atribusi dari lisensi yang dicantumkan penerbit |

Pemeriksaan sumber bukan audit keseluruhan data atau jaminan angka performa penerbit berlaku pada proyek. Lihat `DATASET_RESEARCH.md` untuk batas peninjauan dan `DATASET.md` untuk audit sebelum training.
