# Menjalankan training Google Colab

Status 15 Desember 2026: ZIP hasil run Colab pengguna telah diterima dan diverifikasi. Pemeriksaan asli menunjukkan satu perbedaan karena batas NMS ONNX 0,7 saat prediksi PyTorch 0,5. Setelah kode diperbaiki, pemeriksaan ulang lokal 94/94 gambar lulus. Model aplikasi cloud saat ini masih hasil training laptop sambil menunggu pembandingan pada jeruk fisik; pada keputusan gambar sumber yang sama, baseline laptop 93/94 dan model Colab 87/94.

## Sesudah nama GPU muncul

Jalankan tombol ▶ pada setiap sel kode, dari atas ke bawah. Tunggu satu sel selesai sebelum menjalankan sel berikutnya.

1. **Upload dan pemeriksaan dataset.** Pada pemilih berkas, pilih `D:\JerukDeteksi\data\colab\jeruk-colab-input.zip`. Jangan memilih ZIP hasil atau mengekstraknya dahulu. Tunggu sampai tampil `Gambar terverifikasi: 886`. Ini pemeriksaan berkas, belum training.
2. **Training.** Jalankan sel yang berisi `model.train(...)`. Model awal adalah `yolo11n.pt`, lalu dilatih untuk tiga kelas selama 30 epoch. Epoch adalah satu putaran proses belajar menggunakan data training. Lama proses bergantung GPU/layanan; jangan menutup tab atau memilih Run all berulang saat sel masih berjalan.
3. **Evaluasi.** Setelah muncul `Training selesai`, jalankan sel evaluasi. Ini mengukur model pada 94 gambar test sumber yang terpisah. Hasilnya belum menjadi bukti ketepatan pada jeruk kelompok/HP fisik.
4. **Ekspor dan parity ONNX.** Jalankan sel berikutnya. Model `.pt` diubah menjadi `.onnx`, lalu hasilnya dibandingkan pada data test. Jika gagal, hentikan di sini dan catat error; jangan mengganti model aplikasi dengan hasil yang belum lolos pemeriksaan.
5. **Unduh hasil.** Jalankan sel terakhir untuk mengunduh `jeruk-colab-output.zip`. Simpan juga notebook dengan outputnya melalui menu File → Save a copy in Drive. Periksa bahwa berkas ZIP benar-benar ada di Downloads.
6. **Pemeriksaan sebelum deployment.** Beri tahu lokasi ZIP hasil di laptop. Agen memeriksa asal run Colab, checksum, label, evaluasi dan kesesuaian ONNX sebelum memperbarui Railway. Nama berkas saja bukan bukti training selesai.

Tetap gunakan dataset tiga kelas: `0=mentah`, `1=setengah_matang`, `2=matang`. Jangan mengubah angka/label atau parameter untuk mengejar hasil test sumber. Aplikasi cloud dapat dipakai dengan model baseline saat training Colab berjalan.

## Jika sel instalasi versi lama gagal

Traceback pengguna menunjukkan Python 3.13. Pin lama `onnx==1.17.0` tidak memiliki wheel CPython 3.13; pip dapat mencoba membangun dari source. [ONNX 1.19.1](https://pypi.org/project/onnx/1.19.1/#files) memiliki wheel Linux CPython 3.13. Empat wheel paket utama telah diperoleh untuk target tersebut; ini pemeriksaan ketersediaan paket, bukan eksekusi training Colab oleh agen.

Notebook lokal `notebooks/JerukDeteksi_Colab.ipynb` dan generator sudah memakai `onnx==1.19.1`. Jika notebook lama masih terbuka di Colab, mengganti berkas lokal tidak mengubah tab itu. Ganti hanya isi sel kode pertama dengan:

```python
import sys
import subprocess

print('Python aktual:', sys.version.split()[0])
packages = [
    'ultralytics==8.4.238',
    'onnx==1.19.1',
    'onnxruntime==1.32.0',
    'python-dotenv==1.2.4',
]
result = subprocess.run(
    [sys.executable, '-m', 'pip', 'install',
     '--only-binary=onnx,onnxruntime', *packages],
    text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
)
print(result.stdout)
if result.returncode:
    raise RuntimeError('Salin baris ERROR dari log pip di atas.')

import torch
assert torch.cuda.is_available(), (
    'GPU belum aktif/tersedia. Pilih Runtime → Change runtime type → GPU.'
)
print('GPU aktual:', torch.cuda.get_device_name(0))
print('PyTorch aktual:', torch.__version__)
```

Jangan membuat ulang ZIP input ketika memakai notebook yang sudah terbuka: notebook memeriksa checksum arsip yang diberikan. Jika tidak cocok, periksa pasangan notebook/ZIP dahulu, jangan menonaktifkan pengecekan hash.

## Membedakan pesan error

- `CalledProcessError` hanya menjelaskan perintah gagal. Penyebab lebih rinci berada pada baris `ERROR` di log sebelumnya. Salin log itu tanpa token/password.
- `GPU belum aktif/tersedia`: instalasi sudah melewati tahap pip; pilih Runtime → Change runtime type → GPU. Jika kuota GPU tidak tersedia, catat hambatannya tanpa membeli paket otomatis.
- `ZIP berbeda dari paket audit`: arsip input berbeda dari hash notebook. Jangan melanjutkan dengan menghapus assertion.
- Sesi terputus atau runtime direset: berkas di `/content` dapat hilang. Periksa hasil yang sudah tersimpan di Drive/laptop sebelum memutuskan training ulang. Jangan melaporkan hasil dari run yang tidak tersimpan.

Panduan deployment ada di [CLOUD_DEPLOY.md](CLOUD_DEPLOY.md); status publik dan batas bukti di [CLOUD_STATUS.md](CLOUD_STATUS.md).

Untuk audit ZIP hasil yang sudah diunduh, jalankan `python scripts/import_colab_output.py --zip PATH_ZIP --recheck-parity` dari lingkungan proyek yang mempunyai Ultralytics dan ONNX Runtime. Pemeriksaan ulang membuat laporan baru dari model dan 94 gambar lokal; laporan asli di ZIP tetap disimpan. Tidak perlu mengulang training hanya karena bug NMS pemeriksa lama.
