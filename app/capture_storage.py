"""Private Supabase Storage uploads; credential never goes to the browser."""
import re

import httpx


def store_capture(settings, class_name, capture_id, encoded):
    if not settings.supabase_url.startswith('https://') or not settings.supabase_key:
        raise ValueError('Koleksi foto cloud memerlukan konfigurasi Supabase Storage pada server.')
    if not re.fullmatch(r'[a-z0-9-]+', settings.capture_bucket):
        raise ValueError('Nama bucket Supabase tidak valid.')
    path = f'{class_name}/{capture_id}.jpg'
    headers = {'apikey': settings.supabase_key, 'Authorization': f'Bearer {settings.supabase_key}',
               'Content-Type': 'image/jpeg', 'x-upsert': 'false'}
    try:
        response = httpx.post(f'{settings.supabase_url.rstrip("/")}/storage/v1/object/{settings.capture_bucket}/{path}',
                              headers=headers, content=encoded, timeout=20, trust_env=False)
        if response.status_code not in {200, 201}:
            raise ValueError('Upload koleksi gagal. Periksa bucket privat dan credential Storage pada server.')
    except httpx.HTTPError:
        raise ValueError('Supabase Storage tidak terjangkau; foto belum dicatat.') from None
    return f'supabase://{settings.capture_bucket}/{path}'
