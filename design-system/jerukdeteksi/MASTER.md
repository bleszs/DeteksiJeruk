# Sistem visual JerukDeteksi

Pedoman UI/UX Pro Max untuk dashboard operasional, status kosong, dan pemulihan kesalahan diterapkan pada tata letak dan interaksi. Gunakan panel dengan latar solid dan pertahankan kontras teks serta batas kontrol.

| Peran | Nilai |
| --- | --- |
| Latar aplikasi | `#f4f5f3` |
| Panel dan navigasi | `#ffffff` |
| Teks | `#182124` |
| Aksi utama | `#a83e16` |
| Latar navigasi aktif | `#fff0e4` |
| Fokus keyboard | `#315eaa` |
| Tipografi antarmuka | Manrope lokal |
| Data numerik | Cascadia Mono atau monospace sistem |

## Aturan tata letak

- Prioritaskan kamera, hasil, dan aksi pencatatan dalam urutan visual dan DOM.
- Pada desktop, tempatkan kamera dan hasil berdampingan. Pada ponsel, tampilkan kamera lebih dulu dan letakkan navigasi di bawah.
- Gunakan foto contoh hanya untuk menunjukkan posisi awal. Tampilkan label “Contoh penempatan”. Pratinjau kamera dan foto pengguna menempati bingkai yang sama.
- Tempatkan pilihan sumber di atas pratinjau. Letakkan umpan balik di dekat tombol atau isian yang memicunya. Tampilkan kategori dan estimasi diameter sebelum rincian model.
- Tampilkan angka sortir dari data sesi. Gunakan tanda pisah selama data belum tersedia.
- Gunakan bentuk, label teks, fokus keyboard, dan warna secara bersama. Sasaran sentuh utama sekurang-kurangnya 44 piksel CSS.
- Saat menandai acuan, arahkan pengguna ke gambar dan beri tautan kembali ke isian jarak. Koordinat keyboard dan ambang ukuran tersedia di bagian lanjutan.
- Foto penempatan berasal dari [Maria Victoria Portelles di Pexels](https://www.pexels.com/photo/orange-fruit-54369/).

Implementasi dan keputusan lanjutan ada di [DESIGN.md](../../DESIGN.md).
