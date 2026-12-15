# Dataset card: baseline jeruk tiga warna

Tanggal akuisisi dan audit awal: 14 Desember 2026. Status: dataset baseline sudah diperoleh, diremap, dikurasi dan ditinjau secara sampling. Identitas buah fisik tidak diketahui; skor dataset ini tidak menggantikan pengujian jeruk kelompok.

## Asal dan lisensi

Dataset **buah jeruk**, oleh **Tugas mata kuliah deep learning**, [Roboflow Universe versi 1](https://universe.roboflow.com/tugas-mata-kuliah-deep-learning/buah-jeruk-ufe2l/dataset/1). Arsip diperoleh menggunakan fasilitas ekspor API resmi dengan credential pengguna. Credential dan URL ekspor bertoken tidak dicatat dalam dataset card.

`README.dataset.txt` pada arsip mengonfirmasi **CC BY 4.0**. Pembuat, sumber, versi, lisensi dan perubahan wajib dicantumkan dalam laporan/redistribusi. Salinan sumber dipertahankan di `data/datasets/buah-jeruk-v1/source/`. Checksum arsip ada di `data/downloads/buah-jeruk-v1.source.json`.

## Dataset sumber

Arsip berisi 1.458 gambar: 1.277 train, 90 validasi, 91 test. Jumlah objek dapat berbeda dari jumlah gambar karena ada gambar kosong/multi-object. README sumber menyebut auto-orient, resize fit within 640x640 dan augmentasi horizontal flip tiga versi. Angka 1.458 bukan jumlah buah unik.

Urutan sumber `0=jeruk matang`, `1=jeruk mentah`, `2=jeruk setengah matang` diremap ke **0 mentah, 1 setengah_matang, 2 matang**. Nama label dipetakan eksplisit; koordinat box sumber dipertahankan.

Audit awal tidak menemukan baris box invalid atau duplikasi byte identik lintas split, tetapi menemukan 55 pasangan dengan dHash identik lintas split. Peninjauan thumbnail juga menunjukkan banyak foto/augmentasi yang sangat mirip dan beberapa label warna ambigu. Pembagian sumber tidak digunakan langsung sebagai evaluasi akhir baseline.

## Kurasi yang dilakukan

1. Pertahankan hanya gambar dengan satu box untuk baseline satu jeruk.
2. Pilih contoh warna yang lebih jelas melalui statistik HSV di crop box, lalu lakukan review visual. Ini penyaringan dataset, **bukan classifier runtime atau hasil YOLO**.
3. Warna dihitung pada piksel S>=55, V>=40, H<=95 (skala OpenCV H 0-179); H<=23 dianggap oranye, 23<H<38 kuning, H>=38 hijau. Ambang ini keputusan kurasi awal, bukan ketentuan dosen atau ambang ripeness biologis.
4. Pertahankan sumber mentah dengan fraksi hijau >=0,65; setengah matang dengan kuning >=0,15, hijau >=0,05 dan oranye <=0,35; matang dengan oranye >=0,55. Tidak mengganti label yang gagal: gambar dikeluarkan dan dicatat.
5. Kelompokkan nama gambar induk dan kemiripan dHash, termasuk flip, jarak <=6. Semua anggota komponen dalam kelas yang sama ditempatkan pada split yang sama. Gunakan pembagian kira-kira 70/20/10 pada kelompok.
6. Setelah contact-sheet review, keluarkan grup `1-624`, `1-636` yang tampak dominan hijau pada kelas setengah matang dan `2-191`, `2-205`, `2-214` yang tampak kuning ambigu pada kelas matang. Label asli tetap tidak diubah.

Script reproduksi: `import_dataset.py`, `curate_dataset.py`, `apply_dataset_review.py`. Manifest, statistik, alasan pengecualian, kelompok dan audit disimpan pada masing-masing folder hasil. Sumber tidak ditimpa.

## Dataset baseline yang dipakai

Lokasi: `data/datasets/jeruk-reviewed-v1/`.

| Split | Mentah | Setengah matang | Matang | Total gambar |
| --- | ---: | ---: | ---: | ---: |
| Train | 235 | 146 | 233 | 614 |
| Validasi | 67 | 35 | 76 | 178 |
| Test | 33 | 23 | 38 | 94 |
| Total | 335 | 204 | 347 | 886 |

Sejumlah 572 gambar sumber tidak digunakan dalam baseline setelah filter dan pengecualian. Sebagian merupakan background/multi-object atau contoh warna ambigu; daftar alasan tersimpan. Tidak ada gambar sintetis atau perubahan hue yang dibuat sebagai label baru.

Review visual oleh Codex mencakup 24 entri sumber dan 24 entri hasil kurasi per kelas pada contact sheet, bukan pemeriksaan expert atas seluruh gambar atau 144 buah unik. File `audit.json` menandai izin eksperimen baseline dengan lingkup review dan batasan tersebut. Anggota kelompok tetap perlu meninjau contoh kelas batas menggunakan jeruk sendiri.

## Batas penggunaan dan evaluasi

- Foto didominasi kebun, pohon, cabang dan beberapa lantai. Kamera meja serta varietas jeruk kelompok mungkin berbeda.
- Kelompok dHash adalah pendekatan kemiripan gambar, bukan bukti pemisahan individu buah. Foto buah sama yang berbeda sudut dapat tetap lolos ke split berbeda. Metrik test 94 gambar adalah evaluasi eksploratif pada domain sumber.
- Kurasi memilih warna yang jelas; model tidak otomatis andal untuk buah ambigu, berbagai varietas atau cahaya ekstrem.
- Beberapa kulit berbintik/bercak terdapat pada sumber. Model mengklasifikasikan warna tampak, tidak mengukur busuk, kadar gula atau kematangan bagian dalam.
- Gunakan validation untuk checkpoint/threshold dan test terpisah untuk laporan dataset. Uji minimal 30 **buah fisik baru** dari kelompok tetap diperlukan sesuai tugas, dengan ground truth manual dan semua penolakan masuk penyebut.
- Tidak memakai foto training untuk mengklaim keberhasilan demo atau mengganti angka uji HP dengan mAP dataset.
