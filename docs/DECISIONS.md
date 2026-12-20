# Keputusan dan asumsi

## D020 — Deteksi kamera pada demo

Gunakan YOLO11n ONNX 384 px dari bobot yang sama. Bingkai menampilkan label sementara segera setelah respons pertama. Pencatatan tetap menunggu tiga observasi dan durasi stabil minimum 0,7 detik.

Pemeriksaan warna kulit diterapkan pada hasil kamera untuk membedakan kuning dominan dan oranye. Saat hasil akhir berubah, payload menyimpan kelas dan skor asli YOLO. Skor tersebut mengacu pada keluaran YOLO. Satu kandidat berskor rendah boleh diperiksa kembali dengan bayangan yang diterangkan. Kandidat percobaan kedua harus cocok kelas dan kotak dengan kandidat pertama. Dasar pengukuran RGB serta diameter tetap frame asli.

Hasil perbandingan dan keterbatasan tercatat di [roadmap](ROADMAP.md).

## D019: Ringkasan penyortiran sebagai halaman pembuka

Pengguna meminta dashboard JerukDeteksi bergaya laporan analitik dengan permukaan krem, kartu jumlah, dan grafik. Halaman Ringkasan memakai data riwayat yang sudah disimpan dan menyediakan aksi langsung ke halaman Deteksi. Grafik menampilkan aktivitas harian dalam WIB. Data ringkasan diakses melalui sesi yang sama dengan riwayat. Lihat [rancangan antarmuka](../DESIGN.md).

## D018: Dashboard demo Blynk tanpa kalibrasi

Pengguna meminta alur demo tanpa kalibrasi. Kamera tetap menghasilkan kategori warna, catatan hasil, dan simulasi wadah. Tampilan Blynk mengutamakan hasil terakhir, waktu, jumlah per kategori, dan jumlah hasil ditolak. V3 berisi diameter dalam cm ketika ukuran valid tersedia dari hasil yang dikalibrasi. Pada demo ini ukuran cm tidak dilaporkan. Judul dan pemetaan widget dicatat di [panduan Blynk](BLYNK_SETUP.md).

## D017: Perjelas alur stasiun sortir terang

Pengguna meminta perbaikan isi dan tampilan sesuai prinsip interaksi manusia–komputer dengan UI/UX Pro Max. Pilihan sumber ditempatkan sebelum gambar, pesan ditempatkan dekat tindakan terkait, dan rincian RGB serta skor model tersedia melalui panel yang bisa dibuka. Navigasi dan urutan tugas tetap mendukung HP dan laptop. Kalibrasi memakai implementasi JerukDeteksi, dengan petunjuk dua titik dan tindakan batal di dekat gambar. Lihat [rancangan antarmuka](../DESIGN.md).

## D016: Kembali ke stasiun sortir terang

Pengguna memilih tampilan D014 yang dipakai sebelum konsol gelap D015. Tampilan, aset, dan perilaku antarmuka dipulihkan dari commit `7b60e36`. Rel navigasi laptop, navigasi bawah HP, dan login di halaman kembali menjadi rancangan aktif. Lihat [DESIGN.md](../DESIGN.md).

## D015: Konsol pemindaian baru

Pengguna meminta antarmuka baru dengan inspirasi Pinterest atau Figma. Referensi yang dipakai adalah dashboard visi komputer dan koleksi dashboard Figma. UI/UX Pro Max mendukung desain konsol kontras tinggi dengan navigasi horizontal, area kamera lebar, kontrol sumber di kiri pada laptop dan di bawah pada HP, serta hasil sebagai pita pengukuran. Kode akses dimasukkan lewat dialog yang dapat dibuka dari header dan area kamera. Lihat [DESIGN.md](../DESIGN.md).

## D014: Stasiun sortir dengan UI/UX Pro Max

