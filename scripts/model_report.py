"""Write a source-evaluation report using measured artifacts only."""
import csv
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent


if __name__=='__main__':
    metrics_path=ROOT/'data/evaluation/source-baseline/metrics.json'
    metadata_path=ROOT/'models/best.json'
    if not metrics_path.exists() or not metadata_path.exists():raise SystemExit('Evaluasi/checkpoint belum selesai; laporan metrik tidak dibuat.')
    report=json.loads(metrics_path.read_text());model=json.loads(metadata_path.read_text())
    scores=report['metrics'];matrix=report['confusion_matrix_3x4']
    names=report['class_order'];rows=[]
    for name,values in zip(names,matrix):rows.append('| '+name+' | '+' | '.join(map(str,values))+' |')
    def metric(key):
        value=scores.get(key)
        return f'{100*value:.2f}%' if value is not None else 'Tidak tersedia'
    with (metrics_path.parent/'image-predictions.csv').open(newline='',encoding='utf-8') as source:predictions=list(csv.DictReader(source))
    mistakes=[r for r in predictions if r['ground_truth']!=r['prediction']]
    errors=[]
    for row in mistakes[:10]:errors.append(f"| `{row['image_id']}` | {row['ground_truth']} | {row['prediction']} | {row['reason']} |")
    if not errors:errors=['| Tidak ditemukan pada run ini | — | — | Jangan mengarang kasus salah; uji domain nyata masih diperlukan |']
    text=f'''# Hasil baseline YOLO11n

Status: checkpoint kustom dan evaluasi **gambar sumber** selesai. Hasil ini bukan akurasi kamera Android atau pengujian 30 buah fisik.

## Konfigurasi aktual

| Hal | Nilai |
| --- | --- |
| Arsitektur | YOLO11n detection, fine-tuning tiga kelas |
| Run | `{model['version']}` |
| Epoch direncanakan | {model['epochs_requested']} |
| Input | {model['input_size']} piksel |
| Batch training | {model['batch']} |
| Training device | CUDA device {model['training_device']} pada RTX 2050 yang terverifikasi |
| Dataset setelah kurasi | 614 train, 178 validasi, 94 test |
| Confidence keputusan evaluasi | {report['runtime_confidence']} |
| IoU minimum lokalisasi benar | {report['correct_localization_iou']} |

Dataset card dan keterbatasan ada di [DATA_CARD.md](DATA_CARD.md). Sumber: [buah jeruk v1, Roboflow Universe](https://universe.roboflow.com/tugas-mata-kuliah-deep-learning/buah-jeruk-ufe2l/dataset/1), CC BY 4.0. Data kurasi memilih contoh warna jelas; tidak menambahkan label sintetis atau mengubah hue.

## Hasil pada test sumber

| Metrik | Hasil aktual |
| --- | --- |
| Jumlah gambar | {report['total_images']} |
| Keputusan benar dengan lokalisasi sesuai | {report['correct_decisions']} |
| Akurasi keputusan per gambar, termasuk tolak | {report['decision_accuracy_percent']:.2f}% |
| Precision detector | {metric('metrics/precision(B)')} |
| Recall detector | {metric('metrics/recall(B)')} |
| mAP@50 | {metric('metrics/mAP50(B)')} |
| mAP@50–95 | {metric('metrics/mAP50-95(B)')} |
| Median inferensi model saat evaluasi GPU | {report['inference_ms_median']:.2f} ms |
| p95 inferensi model saat evaluasi GPU | {report['inference_ms_p95']:.2f} ms |

Latensi di atas berasal dari profiler inferensi pada GPU evaluasi; bukan capture-ke-hasil melalui HP atau latensi deployment CPU. mAP/precision/recall berbeda dari akurasi keputusan. Tidak membulatkan confidence model menjadi hasil akurasi.

## Confusion matrix keputusan

Baris: label sumber. Kolom: prediksi. Kolom terakhir mencakup tolak, tidak terdeteksi, multi-object, di luar ROI atau lokalisasi tidak sesuai. Semua gambar tetap masuk penyebut.

| Aktual | Mentah | Setengah matang | Matang | Tolak/gagal |
| --- | ---: | ---: | ---: | ---: |
{chr(10).join(rows)}

Matriks 3x3 tersedia dalam JSON dengan tiga kolom pertama; jumlahnya dapat lebih kecil dari total gambar bila ada penolakan. Jangan menyembunyikan kolom tolak ketika melaporkan akurasi end-to-end.

## Kesalahan yang tercatat

| Gambar | Aktual | Prediksi | Keterangan |
| --- | --- | --- | --- |
{chr(10).join(errors)}

Seluruh prediksi ada di `data/evaluation/source-baseline/image-predictions.csv`. Daftar di atas memakai urutan evaluasi, bukan contoh sukses yang dipilih untuk memperindah hasil.

## Batas kesimpulan

- Kelompok kemiripan/flip tidak sama dengan identitas buah yang terverifikasi. Buah sama dari sudut lain dapat muncul di split berbeda; skor ini eksploratif dan dapat optimistis.
- Foto dominan kebun dan beberapa lantai. Kondisi meja, varietas dan cahaya kamera Android kelompok belum diwakili dengan cukup bukti.
- Evaluasi 94 gambar tidak memenuhi pengganti uji 30 buah fisik, 10 per kelas. Belum ada klaim akurasi lapangan, ketelitian diameter, keberhasilan Blynk nyata atau demo 15 jeruk fisik.
- Buah dengan warna ambigu dapat ditolak. Kadar gula, berat dan kondisi dalam buah tidak diukur.

## Penelusuran

Checkpoint SHA-256: `{model['sha256']}`.

Manifest test/dataset SHA-256: `{report['manifest_sha256']}`.

Sumber angka: `data/evaluation/source-baseline/metrics.json`; konfigurasi training dan versi runtime: `models/best.json`, `runs/{model['version']}/args.yaml`, dan `requirements.training.lock.txt`. Checkpoint dipilih melalui validation, lalu dievaluasi pada test sumber; test tidak digunakan untuk memilih epoch tambahan.
'''
    target=ROOT/'docs/MODEL_REPORT.md';target.write_text(text,encoding='utf-8')
    print(f'Laporan hasil terukur ditulis: {target}')
