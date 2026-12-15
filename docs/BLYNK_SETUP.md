# Panduan Blynk untuk pemula: dari layar awal sampai terhubung

Status 15 Desember 2026: template JerukDeteksi, V0–V14, device Laptop Kelompok dan widget dibuat pengguna. API baca berhasil; kategori, counter, RGB, ID, waktu dan validitas dari satu catatan lokal mentah sesuai dengan Blynk. Susunan widget akhir belum dilihat langsung oleh agen; uji diameter dan banyak buah belum selesai. Credential tetap hanya di `.env` lokal. Tahap berikutnya kamera Android pada dashboard Vercel, kalibrasi, dan pencocokan hasil buah baru dengan Blynk. Lihat [CLOUD_STATUS.md](CLOUD_STATUS.md).

## Langkah kalian sekarang: membuat kotak hasil pada dashboard

Bagian A–H di bawah menjadi referensi; tidak perlu mengulang pembuatan template atau device. Datastream adalah saluran data, sedangkan widget adalah kotak yang menampilkan isi saluran. Membuat V0–V14 belum otomatis membuat kotak tampilannya.

### 1. Buka tempat mengatur tampilan

1. Di browser laptop, buka Blynk.Console.
2. Klik **Developer Zone**, lalu buka template **JerukDeteksi**.
3. Klik **Dashboard** pada menu di dalam template, di dekat **Datastreams**. Pada screenshot kalian menu ini tertulis Dashboard; jangan tertukar dengan menu Dashboards di sidebar paling kiri atau App Dashboard.
4. Klik **Edit** di kanan atas. Tempat memilih widget biasanya disebut **Widget Box**.

### 2. Buat satu kotak kategori dahulu

1. Temukan widget **Label** pada pilihan widget. Label dapat menampilkan teks maupun angka.
2. Tarik Label ke area dashboard yang kosong dengan menahan klik kiri, geser, lalu lepaskan.
3. Arahkan mouse ke kotak yang baru dibuat. Klik ikon **roda gigi** untuk pengaturannya.
4. Isi kolom nama **Label / Title** dengan `Kategori terakhir`.
5. Pada **Datastream**, pilih `Kategori terakhir` yang menggunakan **V4**. Yang dipilih adalah datastream yang sudah kalian buat, bukan membuat saluran baru.
6. Jika ada pengaturan warna atau perataan teks, boleh biarkan bawaan. Untuk kategori teks, tidak perlu menyalakan Show level/progress bar.
7. Simpan pengaturan widget dengan tombol yang tersedia. Nama tombol bisa berbeda antartampilan.
8. Geser dan perbesar kotak secukupnya agar tulisan `Setengah matang` nantinya dapat terbaca.

Jika daftar Datastream kosong, pastikan masih berada pada template JerukDeteksi dan perubahan datastream sudah disimpan. Jangan mengisi V4 sebagai teks pada judul lalu menganggap datastream sudah terhubung; judul dan pilihan datastream adalah dua pengaturan berbeda.

### 3. Tambahkan kotak lain dengan cara yang sama

Mulai dari delapan kotak prioritas berikut. Semuanya dapat memakai widget Label agar pengisiannya sederhana.

| Prioritas | Judul kotak | Datastream yang dipilih | Arti |
| --- | --- | --- | --- |
| 1 | Kategori terakhir | V4 — Kategori terakhir | Hasil warna terakhir yang dicatat |
| 2 | Jumlah mentah | V5 — Jumlah mentah | Total catatan mentah |
| 3 | Jumlah setengah matang | V6 — Jumlah setengah matang | Total catatan setengah matang |
| 4 | Jumlah matang | V7 — Jumlah matang | Total catatan matang |
| 5 | Jumlah tolak | V10 — Jumlah tolak | Total keputusan yang ditolak |
| 6 | Validitas data | V12 — Validitas data | Apakah RGB dan diameter dapat digunakan |
| 7 | Waktu pengukuran | V13 — Waktu pengukuran | Waktu catatan terakhir dalam WIB |
| 8 | Status simulasi | V8 — Status simulasi | Wadah/sudut virtual, bukan servo fisik |

Susunan sederhana: kategori di atas; tiga jumlah warna dan jumlah tolak di bawah; validitas, waktu dan simulasi dekat hasil. Jika akun membatasi jumlah widget, dahulukan kategori dan tiga counter warna, lalu validitas/waktu; batas paket yang ditampilkan akun menjadi acuan, tidak perlu membeli paket.

