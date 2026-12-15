"""Read-only Blynk configuration check; never emits credential or default readings as results."""
from pathlib import Path
import logging
import re

from dotenv import dotenv_values
import httpx

ROOT=Path(__file__).resolve().parent.parent
logging.getLogger('httpx').setLevel(logging.WARNING)
logging.getLogger('httpcore').setLevel(logging.WARNING)


if __name__=='__main__':
    config=dotenv_values(ROOT/'.env')
    token=config.get('BLYNK_AUTH_TOKEN','');server=config.get('BLYNK_SERVER','blynk.cloud')
    if not token:raise SystemExit('Isi BLYNK_AUTH_TOKEN di .env lokal setelah membuat device; jangan kirim token ke chat.')
    if not re.fullmatch(r'(?:[a-z0-9-]+\.)?blynk\.cloud',server):raise SystemExit('BLYNK_SERVER harus hostname regional blynk.cloud yang sah.')
    params=[('token',token)]+[(f'v{i}','') for i in range(15)]
    try:
        response=httpx.get(f'https://{server}/external/api/get',params=params,timeout=10,follow_redirects=False)
        if response.status_code!=200:raise SystemExit(f'Pemeriksaan Blynk HTTP {response.status_code}. Periksa token, server regional, dan Virtual Pin V0-V14.')
        data=response.json()
        if not isinstance(data,dict):raise SystemExit('Respons datastream belum sesuai. Periksa konfigurasi device.')
        not_returned=[f'v{i}' for i in range(15) if f'v{i}' not in data]
        empty=[];missing=[]
        for pin in not_returned:
            single=httpx.get(f'https://{server}/external/api/get',params=[('token',token),(pin,'')],timeout=10,follow_redirects=False)
            if single.status_code==200:
                continue
            try:reason=single.json().get('error',{}).get('message','')
            except ValueError:reason=''
            if single.status_code==400 and "doesn't have any value yet" in reason:
                empty.append(pin)
            else:
                missing.append(pin)
        if missing:raise SystemExit('Pin belum dapat diverifikasi: '+', '.join(missing)+'. Periksa keberadaan pin pada template device.')
        import json
        report={'configured_pins':[f'v{i}' for i in range(15)],'pins_without_first_value':empty,
                'server':server,'read_check_passed':True,'sensor_values_sent_by_check':False,'real_measurement_delivery':'not yet verified'}
        folder=ROOT/'data/verification';folder.mkdir(parents=True,exist_ok=True)
        (folder/'blynk-readiness.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        print('Token/server dan keberadaan V0-V14 berhasil diverifikasi.')
        if empty:print('Saluran belum memiliki nilai pertama (normal sebelum pengukuran): '+', '.join(empty))
        print('Pemeriksaan hanya membaca; tidak ada sensor contoh atau catatan sortir yang dikirim.')
    except (httpx.HTTPError,ValueError):raise SystemExit('Koneksi/respons Blynk gagal; token dan URL privat tidak ditampilkan.') from None