Redesain mengikuti permintaan pengguna untuk memakai skill UI/UX Pro Max. Sistem visual mengambil hierarki dan grid dari rekomendasi minimalisme Swiss. Kamera tetap menjadi tugas utama, dengan foto contoh yang jelas labelnya sebelum pratinjau dibuka. Rel desktop dan navigasi bawah HP memakai empat tab yang sama. Kalibrasi menempatkan isian cm di depan dan menyimpan koordinat opsional di bagian lanjutan. Lihat [DESIGN.md](../DESIGN.md).

## D013: Rombak antarmuka operator untuk laptop dan HP

Pengguna meminta desain web dirombak total dengan rujukan [UI/UX Pro Max](https://uupm.cc/) dan secara eksplisit tidak ingin memakai skill `impeccable`. Struktur lama dengan sidebar gelap dan teks kecil diganti oleh header navigasi pada laptop, navigasi bawah pada HP, urutan tiga tindakan yang jelas, kamera sebagai fokus, hasil di sebelahnya pada layar lebar, dan tombol catat yang menonjol setelah hasil tersedia. Kalibrasi tetap opsional melalui panel disclosure. Kode API, model, ledger, dan Blynk tidak berubah. Desain rinci dan bukti viewport dicatat pada `DESIGN.md`.

Rujukan tersebut dipakai sebagai panduan prinsip desain, bukan menyalin tampilan situs. Pengujian browser pada viewport belum membuktikan ergonomi atau kamera HP fisik; itu tetap pekerjaan uji lapangan.

## D012: Web operator dan Blynk pemantauan dipertahankan

Pengguna memilih mempertahankan keduanya. Web Vercel dipakai untuk kamera HP, deteksi YOLO, kalibrasi, pencatatan, riwayat dan CSV. Blynk menampilkan ringkasan kategori, counter, ID/waktu terakhir, validitas ukur dan simulasi. Blynk tidak menerima frame kamera atau menjalankan YOLO. Satu hasil disimpan dahulu di PostgreSQL, lalu snapshot dikirim ke Blynk tanpa menambah hitungan kedua. Widget Blynk tidak perlu menduplikasi seluruh fitur web.

Bukti saat ini: web publik dan satu hasil yang cocok dengan Blynk sudah diperiksa. Model Colab telah diverifikasi secara lokal setelah koreksi NMS, tetapi model aktif tetap baseline laptop karena keputusan pada gambar sumber lebih baik. Tata letak akhir widget, kamera Android, kalibrasi dan rangkaian buah masih menunggu uji nyata.

## D011: Railway sebagai pengganti backend Render

Pengguna menanyakan Railway setelah API Render menolak pembuatan service Free dengan HTTP 402 dan permintaan informasi pembayaran. Jalur Railway disiapkan dengan Dockerfile Python/ONNX eksplisit; Colab, Supabase, Vercel dan Blynk tidak berubah. Ketentuan Railway Free yang diperiksa 15 Desember: tanpa kartu, kredit penggunaan bulanan dan batas 0,5 GB RAM per service; layanan dapat tidur dan berhenti saat kredit habis. Tidak memilih Hobby/Pro atau membeli kapasitas.

Dockerfile dipakai agar package.json frontend tidak menyebabkan backend terdeteksi sebagai Node. Config-as-Code railway.json/toml tidak dijadikan ketergantungan baru karena dokumentasi Railway saat pemeriksaan menyatakan fitur itu deprecated. Pengaturan deployment dilakukan melalui Dockerfile dan setting service/API. Status publikasi tetap berdasarkan hasil nyata, bukan keberadaan Dockerfile.

## D010: Migrasi cloud yang diminta pengguna, 15 Desember 2026

Pengguna secara eksplisit meminta training Google Colab serta aplikasi Render, Supabase, Vercel dan ONNX. Keputusan ini menggantikan lokasi eksekusi awal pada D002/D003 untuk deployment utama: browser HP/Vercel -> API Railway/ONNX (pengganti Render menurut D011) -> PostgreSQL Supabase -> Blynk. SQLite dan PyTorch lokal tetap cadangan serta referensi pembanding. Model/ID kelas tidak berubah.

Colab disiapkan sebagai notebook reproduksi training, evaluasi dan ekspor; run laptop yang sudah terjadi tidak diganti namanya menjadi hasil Colab. Model sekarang dapat diekspor untuk menguji deployment sambil menunggu run Colab yang benar-benar dijalankan pengguna. Tidak ada klaim training Colab sudah berlangsung.

Cloud memerlukan internet. Mode cloud tidak menjanjikan inferensi offline ketika internet putus. Data, gate, sesi, kalibrasi dan acknowledgement Blynk harus persisten di PostgreSQL; foto koleksi pada bucket privat Supabase Storage. Token database/Blynk/Storage tetap server-side. Login cloud menggunakan kode akses kelompok yang kuat; proxy Vercel ke Railway memiliki secret tersendiri, tidak ditaruh pada JavaScript browser. Gunakan satu worker API untuk satu stasiun sortir; pengiriman cloud dikunci di database.

Paket gratis diprioritaskan; kapasitas memori/latensi harus diukur, layanan dapat tidur, dan tidak ada jaminan selalu aktif. Pembelian, akun baru dan publikasi belum dilakukan. Status sebenarnya dicatat di ROADMAP dan panduan deployment.

Tanggal baseline: 14 Desember 2026. Catatan ini membedakan keputusan desain dari fitur yang sudah tersedia.

## D001: Model YOLO11n detection

**Dipilih untuk baseline.** Inisialisasi dari `yolo11n.pt`, fine-tuning untuk tiga kelas proyek. Varian nano dipilih untuk memulai eksperimen dengan kebutuhan komputasi lebih kecil dibanding varian yang lebih besar; performa di perangkat kelompok belum diketahui.

Dokumentasi resmi mencantumkan YOLO11 beserta dukungan train, predict, dan export. YOLO26 tersedia sebagai keluarga lebih baru; kita tidak menyebut YOLO11 sebagai versi terbaru atau mengklaimnya paling akurat/cepat. Pembandingan model lain dilakukan hanya jika baseline gagal dan ada bukti kebutuhan. Lihat S03-S05 di `SOURCES.md`.

**Tidak dipilih:** menganggap pretrained COCO sudah memisahkan mentah/setengah matang/matang; mengganti YOLO dengan HSV tanpa mencatat perubahan. HSV/mask boleh membantu mengambil RGB dan kontur ukuran, tetapi kelas utama berasal dari checkpoint YOLO kustom.

## D002: Inferensi awal di laptop

**Dipilih sebagai rancangan awal.** Pengguna sudah menyebut laptop Acer Nitro dan Lenovo Legion 5 Pro serta HP Android. Browser HP mengirim frame ke aplikasi Python lokal. FastAPI melayani API dan halaman HTML/CSS/JavaScript satu origin. Ultralytics menjalankan model; OpenCV membantu mask warna dan ukuran. SQLite menyimpan data. Versi paket ditetapkan setelah instalasi yang diuji, bukan ditebak dalam dokumen ini.

Alasan: jalur training dan inferensi Python lebih sederhana untuk eksperimen, dan tidak bergantung pada kemampuan menjalankan ONNX di HP yang belum diketahui. CPU menjadi jalur awal; GPU dipakai bila benar-benar tersedia dan kompatibel. Tidak ada janji FPS atau durasi training.

**Perubahan dari usulan percakapan awal:** sebelumnya sempat diusulkan OpenCV.js/Firebase dan analisis di HP. Setelah pengguna mengonfirmasi YOLO, baseline diperbarui menjadi YOLO di laptop dengan Blynk agar dekat dengan tugas. Firebase dan inferensi browser tidak menjadi ketergantungan MVP.

## D003: Blynk Cloud dipertahankan

Blynk adalah layanan cloud, console web dan aplikasi HP; tidak perlu membeli kotak fisik bernama Blynk. Program laptop mengirim telemetri lewat Device HTTPS API menggunakan satu logical device/template. Kompatibilitas integrasi software harus diuji pada akun kelompok. Jangan menandai perangkat online berdasarkan status UI Blynk sebelum perilaku HTTPS-only diperiksa.

SQLite menyimpan catatan lengkap; Blynk menyajikan telemetri/snapshot dan grafik sesuai fitur paket. Tidak ada klaim Blynk melakukan inferensi YOLO atau menyimpan seluruh ledger per jeruk tanpa implementasi tambahan.

## D004: Kematangan visual dan kebijakan ukuran

Kelas mengikuti tiga warna yang disebut pengguna. Ukuran menjadi atribut terpisah dan tidak mengubah wadah kematangan. Status tolak tersedia. Klasifikasi internal buah/berat bukan klaim proyek.

Estimasi diameter memerlukan kalibrasi kamera tetap dan validasi terhadap penggaris. Skala penanda pada meja tidak otomatis tepat untuk bidang maksimum lebar jeruk yang lebih tinggi. Efek perspektif/tinggi harus diuji; bila tidak memadai, laporkan keterbatasan dan evaluasi perbaikan sebelum mengklaim ukuran cm.

## D005: Offline berarti internet putus dengan LAN tetap aktif

Inferensi berada di laptop, sehingga HP harus tetap dapat menjangkaunya. Saat internet putus tetapi LAN/HTTPS lokal tetap aktif, pencatatan berjalan dan cloud menunggu. Jika jalur HP-laptop atau HTTPS tunnel putus, inferensi baru berhenti. Tidak ada janji offline penuh di HP.

Untuk membuktikan offline LAN diperlukan HTTPS lokal dengan sertifikat yang dipercaya HP. Tunnel HTTPS internet dapat dipakai untuk demo online, tetapi tidak membuktikan fitur offline LAN. Tidak ada perubahan trust store/perangkat atau publikasi tunnel yang telah dilakukan pada fase dokumentasi.

## D006: Status akademik

Persetujuan penggunaan YOLO dilaporkan pengguna. Rancangan bergerak maju atas dasar itu; tidak meminta konfirmasi yang sama kembali. Penggantian rincian wiring, servo fisik, dan `.ino` dengan arsitektur aplikasi, simulasi, serta kode web/Python harus transparan dalam laporan. Catat jawaban dosen bila pengguna memberikan detail tambahan; jangan mengarangnya.

## D007: Dataset publik sebagai awal, data HP sendiri untuk validasi lapangan

Pengguna awalnya belum punya dataset dan meminta pencarian publik karena tenggat dekat. Sumber terpilih adalah `tugas-mata-kuliah-deep-learning/buah-jeruk-ufe2l` versi 1 di Roboflow Universe, CC BY 4.0. Arsip resmi 1.458 gambar diperoleh; audit anotasi, remapping, pengelompokan kemiripan/flip dan kurasi menghasilkan baseline 886 gambar. Review contact sheet bukan verifikasi ahli seluruh buah. Lihat `DATA_CARD.md` dan `DATASET_RESEARCH.md`.

Dataset publik mengurangi pekerjaan pengumpulan awal, tetapi tidak menggantikan evaluasi nyata memakai HP Android/jeruk kelompok. Jangan mengubah busuk menjadi setengah matang, menggunakan foto yang diwarnai ulang sebagai bukti kelas, atau menyalin akurasi pembuat dataset sebagai hasil proyek.

## Perangkat teramati dan pertanyaan terbuka

Runtime aplikasi memakai PyTorch 2.15.0+cpu; CUDA False pada environment ini memang sesuai. Runtime training terpisah PyTorch 2.5.1+cu121 sudah berhasil menjalankan tensor CUDA dan training 30 epoch. Driver sistem tidak diganti; lihat D009.

Pemeriksaan CIM pada mesin workspace tanggal 14 Desember 2026 mengembalikan Nitro ANV15-51, Intel Core i5-13420H, RAM 15,7 GiB terbaca, NVIDIA GeForce RTX 2050 dan Intel UHD Graphics. VRAM teramati 4096 MiB. Training baseline 30 epoch selesai sekitar 20,9 menit pada mesin ini; bukan janji waktu pada laptop lain.

| ID | Informasi | Dampak | Keadaan |
| --- | --- | --- | --- |
| A01 | Model Android dan browser | Kamera, orientasi, HTTPS | Android dikonfirmasi; model belum diketahui |
| A02 | Runtime CUDA dan spesifikasi Legion | Instalasi, inferensi, training | Nitro RTX 2050 4096 MiB; training CUDA selesai; runtime aplikasi CPU; Legion belum diperiksa |
| A03 | Tanggal pengumpulan dan jumlah anggota | Prioritas dan pembagian kerja | Pengguna menyebut dekat; tanggal belum diketahui |
| A04 | Sampel/foto tiga warna dan ekspor dataset publik | Label, training dan evaluasi | Dataset publik/kurasi dan test sumber selesai; jeruk kelompok belum diuji |
| A05 | Akun/template Blynk | Verifikasi kuota, widget dan API | Token/server/pin terverifikasi baca; widget dan pengiriman hasil pertama menunggu |
| A06 | Setup penyangga/kalibrasi | Keakuratan ukuran | Belum diuji |

Informasi yang belum ada tidak menghalangi pembuatan dokumentasi, kerangka aplikasi, validasi skema, atau mode pengumpulan dataset. Jangan mengubah asumsi menjadi hasil pengamatan.

## D008: Implementasi modul kecil dan akses lokal

Backend awal menggunakan `app/main.py`, `vision.py`, `storage.py`, dan `cloud.py`; pemisahan tanggung jawab tetap dijaga tanpa menambah banyak folder kosong. Perintah startup tersedia di `run.py` dan `Mulai.ps1`. HTTP localhost untuk preview dan HTTPS lokal untuk Android sudah disiapkan; hanya satu worker Blynk aktif untuk database yang sama pada sesi demo.

Sertifikat dibuat di folder proyek dan diverifikasi dari client laptop, tanpa memasangnya otomatis ke trust store. Pengguna masih harus memasang CA publik pada perangkat demo dan membuktikan kamera fisik. Tidak ada tunnel publik atau layanan berbayar yang dipublikasikan.

## D009: Training GPU terpisah dan kurasi domain warna

Credential Roboflow yang diperbaiki pengguna berhasil terautentikasi (HTTP 200); arsip versi 1 berhasil diunduh resmi. Dataset tidak lagi terhambat akun. Setelah audit sumber dan peninjauan contact sheet, baseline ditetapkan pada `data/datasets/jeruk-reviewed-v1`: 886 gambar dengan label asli yang diremap, filter contoh warna jelas, kelompok kemiripan/flip dan pengecualian grup ambigu. Detail dan batasnya ada di `DATA_CARD.md`.

Environment aplikasi `.venv` tetap PyTorch CPU. Environment `.venv-training` memakai PyTorch 2.5.1+cu121, torchvision 0.20.1+cu121, NumPy 1.26.4 dan Ultralytics 8.4.238 untuk kompatibilitas dengan driver RTX 2050 yang ada. Tensor CUDA benar-benar berhasil dijalankan; driver sistem tidak diganti. Paket dipin pada `requirements.training.lock.txt`; ini keputusan kompatibilitas lokal, bukan klaim versi terbaru.

Training baseline selesai 30 epoch, input 416, batch 4, device 0 dan seed 42. Tidak ada augmentasi hue/saturation/value. Data hanya dipakai lokal. Metadata input pada checkpoint menjadi sumber ukuran inferensi deployment agar evaluasi dan aplikasi konsisten. Evaluasi test sumber selesai; hasil dan batas kesimpulan ada di `MODEL_REPORT.md`.
