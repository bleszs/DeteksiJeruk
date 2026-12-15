# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Pengguna mengizinkan eksekusi rancangan yang telah disampaikan: FastAPI, Python/YOLO11n di laptop, HTML/CSS/JavaScript responsif di Android, SQLite dan Blynk. Tidak ada framework frontend tambahan.

## Users

Kelompok mahasiswa yang mengerjakan tugas Cloud Computing dan mendemonstrasikan pengukuran jeruk nyata melalui kamera HP Android.

## Product Purpose

Klasifikasi warna kulit tiga kelas dan estimasi diameter terkalibrasi, pencatatan sekali per jeruk, simulasi wadah dan pemantauan cloud tanpa ESP32.

## Operating Context

Satu jeruk di area ukur dengan kamera tetap. Laptop gaming memproses gambar. HP memerlukan HTTPS untuk kamera browser. Pengguna menyebut tenggat dekat dan meminta eksekusi sekarang; keputusan presentasi rutin didelegasikan dalam lingkup rancangan, bukan persetujuan hasil eksperimen.

## Capabilities and Constraints

PRD.md menjadi rujukan kebutuhan. Kelas 0 mentah, 1 setengah_matang, 2 matang. Status model/dataset/kalibrasi harus jujur. Blynk adalah tujuan cloud; inferensi tidak berjalan di Blynk. UI berbahasa Indonesia.

## Evidence on Hand

Dokumen tugas, dataset publik berlisensi yang dikurasi menjadi 886 gambar, checkpoint YOLO11n kustom dan evaluasi 94 gambar sumber. Per 15 Desember 2026, satu catatan lokal cocok dengan data Blynk nyata. Uji kamera Android dan ketelitian ukuran belum dibuktikan. Tidak boleh mengarang statistik demo.

## Product Principles

- Kamera dan hasil pengukuran menjadi pusat tugas operator.
- Data belum tersedia ditampilkan sebagai belum tersedia.
- Satu hasil memiliki sumber frame, model, dan kalibrasi yang dapat ditelusuri.
- Kontrol sederhana dapat dipakai dengan sentuhan atau keyboard.

## Open Decisions

Model Android, tanggal pengumpulan dan sampel uji fisik tiga kelas belum tersedia. Dataset publik sudah diekspor, dilatih dan dievaluasi. Arah visual dipilih sebagai keputusan implementasi yang reversibel, bukan preferensi permanen pengguna.
