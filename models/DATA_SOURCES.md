# Sumber model dan data

Checkpoint deployment proyek adalah `best.pt` beserta metadata `best.json`, yang hanya dibuat setelah training nyata selesai. `yolo11n.pt` bawaan tidak boleh dianggap sebagai model tiga kelas ini.

- Inisialisasi: [Ultralytics YOLO11n](https://docs.ultralytics.com/models/yolo11/), diunduh dari aset resmi Ultralytics. Rujukan lisensi sumber: [Ultralytics licensing](https://www.ultralytics.com/license).
- Dataset: **buah jeruk**, **Tugas mata kuliah deep learning**, [Roboflow Universe versi 1](https://universe.roboflow.com/tugas-mata-kuliah-deep-learning/buah-jeruk-ufe2l/dataset/1). Arsip sumber mencantumkan CC BY 4.0.
- Perubahan data: pemetaan ulang ID, penyaringan contoh warna yang jelas, pengelompokan kemiripan/flip, split baru dan pengecualian grup ambigu. Tidak ada pelabelan baru dari prediksi atau perubahan hue untuk menciptakan kelas.
- Rincian sumber, jumlah, audit, cakupan review dan batasnya: [DATA_CARD.md](../docs/DATA_CARD.md).
- Versi paket training: `requirements.training.lock.txt`; metadata input, konfigurasi, hash audit/manifest/checkpoint dicatat oleh script training.

Dataset sumber, hasil kurasi, run dan weight lokal tidak otomatis dimasukkan version control karena ukurannya. Simpan artefak yang dibutuhkan dalam paket pengumpulan sesuai lisensi/atribusi. Jangan memasukkan `.env`, API key, device token, kode pairing atau sertifikat privat.

Pengujian dataset sumber tidak menggantikan evaluasi pada kamera Android dan buah baru milik kelompok.
