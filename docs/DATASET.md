# Dataset, label, dan training

Status: belum ada dataset training lengkap atau checkpoint kustom. Kandidat publik dan tiga preview riset tercatat di [DATASET_RESEARCH.md](DATASET_RESEARCH.md).

## Mengapa perlu dataset

YOLO pretrained menyediakan titik awal pengenalan visual, tetapi tidak otomatis mempunyai tiga label proyek. Fine-tuning memerlukan foto dengan bounding box jeruk dan label kelas. Kita dapat memulai dari data publik berlisensi sesuai; pengguna tidak harus memotret seluruh data training dari nol. Jeruk/foto sendiri tetap diperlukan untuk pengujian pada kondisi sebenarnya dan tambahan training bila data publik kurang sesuai.

## Definisi label

| ID proyek | Label | Aturan |
| --- | --- | --- |
| 0 | `mentah` | Kulit dominan hijau |
| 1 | `setengah_matang` | Kuning bercampur hijau, termasuk sedikit hijau yang tersisa |
| 2 | `matang` | Kulit dominan oranye |

Kuning polos, varietas matang yang tetap hijau, buah busuk, atau foto dengan warna tidak jelas tidak dipaksakan mengikuti label. Masukkan ke antrean review atau keluarkan dari supervised set tiga kelas dengan alasan tercatat. Status tolak saat runtime bukan label training keempat.

Pilih contoh foto acuan tiap kelas, termasuk kasus batas, dan minta minimal dua anggota meninjau label. Selisih pendapat diselesaikan sebelum split. Tidak memakai prediksi model sebagai ground truth otomatis tanpa review.

## Akuisisi dan audit data publik

1. Prioritaskan kandidat utama pada dokumen riset, ekspor format YOLO detection dengan TXT/YAML.
2. Pertahankan README/lisensi/atribusi bawaan dan catat URL, versi, tanggal akses, format ekspor dan SHA-256 arsip.
3. Periksa nama kelas pada `data.yaml` sebenarnya. Remap berdasarkan nama, bukan asumsi urutan abjad atau ID pada halaman web.
4. Hitung file gambar, label, objek per kelas dan split secara lokal. Bedakan gambar asli dan hasil augmentasi.
5. Audit contoh per kelas secara visual, khususnya setengah matang yang harus kuning-hijau dan matang yang harus oranye.
6. Validasi semua box: `class_id x_center y_center width height`, koordinat normalisasi 0-1, ukuran positif, box dalam gambar.
7. Deteksi duplikasi persis dan kemiripan lintas split. Telusuri nama induk/augmentasi dan grouping sumber bila tersedia.
8. Simpan catatan data dikeluarkan, diubah labelnya, atau diremap. Jangan menimpa salinan sumber.

Dataset dengan kelas segar/busuk atau mentah/matang saja tidak setara dengan tiga kelas proyek. Kalau kelas yang dibutuhkan kosong setelah audit, tambahkan data yang benar atau lanjutkan pencarian; jangan menciptakan kelas dengan nama baru saja.

## Data Android milik kelompok

Prioritaskan foto yang membantu memperbaiki domain demo: satu buah, latar polos, pencahayaan dan kamera yang akan dipakai. Catat `fruit_id`, kelas manual, sesi pengambilan, kamera, latar, kondisi cahaya, serta diameter manual bila sedang menguji ukuran. Ambil beberapa sisi/posisi tanpa menghitungnya sebagai buah berbeda.

Target awal bila perlu tambahan training: sekitar 100 foto per kelas, dengan variasi buah dan sesi. Angka ini target pengumpulan awal, bukan batas minimum akademik, ukuran dataset yang sudah ada, atau jaminan akurasi. Kecukupan ditentukan oleh hasil validasi dan variasi data.

Sediakan sedikitnya 30 buah uji terpisah, 10 per kelas, untuk pengujian akhir sesuai soal. Pengambilan banyak frame dari satu jeruk tidak menggantikan 30 buah uji. Jika hanya punya sedikit buah untuk smoke test, laporkan jumlah sebenarnya dan jangan menyebut uji akhir selesai.

## Split dan kebocoran data

- Split berdasarkan identitas buah/sesi atau kelompok sumber, bukan frame acak.
- Semua foto/augmentasi dari buah atau gambar induk yang sama berada pada split yang sama.
- Proporsi awal train/validation/test dapat memakai 70/20/10 pada kelompok yang tersedia; hitung juga distribusi setiap kelas. Dataset publik yang sudah memiliki split perlu diaudit sebelum dipakai begitu saja.
- Jika identitas buah publik tidak diketahui, gunakan sumber/nama induk/perceptual similarity sebagai pendekatan dan nyatakan batasnya.
- Test Android akhir diisolasi dari training dan pemilihan threshold. Data yang digunakan untuk memperbaiki model tidak lagi menjadi test final.
- Dataset umum dan dataset kamera sendiri dilaporkan terpisah; jangan mencampur metrik hingga menutupi kegagalan pada HP.

## Augmentasi yang menjaga label warna

Warna merupakan ciri utama tugas ini. Hindari hue shift, channel swap, grayscale, dan perubahan saturasi yang dapat memindahkan kelas tanpa mengubah label. Konfigurasikan augmentasi warna Ultralytics secara eksplisit; jangan menerima default HSV tanpa audit. Brightness/exposure ringan hanya dipakai setelah review bahwa warna kelas tetap dapat dikenali.

Rotasi, horizontal flip, dan perubahan posisi yang wajar dapat dipakai pada training. Augmentasi hanya pada split train; jangan membuat train dari test. Untuk ukuran fisik, augmentasi gambar bukan sumber ground truth sentimeter.

## Rencana eksperimen

1. Validasi dataset/remapping dan simpan manifest split.
2. Verifikasi environment dan jalankan smoke training kecil tanpa klaim kualitas.
3. Fine-tune YOLO11n dari `yolo11n.pt` pada tiga kelas. Tentukan input size, epochs, batch dan device setelah mengecek perangkat/VRAM.
4. Pilih checkpoint dan confidence/stability threshold menggunakan validation saja.
5. Simpan versi kode, paket, seed, hash dataset/split, parameter dan checkpoint `best.pt` beserta hash.
6. Evaluasi sekali pada test yang dikunci. Catat mAP, precision/recall per kelas, confusion matrix, kegagalan, latensi dan kondisi perangkat.
7. Uji akhir dengan jeruk/Android kelompok. Jangan memakai skor model milik penerbit dataset sebagai skor proyek.

Runtime awal yang terpasang adalah PyTorch 2.15.0+cpu; CUDA available terukur False. Waktu training CPU masih harus diukur; tidak ada janji training selesai dalam durasi tertentu. Tidak membuat akun training cloud atau mengunggah foto sebagai bagian tersembunyi workflow. Akun Roboflow dibuat oleh pengguna sendiri untuk memperoleh ekspor resmi.

## Artefak yang wajib ada sebelum model dinyatakan siap

- Salinan metadata sumber/lisensi dan manifest dataset lokal.
- `data.yaml` dengan urutan 0 mentah, 1 setengah matang, 2 matang.
- Laporan audit box, distribusi, duplikasi dan perubahan label.
- Konfigurasi training serta versi paket yang benar-benar dipakai.
- `best.pt` dan metadata/checksum, ditambah hasil uji pemuatan label pada aplikasi.
- Metrik dan contoh salah prediksi yang berasal dari run ini.
