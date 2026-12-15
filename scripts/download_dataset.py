"""Official Roboflow API export. Never prints token-bearing responses or URLs."""
import argparse
import hashlib
import json
import os
import logging
from pathlib import Path
import sys

import httpx
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
logging.getLogger('httpx').setLevel(logging.WARNING)
logging.getLogger('httpcore').setLevel(logging.WARNING)
load_dotenv(ROOT/'.env')
PROJECT = 'tugas-mata-kuliah-deep-learning/buah-jeruk-ufe2l'


def download(output):
    key = os.getenv('ROBOFLOW_API_KEY')
    if not key:
        raise SystemExit('Ekspor resmi memerlukan API key Roboflow. Isi ROBOFLOW_API_KEY di .env lokal, atau unduh ZIP resmi dan gunakan import_dataset.py. Jangan kirim key ke chat.')
    if key.startswith('rf_'):
        raise SystemExit('Key yang diisi bertipe publishable (rf_), bukan private. Ganti ROBOFLOW_API_KEY dengan Private API Key pada Settings > API Keys, lalu simpan .env.')
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise SystemExit('Berkas tujuan sudah ada; gunakan nama baru.')
    try:
        with httpx.Client(timeout=60, follow_redirects=True) as client:
            response = client.get(f'https://api.roboflow.com/{PROJECT}/1/yolov8', params={'api_key': key})
            if response.status_code != 200:
                raise SystemExit(f'Ekspor resmi belum berhasil (HTTP {response.status_code}). Periksa izin akun dan versi dataset.')
            url = response.json().get('export', {}).get('link')
            if not url or not url.startswith('https://'):
                raise SystemExit('Server belum memberikan link ekspor HTTPS. Coba ekspor ZIP melalui antarmuka resmi.')
            digest = hashlib.sha256()
            total = 0
            with client.stream('GET', url) as archive:
                if archive.status_code != 200:
                    raise SystemExit(f'Unduhan gagal (HTTP {archive.status_code}).')
                with output.open('xb') as target:
                    for chunk in archive.iter_bytes():
                        total += len(chunk)
                        if total > 2_000_000_000:
                            raise SystemExit('Arsip melebihi batas unduhan 2 GB. Berkas parsial tidak boleh diimpor.')
                        digest.update(chunk)
                        target.write(chunk)
    except (httpx.HTTPError, ValueError):
        raise SystemExit('Akses ekspor gagal. Periksa koneksi/akun; token tidak dicetak.') from None
    metadata = {'source': f'https://universe.roboflow.com/{PROJECT}/dataset/1', 'license': 'CC BY 4.0 (verify archive notices)',
                'sha256': digest.hexdigest(), 'bytes': total, 'format': 'yolov8 detection TXT/YAML; compatible YOLO11'}
    output.with_suffix('.source.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    print(f'Arsip tersimpan: {output}. Jalankan audit/impor sebelum training.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=ROOT/'data/downloads/buah-jeruk-v1.zip')
    download(parser.parse_args().output)
