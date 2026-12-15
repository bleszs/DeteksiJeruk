# Rancangan presentasi dan video demo

Status: panduan penyusunan, bukan bukti video/slide final sudah dibuat. Isi angka hanya dari hasil yang benar-benar tersedia.

## Presentasi sekitar 10 menit

| Bagian | Durasi rencana | Isi dan bukti |
| --- | --- | --- |
| Masalah dan batas biaya | 1 menit | Alasan kamera HP/software dan batas simulasi |
| Arsitektur | 1 menit | HP → laptop/YOLO → SQLite → Blynk |
| Dataset | 1 menit | Lisensi, label, kurasi, split dan keterbatasan identitas buah |
| Model | 1 menit | YOLO11n, konfigurasi actual, versi/hash dan hasil test sumber |
| Pengukuran ukuran | 1 menit | Acuan, estimasi diameter, perbandingan dengan penggaris |
| Demo satu buah | 2 menit | Kamera Android nyata, hasil stabil, satu catatan, angkat buah |
| Cloud/offline | 1 menit | Event/counter sama pada ledger dan Blynk; jelaskan batas LAN |
| Evaluasi dan kesalahan | 1 menit | 30 buah baru, matriks, tolak, contoh salah dan perbaikannya |
| Kesimpulan/pembagian kerja | 1 menit | Hasil yang terbukti, batas yang tersisa, kontribusi aktual |

Jika data lapangan belum tersedia, sebutkan statusnya dengan jelas; jangan mengganti demo HP dengan gambar simulasi tanpa keterangan.

## Video maksimal 3 menit

1. 0:00–0:20: perlihatkan HP fisik, laptop dan jeruk nyata; jelaskan aktuator hanya simulasi.
2. 0:20–0:50: tunjukkan tiga contoh warna dan posisi kamera/acuan tetap.
3. 0:50–1:50: ukur buah bergantian, tunjukkan counter tidak naik ketika objek yang sama dibiarkan menetap.
4. 1:50–2:20: tunjukkan ID hasil/counter yang sama di dashboard Blynk dan aplikasi.
5. 2:20–2:45: tunjukkan CSV/tabel uji serta hasil akurasi lapangan yang benar-benar ada.
6. 2:45–3:00: sampaikan batas klasifikasi warna/estimasi ukuran dan kontribusi kelompok.

Rekam screenshot/video tanpa `.env`, device token, private API key, kode pairing atau berkas sertifikat privat. Grafik dan angka di video harus berasal dari run yang dinyatakan.
