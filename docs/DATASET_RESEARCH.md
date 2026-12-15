# Riset dataset publik

Diperiksa: 14 Desember 2026. Tujuan: menemukan foto jeruk berlabel hijau/kuning-hijau/oranye untuk fine-tuning YOLO11n. Ini hasil pencarian dan pemeriksaan terbatas, bukan persetujuan bahwa seluruh dataset bersih atau sudah diunduh.

## Kandidat utama: buah jeruk

- Penerbit: **Tugas mata kuliah deep learning**, Roboflow Universe.
- [Halaman proyek](https://universe.roboflow.com/tugas-mata-kuliah-deep-learning/buah-jeruk-ufe2l).
- [Versi 1](https://universe.roboflow.com/tugas-mata-kuliah-deep-learning/buah-jeruk-ufe2l/dataset/1), format YOLOv11 tersedia pada antarmuka ekspor.
- Halaman sumber mencantumkan task object detection, **906 gambar** pada overview, **1.458 gambar** pada versi 1, dan lisensi **CC BY 4.0**.
- Nama label sumber: `jeruk mentah`, `jeruk setengah matang`, `jeruk matang`.
- Jumlah overview dan versi ekspor berbeda; jangan menyebut 1.458 buah unik. File anotasi dan distribusi per kelas belum diaudit lokal.

Tiga thumbnail publik berhasil diunduh dan dilihat. Semuanya menunjukkan buah kehijauan dengan variasi latar kebun/lantai. Pratinjau mendukung keberadaan gambar jeruk nyata, tetapi **belum membuktikan cakupan kuning-hijau dan oranye, kualitas semua label, atau kesesuaian kamera meja**. Thumbnail tidak dipakai untuk training/test.

| Preview lokal | Image ID sumber |
| --- | --- |
| `data/research/buah-jeruk-ufe2l/preview_1.jpg` | `01ds5Xk66LMLF3BMIkoL` |
| `data/research/buah-jeruk-ufe2l/preview_2.jpg` | `04yC2xBQ0LdEZwrmVVML` |
| `data/research/buah-jeruk-ufe2l/preview_3.jpg` | `058pADwcLwRMiSNUBPWN` |

URL asli dan atribusi thumbnail tersedia di [catatan sumber preview](../data/research/buah-jeruk-ufe2l/ATTRIBUTION.md).

**Keputusan terkini:** private credential yang diperbaiki pengguna berhasil (HTTP 200), dan arsip resmi 1.458 gambar berhasil diunduh. Kandidat ini menjadi sumber baseline setelah audit/remapping, penyaringan warna dan pengelompokan ulang; baseline terpilih berisi 886 gambar. Lihat `DATA_CARD.md` untuk angka nyata, metode, lisensi dan batasannya. Kegagalan 401 sebelumnya sudah teratasi; URL ekspor bertoken dan credential tidak dicatat.

## Cadangan: fruit-detect oleh BANGKIT

[Halaman proyek](https://universe.roboflow.com/bangkit-2wmvx/fruit-detect-djncd) mencantumkan object detection, CC BY 4.0 dan 672 gambar keseluruhan. Terdapat label jeruk mentah, setengah matang dan matang, bersama label apel serta jeruk busuk.

**Keputusan:** cadangan saja. Perlu menyaring gambar dan anotasi non-target, memeriksa konsistensi visual dan menghitung sisa tiap kelas. Jangan menyatakan seluruh jumlah gambar adalah tiga kelas jeruk. Objek non-target yang masih terlihat tidak boleh sembarangan dihapus labelnya sehingga menjadi contoh background yang membingungkan.

## Kandidat yang tidak langsung sesuai

[Orange Ripeness oleh Rafis Workspace](https://universe.roboflow.com/rafis-workspace-9tp3d/orange-ripeness) mencantumkan kelas ripe, rotten dan unripe di bawah CC BY 4.0. **Tidak dipilih sebagai dataset utama** karena rotten bukan setengah matang. Mengubah nama rotten menjadi setengah matang akan membuat label salah.

## Pemetaan yang direncanakan

| Label sumber kandidat utama | ID proyek | Nama proyek |
| --- | --- | --- |
| `jeruk mentah` | 0 | `mentah` |
| `jeruk setengah matang` | 1 | `setengah_matang` |
| `jeruk matang` | 2 | `matang` |

ID sumber belum diketahui sampai `data.yaml` ekspor dibaca. Semua label diperiksa sebelum remap. Kuning-hijau dan oranye harus diperiksa secara visual, bukan disimpulkan dari nama saja.

## Atribusi yang dipertahankan

Jika kandidat utama digunakan: cantumkan pembuat, nama dataset, URL proyek/versi, tautan lisensi CC BY 4.0, tanggal akses, dan perubahan yang dilakukan (contoh remapping, deduplikasi, split baru). Simpan juga atribusi bawaan arsip. Ini dicatat di dataset card dan laporan. [Ringkasan lisensi penerbit](https://creativecommons.org/licenses/by/4.0/).

## Langkah berikutnya

1. Dapatkan ekspor dataset versi 1 melalui fasilitas resmi Roboflow, tanpa membagikan API key di chat/repository.
2. Audit minimal contoh tiap kelas sebelum menjalankan training penuh, lalu validasi semua anotasi dan distribusinya.
3. Cari tambahan publik atau foto sendiri jika kelas kuning-hijau/oranye tidak sesuai definisi.
4. Tetapkan dataset final hanya setelah audit; rekam checksum, lisensi dan split.
5. Sisihkan pengujian Android/jeruk kelompok yang tidak masuk training.
