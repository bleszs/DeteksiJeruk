# Rencana pengujian dan bukti

Status: sebagian uji software telah berjalan (25 test Python dan 2 test Node, dashboard cloud publik); bukti ada di `IMPLEMENTATION_STATUS.md` dan `data/verification/`. Kasus di bawah tetap merupakan rencana penerimaan lengkap: test dengan stub atau kamera browser uji tidak meluluskan pengukuran/model/HP/cloud nyata. Simpan hasil aktual terpisah; jangan mengisi tabel dengan angka perkiraan.

## Ketertelusuran kebutuhan

| Test | Kebutuhan | Skenario | Bukti / kondisi lulus |
| --- | --- | --- | --- |
| T01 | F01 | Android target, kamera belakang lewat HTTPS; izin ditolak dan kamera dihentikan | Video/screenshot HP; pesan error tepat; track dilepas |
| T02 | F02 | Checkpoint absen, model COCO, ID/nama kelas salah, checkpoint benar | Tidak ada prediksi tiga kelas palsu; hanya model terverifikasi yang aktif |
| T03 | F03/F14 | ROI kosong, satu jeruk, dua jeruk, blur, objek asing | State dan tolak tepat; tidak ada counter kelas naik dari input invalid |
| T04 | F04 | Minimal 9 jeruk: 3 per kelas visual, pembacaan beberapa frame | Tabel RGB dari mask kulit, kondisi cahaya, foto dan frame ID |
| T05 | F05/F06 | Minimal 9 jeruk berbeda ukuran, dibanding diameter manual | Tabel diameter asli/estimasi/error/kategori; setup dan versi kalibrasi |
| T06 | F05 | Tanpa kalibrasi, ganti kamera/resolusi/zoom/posisi setup | Nilai cm dibatalkan hingga kalibrasi valid; tidak memakai skala usang |
| T07 | F07 | Tiap kelas dengan berbagai ukuran | Wadah mengikuti kelas warna; ukuran tetap atribut; sudut berlabel simulasi |
| T08 | F08/F09 | Jeruk menetap, request commit ganda, respons hilang, reconnect/restart | Satu event/counter; event sama idempotent; konflik ID ditolak |
| T09 | F08/F10 | 15 jeruk masuk-keluar area ukur berurutan | 15 hasil aktual tercatat satu per buah; counter dan data cloud sesuai catatan |
| T10 | F10 | Snapshot baru, snapshot tertunda, timeout, pengiriman ulang | Counter absolut benar; cloud tidak berhenti pada snapshot lama; token tidak bocor |
| T11 | F11 | Putus internet cloud; uji mode lokal cadangan secara terpisah dengan LAN dan HTTPS aktif | Cloud menghentikan inferensi baru; mode lokal mencatat dan menunda Blynk; pulih tanpa duplikasi |
| T12 | F12 | Putus hubungan HP-Railway/Vercel; uji HP-laptop hanya untuk mode lokal | UI menunjukkan putus dan tidak mengklaim inferensi baru |
| T13 | F13 | Ekspor, restart, riwayat sesi | CSV sesuai ledger; waktu/versi dapat ditelusuri; tidak ada token/mock |
| T14 | F15 | Minimal 30 buah uji, 10 per kelas, di luar training/validasi | Ground truth manual, prediksi, confusion matrix, akurasi dan penolakan |
| T15 | F03/F15 | Kondisi cahaya/posisi berubah dan variasi kulit | Tiga sumber kesalahan terbesar dari hasil nyata, solusi serta contoh salah |

## Definisi pengukuran

**Klasifikasi akhir per buah:** label manual ditetapkan sebelum inferensi; satu keputusan per buah pada setup terkontrol. Akurasi end-to-end = benar / seluruh buah uji x 100%. Buah yang ditolak/tidak terdeteksi tetap masuk penyebut agar sistem tidak terlihat lebih akurat dengan membuang kasus sulit.

Confusion matrix utama 3x3 memakai baris kelas manual dan kolom prediksi tiga kelas. Laporkan jumlah tolak/tidak terdeteksi untuk setiap baris secara terpisah. Jika ada penolakan, jumlah isi matriks 3x3 lebih kecil dari total buah uji; tampilkan juga tabel 3x4 dengan kolom tolak agar seluruh sampel terwakili. Akurasi utama tetap memakai total uji, bukan hanya hasil yang diterima.

**Evaluasi detector:** laporkan precision, recall dan mAP dari test beranotasi dengan konfigurasi IoU/confidence yang tercatat. Metrik ini berbeda dari akurasi keputusan sortir per buah. Jangan menyamakan mAP dengan akurasi atau confidence dengan salah satunya.

**Ukuran:** tentukan orientasi diameter manual yang dibandingkan dengan diameter proyeksi kamera. Hitung error = estimasi - manual dan MAE = rata-rata absolut error. Laporkan N valid dan N invalid; jangan membuang kegagalan kalibrasi tanpa mencatatnya. Kalibrasi dan evaluasi ukuran memakai sampel terpisah bila memungkinkan.

**Latensi:** ukur capture-ke-hasil dan waktu inferensi model secara terpisah. Catat perangkat, input size, CPU/GPU, warm-up, median dan p95 dari jumlah pengamatan yang disebutkan. Preview video yang lancar bukan bukti inferensi pada FPS yang sama.

Target kerja internal awal ada pada PRD. Belum ada angka hasil proyek yang dapat dibandingkan dengan target.

## Bukti yang disimpan

Untuk setiap pengujian: tanggal/waktu, penanggung jawab sebenarnya, commit/versi kode, konfigurasi, hash model, versi dataset/split, versi kalibrasi, perangkat, kondisi cahaya, prosedur, hasil aktual, log teredaksi, screenshot/video relevan dan kesimpulan lulus/gagal/belum diuji.

Tabel uji warna/ukuran mengacu pada ID buah dan catatan asli. Sediakan minimal satu kasus salah klasifikasi beserta analisis; jika pada pengujian tertentu tidak ditemukan kesalahan, jangan menciptakannya. Perluas pengujian kondisi sulit dan laporkan hasil sebenarnya.

## Penyesuaian bukti akademik

Tugas hardware meminta tabel wiring dan uji servo. Versi software menyediakan diagram komponen/API, tabel datastream Blynk dan uji keputusan simulasi; tulis bahwa ini pengganti yang diajukan pada model alternatif, bukan foto/uji rangkaian sungguhan. Laporan mengikuti BAB 1-6 dan pembagian kerja anggota yang benar-benar dilakukan.

Siapkan presentasi sekitar 10 menit dan video maksimal 3 menit mengikuti soal; status demo live pada soal bersifat tentative. Paket akhir mencakup PDF, kode web/Python, instruksi menjalankan, metadata model/dataset dan lisensi, hasil uji, screenshot Blynk serta video bila tersedia. Jangan membuat `.ino` palsu untuk berpura-pura memakai ESP32.
