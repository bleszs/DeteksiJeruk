# Hasil baseline YOLO11n

Status: checkpoint kustom dan evaluasi **gambar sumber** selesai. Hasil ini bukan akurasi kamera Android atau pengujian 30 buah fisik.

## Konfigurasi aktual

| Hal | Nilai |
| --- | --- |
| Arsitektur | YOLO11n detection, fine-tuning tiga kelas |
| Run | `jeruk11n` |
| Epoch direncanakan | 30 |
| Input | 416 piksel |
| Batch training | 4 |
| Training device | CUDA device 0 pada RTX 2050 yang terverifikasi |
| Dataset setelah kurasi | 614 train, 178 validasi, 94 test |
| Confidence keputusan evaluasi | 0.5 |
| IoU minimum lokalisasi benar | 0.5 |

Dataset card dan keterbatasan ada di [DATA_CARD.md](DATA_CARD.md). Sumber: [buah jeruk v1, Roboflow Universe](https://universe.roboflow.com/tugas-mata-kuliah-deep-learning/buah-jeruk-ufe2l/dataset/1), CC BY 4.0. Data kurasi memilih contoh warna jelas; tidak menambahkan label sintetis atau mengubah hue.

## Hasil pada test sumber

| Metrik | Hasil aktual |
| --- | --- |
| Jumlah gambar | 94 |
| Keputusan benar dengan lokalisasi sesuai | 93 |
| Akurasi keputusan per gambar, termasuk tolak | 98.94% |
| Precision detector | 99.30% |
| Recall detector | 100.00% |
| mAP@50 | 100.00% |
| mAP@50–95 | 75.90% |
| Median inferensi model saat evaluasi GPU | 31.45 ms |
| p95 inferensi model saat evaluasi GPU | 132.73 ms |

Latensi di atas berasal dari profiler inferensi pada GPU evaluasi; bukan capture-ke-hasil melalui HP atau latensi deployment CPU. mAP/precision/recall berbeda dari akurasi keputusan. Tidak membulatkan confidence model menjadi hasil akurasi.

## Confusion matrix keputusan

Baris: label sumber. Kolom: prediksi. Kolom terakhir mencakup tolak, tidak terdeteksi, multi-object, di luar ROI atau lokalisasi tidak sesuai. Semua gambar tetap masuk penyebut.

| Aktual | Mentah | Setengah matang | Matang | Tolak/gagal |
| --- | ---: | ---: | ---: | ---: |
| mentah | 33 | 0 | 0 | 0 |
| setengah_matang | 0 | 22 | 0 | 1 |
| matang | 0 | 0 | 38 | 0 |

Matriks 3x3 tersedia dalam JSON dengan tiga kolom pertama; jumlahnya dapat lebih kecil dari total gambar bila ada penolakan. Jangan menyembunyikan kolom tolak ketika melaporkan akurasi end-to-end.

## Kesalahan yang tercatat

| Gambar | Aktual | Prediksi | Keterangan |
| --- | --- | --- | --- |
| `train_IMG_4532_jpg.rf.7dd08c31eb04b4c9553dc06aaf1c4ff4.jpg` | setengah_matang | tolak | multiple_objects |

Seluruh prediksi ada di `data/evaluation/source-baseline/image-predictions.csv`. Daftar di atas memakai urutan evaluasi, bukan contoh sukses yang dipilih untuk memperindah hasil.

## Batas kesimpulan

- Kelompok kemiripan/flip tidak sama dengan identitas buah yang terverifikasi. Buah sama dari sudut lain dapat muncul di split berbeda; skor ini eksploratif dan dapat optimistis.
- Foto dominan kebun dan beberapa lantai. Kondisi meja, varietas dan cahaya kamera Android kelompok belum diwakili dengan cukup bukti.
- Evaluasi 94 gambar tidak memenuhi pengganti uji 30 buah fisik, 10 per kelas. Belum ada klaim akurasi lapangan, ketelitian diameter, keberhasilan Blynk nyata atau demo 15 jeruk fisik.
- Buah dengan warna ambigu dapat ditolak. Kadar gula, berat dan kondisi dalam buah tidak diukur.

## Penelusuran

Checkpoint SHA-256: `f73e8c07e7622724aba5cbab7c573ea1b9053bc4ba223f17a5fb5ddd75207b4c`.

Manifest test/dataset SHA-256: `f6104b9732912df7b008855cc429bf31969e4acb02a067cea8315d88fe24030d`.

Sumber angka: `data/evaluation/source-baseline/metrics.json`; konfigurasi training dan versi runtime: `models/best.json`, `runs/jeruk11n/args.yaml`, dan `requirements.training.lock.txt`. Checkpoint dipilih melalui validation, lalu dievaluasi pada test sumber; test tidak digunakan untuk memilih epoch tambahan.