Jika masih tersedia tempat, tambahkan Label untuk V0, V1, V2 (R/G/B valid terakhir), V3 (Diameter valid terakhir, cm), V9 (Confidence terakhir, skor 0–1), V11 (ID hasil terakhir) dan V14 (Sesi). Tidak wajib memakai gauge atau grafik untuk pengujian pertama. Confidence bukan akurasi; jangan memberi judul Akurasi pada V9.

### 4. Simpan lalu lihat device yang sebenarnya

1. Klik tombol **Save** untuk menyimpan perubahan template/dashboard. Jika ada konfirmasi menerapkan perubahan ke device, terapkan pada Laptop Kelompok.
2. Buka **Devices** pada sidebar utama.
3. Klik **Laptop Kelompok**, lalu buka dashboard device tersebut.
4. Di sinilah nilai dari laptop nantinya ditampilkan. Halaman editor template dipakai mengatur tampilan; dashboard device dipakai melihat data langsung.

Langkah Edit, tarik widget, roda gigi, simpan dan melihat device mengikuti [panduan dashboard resmi](https://docs.blynk.io/en/blynk.console/templates/dashboard). Penggunaan Label untuk teks/angka dan pemilihan Datastream mengikuti [panduan Label resmi](https://docs.blynk.io/en/blynk.console/widgets-console/label). Nama menu pada screenshot akun kalian diprioritaskan bila layout berbeda.

### 5. Mengapa nilainya masih kosong atau nol?

Pemeriksaan API berhasil mengenali semua V0–V14. V4, V8, V11, V12, V13 dan V14 belum mempunyai nilai pertama. Ini normal pada device baru. Angka nol bawaan pada pin numerik bukan hasil pengukuran jeruk.

Aplikasi baru mengirim hasil sesudah keputusan nyata **dicatat**, bukan sekadar ketika dashboard dibuka atau foto dipilih. Server sudah dijalankan ulang setelah token disimpan. Status cloud dapat menunggu selama belum ada catatan; itu belum membuktikan kegagalan koneksi.

Untuk pengujian cloud berikutnya, buka `https://deteksijeruk-cloud.vercel.app` pada HP, masuk dengan kode akses kelompok, lalu gunakan kamera atau foto satu jeruk milik kelompok. Alur `http://127.0.0.1:8000` hanya untuk mode lokal cadangan pada laptop. Jalankan analisis sampai stabil dan tombol **Catat hasil** aktif; catat sekali. Periksa kategori, counter, waktu dan ID hasil yang sama pada Blynk. Foto ini tetap pengujian foto unggahan, bukan bukti kamera Android langsung. Diameter boleh kosong bila belum dikalibrasi; lihat Validitas data agar angka default/lama tidak dianggap ukuran buah tersebut.

Jika setelah pencatatan nyata Blynk belum tersinkron, periksa status pada aplikasi. Jangan mengisi angka sensor secara manual di Blynk untuk membuatnya tampak berhasil. Aplikasi Blynk di Android untuk pemantauan; kamera jeruk dibuka melalui halaman JerukDeteksi dengan HTTPS sesuai [RUNBOOK.md](RUNBOOK.md).

Panduan ini diperluas setelah pengguna memperlihatkan layar **New Datastream** yang hanya menampilkan Datastream Name serta halaman **Create New Device** berisi katalog contoh. Jangan menganggap kolom yang tidak terlihat di screenshot sudah tersedia. Ikuti langkah kecil dan cocokkan layar sebelum melanjutkan.

## A. Pahami empat istilah terlebih dahulu

| Istilah | Arti pada proyek kalian | Contoh |
| --- | --- | --- |
| Template | Rancangan data dan tampilan yang akan dipakai aplikasi laptop | `JerukDeteksi` |
| Datastream | Satu saluran untuk satu jenis nilai | Nilai merah kulit jeruk |
| Virtual Pin | Alamat saluran data yang harus cocok dengan kode | `V0` |
| Device | Identitas aplikasi laptop yang memakai rancangan tadi | `Laptop Kelompok` |
| Dashboard | Halaman yang menampilkan nilai dari device | Kategori dan jumlah jeruk |
| Auth Token | Credential agar program laptop boleh mengirim data ke device | Disimpan di `.env`, tidak dibagikan |

Contohnya: program membaca rata-rata merah 142,5 → mengirim angka ke V0 → Blynk memasukkannya pada datastream `R valid terakhir` → widget dashboard menampilkannya. Angka 142,5 ini hanya contoh penjelasan, bukan hasil proyek.

Virtual Pin tidak memakai kabel dan bukan GPIO ESP32. Memilih metadata hardware pada template tidak mengharuskan membeli perangkat tersebut. Pada proyek ini pengirim datanya adalah Python di laptop melalui HTTPS.

## B. Dari screenshot pengguna, mulai di sini

**Screenshot Create New Device:** ini katalog blueprint/contoh. Kolom pencarian dan tombol Arduino/ESP32/Python adalah pemilih/filter contoh, bukan tempat memasukkan nama proyek atau token. Kita akan memakai template proyek sendiri, sehingga siapkan template melalui Developer Zone dahulu. Tombol Start From Scratch memang terlihat pada screenshot, tetapi langkah setelah tombol itu belum terlihat; jangan menebak isinya.

**Screenshot New Datastream:** merah `Field is required` berarti kolom nama belum diisi. `Datastream Name` berisi nama seperti `R valid terakhir`, bukan nomor pin `V0`. Screenshot belum memperlihatkan Virtual Pin atau Data Type; jangan mengisi informasi itu ke kolom nama.

Untuk kembali ke alur yang jelas:

1. Pada modal New Datastream, pilih Cancel jika belum ada konfigurasi yang ingin disimpan.
2. Klik **Developer Zone** pada sidebar kiri seperti pada screenshot kedua.
3. Buka daftar **My Templates / Templates / Device Templates**, sesuai nama yang terlihat pada akun.
4. Jika `JerukDeteksi` sudah ada, buka yang itu. Jangan membuat template duplikat.
5. Jika belum ada, pilih **New Template** dan ikuti bagian C.

Jika menu atau kolom berbeda dari panduan, berhenti pada titik itu dan catat nama menu/kolom yang terlihat. Jangan memilih menu acak, membeli paket, atau mengisi nilai perkiraan untuk melewati layar.

## C. Membuat template satu kali

Isi pengaturan dasar berikut:

| Kolom | Isi | Alasan |
| --- | --- | --- |
| Name | `JerukDeteksi` | Nama rancangan proyek |
| Hardware | `Other` | Pengirim data kita program laptop |
| Connection Type | `WiFi`, jika diminta | Laptop terhubung ke internet lewat jaringan |
| Description | `Klasifikasi warna jeruk menggunakan kamera Android dan YOLO11n di laptop` | Keterangan agar mudah dikenali |

Klik tombol menyimpan yang tersedia, misalnya Done/Create/Save. Setelah tersimpan, buka template `JerukDeteksi`. Template ID yang diawali `TMPL` adalah identitas template; bukan Device Auth Token dan bukan API key Roboflow.

Rujukan alur template dan pilihan Other: [Template Quick Setup resmi](https://docs.blynk.io/en/getting-started/template-quick-setup).

## D. Membuat datastream pertama: V0

1. Di dalam template `JerukDeteksi`, buka **Datastreams**.
2. Jika ada tombol Edit untuk mengubah template, aktifkan mode edit.
3. Pilih **New Datastream**. Jika muncul pilihan jenis, pilih **Virtual Pin**.
4. Pada pengaturan saluran, isi tabel berikut.

| Kolom | Isi untuk V0 | Penjelasan |
| --- | --- | --- |
| Datastream Name / Name | `R valid terakhir` | R adalah komponen merah |
| Display Name | Sama dengan nama, jika kolom tersedia | Nama yang terlihat pada widget |
| Virtual Pin / Pin | `V0` | Harus cocok dengan saluran yang dikirim kode |
| Data Type | `Double` | Rata-rata warna bisa memiliki angka desimal |
| Min Value | `0` | Batas bawah komponen warna |
| Max Value | `255` | Batas atas komponen warna |
| Default Value | `0`, jika diminta | Nilai awal sebelum data masuk |
| Units | Kosong/None jika tidak wajib | RGB tidak memakai satuan cm atau persen |
| Color | Boleh merah, bila tersedia | Hanya warna tampilan, tidak mengubah klasifikasi |

**Double** untuk angka desimal, **Integer** untuk bilangan bulat, dan **String** untuk teks. Jadi nama kategori memakai String, jumlah jeruk memakai Integer, dan rata-rata RGB memakai Double.

Pada angka desimal, ikuti format isian UI; apabila kolom menolak koma, gunakan titik, misalnya `0.5`. Untuk V0 batasnya bilangan bulat `0` dan `255`, sehingga tidak perlu memasukkan angka contoh desimal.

Jika layar masih hanya menunjukkan kolom Datastream Name seperti screenshot:

- Pastikan modal dibuka dari Datastreams **di dalam template**, bukan dari entitas Custom Data lain.
- Isi nama `R valid terakhir`, lalu pindah fokus dengan Tab dan amati apakah pengaturan lain muncul.
- Jangan menganggap pin/tipe otomatis benar hanya karena nama sudah terisi.
- Bila Virtual Pin dan Data Type tetap tidak ditemukan, jangan melanjutkan semua 15 saluran dahulu. Perlu melihat halaman template dan pengaturan lanjutan yang benar-benar tersedia pada akun tersebut.

Pada layout yang lengkap, [dokumentasi resmi pengaturan datastream](https://docs.blynk.io/en/blynk.console/templates/datastreams/datastreams-common-settings) menempatkan nama, pin, tipe dan min/max sebagai pengaturan General. Ini referensi fungsi, bukan jaminan tata letak screenshot akun sama persis.

## E. Menu samping pada jendela datastream

| Menu pada screenshot | Kegunaan | Tindakan awal |
| --- | --- | --- |
| General | Identitas dan pengaturan dasar saluran | Pastikan nama, pin, tipe dan rentang tepat |
| Semantic | Makna/penandaan data | Biarkan bawaan jika tidak dibutuhkan |
| Units | Satuan tampilan | Kosong untuk RGB; cm untuk diameter jika tersedia |
| History | Pengaturan penyimpanan riwayat | Periksa yang tersedia pada paket gratis; diperlukan bila ingin grafik riwayat |
| Expiration | Aturan data menjadi kedaluwarsa | Biarkan bawaan pada setup awal |
| Sync | Sinkronisasi nilai | Biarkan bawaan dahulu; retry aplikasi diurus kode laptop |
| Automations | Penggunaan pada aturan otomatis Blynk | Tidak perlu diaktifkan untuk MVP ini |
| Visibility | Siapa/bagaimana data ditampilkan | Biarkan bawaan kecuali tahu kebutuhan akun |
| Notes | Catatan penjelas | Boleh isi kegunaan saluran |
| API reference | Bantuan penggunaan API | Tidak perlu memasukkan kode di sini |

Jangan menyalakan fitur berbayar hanya agar tampak lengkap. Tugas dasar bisa dimulai dari nilai/label yang tersedia; fitur paket aktual perlu diperiksa pada akun kalian.

## F. Ulangi untuk semua saluran

Setelah V0 tersimpan dan pin/tipe sudah benar, buat sisanya dengan cara yang sama. Nama boleh dibaca manusia, tetapi **pin dan tipe harus cocok** dengan kode aplikasi.

| Pin | Name | Type | Min | Max | Default |
| --- | --- | --- | --- | --- | --- |
| V0 | R valid terakhir | Double | 0 | 255 | 0 |
| V1 | G valid terakhir | Double | 0 | 255 | 0 |
| V2 | B valid terakhir | Double | 0 | 255 | 0 |
| V3 | Diameter valid terakhir | Double | 0 | 30 | 0 |
| V4 | Kategori terakhir | String | — | — | Belum ada hasil |
| V5 | Jumlah mentah | Integer | 0 | 1000000 | 0 |
| V6 | Jumlah setengah matang | Integer | 0 | 1000000 | 0 |
| V7 | Jumlah matang | Integer | 0 | 1000000 | 0 |
| V8 | Status simulasi | String | — | — | Simulasi belum berjalan |
| V9 | Confidence terakhir | Double | 0 | 1 | 0 |
| V10 | Jumlah tolak | Integer | 0 | 1000000 | 0 |
| V11 | ID hasil terakhir | String | — | — | Kosong |
| V12 | Validitas data | String | — | — | Belum ada pengukuran |
| V13 | Waktu pengukuran | String | — | — | Belum ada pengukuran |
| V14 | Sesi | String | — | — | Kosong |

Tanda `—` berarti kolom numeric tidak berlaku untuk String; jangan mengetik karakter `—` ke Blynk. Jika isian default String opsional, boleh kosong. Jika kolom numeric tidak menerima String, periksa lagi Data Type-nya.

V3 memakai unit cm. V9 tetap rentang 0–1: skor 0,87 berarti tampilan 87% bila widget dikonversi, bukan akurasi 87%. Jangan mengubah maksimum V9 menjadi 100 karena kode mengirim skor 0–1.

V12 dan V13 membantu membedakan angka valid terakhir dari hasil baru yang tidak dapat diukur. Default 0 tidak dianggap pembacaan sensor; tunggu event nyata beserta status validitas dan waktunya.

Setelah selesai, simpan perubahan pada masing-masing datastream **dan** simpan/perbarui template jika Blynk menyediakan tombol Save/Apply di level template. Pastikan daftar akhirnya tidak memiliki dua saluran pada pin yang sama.

## G. Membuat device setelah template siap

1. Buka **Devices** pada sidebar kiri.
2. Pilih **Create New Device / New Device**.
3. Gunakan alur yang memilih template buatan sendiri. Jika layar kembali menampilkan katalog seperti screenshot kedua, tombol **Start From Scratch** adalah pintu alur mandiri yang terlihat; setelah diklik, pilih template `JerukDeteksi` ketika pemilih template ditawarkan.
4. Beri nama device `Laptop Kelompok`.
5. Simpan. Buka device yang baru dibuat.

Jangan memilih contoh Weather Monitoring atau board Arduino sebagai pengganti template kita. Kalau sesudah Start From Scratch layar tidak menawarkan pilihan yang dijelaskan, catat layar berikutnya dahulu; jangan menganggap sudah membuat device yang benar.

Pembuatan device dari template dan lokasi credential dirujuk pada [aktivasi manual resmi](https://docs.blynk.io/en/getting-started/activating-devices/manual-device-activation). Contoh kode ESP32 di dokumen resmi tidak dipakai pada proyek ini.

## H. Memasukkan token ke proyek

Pada device, buka **Developer Tools / Device Info / informasi developer**, sesuai nama yang tersedia. Cari **Device Auth Token**. Token ini berbeda dari Template ID maupun key Roboflow.

Buka berkas **`D:\JerukDeteksi\.env`**, bukan `.env.example`. Isi dua baris berikut dengan credential akun sendiri:

```dotenv
BLYNK_SERVER=hostname-server-dari-akun
BLYNK_AUTH_TOKEN=token-device-sendiri
```

Blok di atas hanya bentuk penulisan, bukan nilai yang langsung dapat dipakai. Hostname bisa berupa `blynk.cloud` atau server regional seperti `sgp1.blynk.cloud`; gunakan yang ditunjukkan akun, bukan memilih wilayah secara tebakan. Jangan memasukkan `https://`, path `/external/api`, atau URL lengkap pada `BLYNK_SERVER`.

Tekan **Ctrl+S**. Jangan mengubah `ROBOFLOW_API_KEY` saat memasukkan token Blynk. Jangan mengirim token ke chat, screenshot, laporan atau repository.

Ketika konfigurasi siap, pemeriksaan dan restart server bisa dikerjakan dari laptop. Script pengecekan hanya membaca konfigurasi/pin; tidak mengirim angka sensor palsu.

## I. Menambahkan tampilan dashboard

Pilih dashboard web milik template/device, masuk mode Edit, lalu tambahkan widget penampil nilai yang tersedia. Hubungkan setiap widget ke datastream yang sesuai. Susunan yang disarankan:

1. **Kategori terakhir** → V4.
2. **Mentah / Setengah matang / Matang** → V5, V6, V7.
3. **Tidak terklasifikasi** → V10.
4. **RGB valid terakhir** → V0, V1, V2.
5. **Diameter valid terakhir** → V3.
6. **Status validitas dan waktu** → V12, V13; tempatkan dekat angka RGB/diameter.
7. **Status simulasi** → V8.
8. **Confidence** → V9, judul jelas bahwa ini skor model.
9. **ID hasil** → V11 untuk mencocokkan catatan lokal.

Jika tersedia widget grafik pada paket akun, tambahkan riwayat diameter atau RGB. Nama widget/layout dapat berbeda; fungsi yang dicari adalah menampilkan nilai atau grafik datastream. Tidak perlu membeli paket untuk mengikuti nama widget tertentu.

Dashboard web dan aplikasi Blynk Android bisa memiliki desain terpisah. Untuk tahap awal, dashboard web melalui browser HP sudah dapat menjadi jalur pemantauan. Kamera tetap dibuka melalui aplikasi JerukDeteksi, bukan aplikasi Blynk.

## J. Cara mengetahui setup berhasil

- Device yang dibuat memakai template `JerukDeteksi`.
- V0–V14 ada dan tipe/rentangnya sesuai tabel.
- Script pemeriksaan akses baca berhasil tanpa menampilkan token.
- Setelah keputusan nyata disimpan di aplikasi, ID hasil dan counter yang sama tampil di Blynk.
- Jika HTTPS-only tidak menunjukkan status Online seperti perangkat berkoneksi persisten, gunakan data/waktu event sebagai bukti telemetri dan periksa perilaku status device; jangan menganggap indikator tersebut saja membuktikan atau menggagalkan pengiriman.
- Bila hasil ukuran belum valid, V12 menyatakan tidak tersedia; angka numeric lama tidak boleh diklaim sebagai ukuran buah baru.

Kesalahan umum: membuat datastream di template lain, pin otomatis bergeser, memakai String untuk angka, nilai max counter terlalu kecil, lupa menyimpan template, token milik device lain, atau menaruh API key Roboflow pada token Blynk.

---

Ringkasan teknis dan rujukan tambahan di bawah ini tetap disediakan untuk anggota yang menangani integrasi.

## Template dan datastream

1. Masuk ke [Blynk.Console](https://blynk.cloud).
2. Aktifkan Developer Mode melalui profil bila menu developer belum terlihat.
3. Buka Developer Zone / My Templates, pilih New Template. Nama: `JerukDeteksi`.
4. Pilih hardware **Other** untuk program laptop; pilih konektivitas WiFi bila diminta. Ini metadata template, bukan kewajiban membeli board.
5. Pada pengaturan template, buka Datastreams dan buat Virtual Pin sesuai [CSV pemetaan](../configs/blynk-datastreams.csv). CSV adalah referensi pengisian, bukan klaim Blynk menyediakan impor CSV otomatis.
6. Pastikan V0-V3/V9 bertipe Double; V5-V7/V10 Integer; sisanya String. Simpan perubahan template.

Alur menu template/Other mengikuti [panduan resmi template](https://docs.blynk.io/en/getting-started/template-quick-setup); tipe, virtual pin dan nilai min/max mengikuti [dokumentasi datastream](https://docs.blynk.io/en/blynk.console/templates/datastreams). Jika tampilan akun berbeda, gunakan fungsi yang setara, bukan menebak menu yang tidak terlihat.

## Device dan token

1. Buka Devices → Create New Device.
2. Pilih template `JerukDeteksi`, nama device misalnya `Laptop Kelompok`.
3. Buka device → Developer Tools/Device Info untuk Device Auth Token.
4. Isi `BLYNK_AUTH_TOKEN=` di `.env` laptop, dan `BLYNK_SERVER=` sesuai server regional akun. Jangan memakai token Roboflow atau Template ID pada kolom ini.
5. Simpan `.env`; server aplikasi perlu dijalankan ulang untuk memuat konfigurasi baru.

Pembuatan device dan lokasi token didokumentasikan pada [aktivasi manual Blynk](https://docs.blynk.io/en/getting-started/activating-devices/manual-device-activation). Tutorial resmi juga memuat contoh sketch board; bagian tersebut tidak dipakai pada proyek software ini. Pengiriman aplikasi menggunakan HTTPS API dari laptop.

## Dashboard minimal

- Label kategori V4, counter V5/V6/V7/V10, status simulasi V8.
- Tampilkan **V12 validitas** dan **V13 waktu pengukuran** di dekat angka sensor.
- Angka/gauge RGB V0/V1/V2 dan diameter V3 diberi judul **valid terakhir**, karena nilai invalid tidak dikirim sebagai angka palsu.
- Confidence V9 ditampilkan sebagai skor 0-1, bukan akurasi.
- Label ID event V11 untuk mencocokkan dengan catatan lokal.
- Tambahkan grafik diameter atau RGB jika widget/riwayat tersedia pada paket akun. Simpan template dan terapkan pada device.

Jika pengukuran terbaru invalid, V12 menyatakan tidak tersedia dan angka numeric sebelumnya hanya merupakan **pengukuran valid terakhir**, bukan nilai buah terbaru. Jangan mengklaim angka nol/default saat device baru dibuat sebagai hasil pengukuran.

Dashboard web dan mobile dapat diatur terpisah. Tampilan di browser HP dapat dipakai terlebih dahulu; aplikasi Blynk mobile tidak otomatis menyalin susunan widget web.

## Verifikasi

Script `scripts/check_blynk.py` hanya membaca datastream untuk memeriksa token/server/pin, tidak membuat catatan sortir atau mengirim sensor palsu. Pengiriman hasil pertama dilakukan setelah model menghasilkan keputusan nyata yang dikomit pada aplikasi. Catat event ID dan screenshot hasil yang sama di aplikasi serta Blynk.
