from collections import defaultdict, deque
from contextlib import asynccontextmanager
from datetime import datetime
from io import StringIO
from pathlib import Path
from typing import Annotated
from uuid import UUID
import asyncio
import csv
import hashlib
import json
import math
import secrets
import threading
import time
import uuid

import cv2
from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, Response, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from app.cloud import BlynkSync
from app.public_samples import PUBLIC_SAMPLES
from app.config import CLASSES, ROOT, Settings
from app.storage import Conflict, Store, utcnow
from app.vision import Detector, brighten_for_detection, camera_color_class, decode_image, measure


class Input(BaseModel):
    model_config = ConfigDict(extra='forbid', allow_inf_nan=False)


class PairInput(Input):
    code: str = Field(pattern=r'^\d{6}$')


class LoginInput(Input):
    access_code: str = Field(min_length=16, max_length=128)


class EventInput(Input):
    analysis_id: UUID
    event_id: UUID


class CalibrationInput(Input):
    geometry: str = Field(pattern=r'^[^\r\n]{1,100}:[1-9][0-9]{1,6}x[1-9][0-9]{1,6}$', max_length=180)
    pixel_span: float = Field(gt=5, le=8000)
    reference_cm: float = Field(gt=.1, le=100)
    small_cm: float = Field(default=6, gt=0, le=50)
    large_cm: float = Field(default=8, gt=0, le=100)
    note: str = Field(min_length=8, max_length=300)


def overlap(a, b):
    x = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    y = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    intersection = x * y
    union = (a[2]-a[0])*(a[3]-a[1]) + (b[2]-b[0])*(b[3]-b[1]) - intersection
    return intersection / union if union > 0 else 0


def create_app(settings=None, detector=None):
    cfg = settings or Settings()
    cfg.validate()
    try:
        store = Store(cfg.data_dir, cfg.database_url, cfg.database_schema)
    except Exception:
        if cfg.cloud_mode:
            raise RuntimeError('Database cloud gagal diinisialisasi. Periksa DATABASE_URL/SSL pada secret server.') from None
        raise
    vision = detector or Detector(cfg)
    if cfg.cloud_mode and not vision.health()['ready']:
        raise RuntimeError('Model ONNX cloud belum valid. Periksa file dan pasangan metadata sebelum deployment.')
    cloud = BlynkSync(cfg, store)
    # Both localhost HTTP and trusted LAN HTTPS can share the project pairing code.
    # Durable sessions survive restart; code rotates after expiry, not per listener.
    with store.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        current_code = store.read_setting(db, 'pairing_code')
        current_expiry = float(store.read_setting(db, 'pairing_expires', '0'))
        if current_code and current_expiry > time.time():
            code, code_expires = current_code, current_expiry
        else:
            code, code_expires = f'{secrets.randbelow(1_000_000):06d}', time.time() + 12 * 3600
            store.write_setting(db, 'pairing_code', code)
            store.write_setting(db, 'pairing_expires', str(code_expires))
    pairing_path = cfg.data_dir / 'pairing.json'
    pairing_path.write_text(json.dumps({'code': code, 'expires_at_unix': code_expires,
                                       'note': 'Kode privat untuk memasangkan HP. Jangan bagikan ke publik.'}, indent=2), encoding='utf-8')
    attempts = defaultdict(deque)
    lock = threading.RLock()
    observed = {}

    @asynccontextmanager
    async def lifespan(app):
        task = asyncio.create_task(cloud.run())
        yield
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

    app = FastAPI(title='JerukDeteksi', version='0.1.0', lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
    app.state.store, app.state.detector, app.state.settings = store, vision, cfg
    app.state.pair_code, app.state.cloud = code, cloud

    @app.middleware('http')
    async def security(request, call_next):
        if cfg.cloud_mode and request.url.path.startswith('/api/') and request.url.path != '/api/health':
            proxy_key = request.headers.get('x-jeruk-proxy-key', '')
            if not secrets.compare_digest(hashlib.sha256(proxy_key.encode()).digest(),
                                          hashlib.sha256(cfg.proxy_secret.encode()).digest()):
                return JSONResponse({'detail': 'Gunakan dashboard resmi untuk mengakses API.'}, status_code=403)
        origin = request.headers.get('origin')
        if request.method not in {'GET', 'HEAD', 'OPTIONS'} and origin:
            from urllib.parse import urlsplit
            allowed_origins = {value.strip().rstrip('/') for value in cfg.public_origins.split(',') if value.strip()}
            if cfg.cloud_mode:
                valid_origin = origin.rstrip('/') in allowed_origins
            else:
                valid_origin = urlsplit(origin).netloc == request.headers.get('host')
            if not valid_origin:
                return JSONResponse({'detail': 'Permintaan harus berasal dari aplikasi yang sama.'}, status_code=403)
        try:
            content_length = int(request.headers.get('content-length', '0'))
        except ValueError:
            return JSONResponse({'detail': 'Content-Length tidak valid.'}, status_code=400)
        if content_length > cfg.max_image_bytes + 65536:
            return JSONResponse({'detail': f'Gambar terlalu besar; maksimal {cfg.max_image_bytes//1024//1024} MB.'}, status_code=413)
        response = await call_next(request)
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['Referrer-Policy'] = 'no-referrer'
        response.headers['Permissions-Policy'] = 'camera=(self), microphone=()'
        response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' blob: data:; media-src 'self' blob:; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
        if request.url.path.startswith('/api/'):
            response.headers['Cache-Control'] = 'no-store'
        return response

    def client(request: Request):
        token = request.cookies.get('jeruk_session', '')
        identity = store.authenticate(token)
        if not identity:
            raise HTTPException(401, 'Pasangkan perangkat dengan kode dari laptop terlebih dahulu.')
        return identity

    def read_upload(file):
        data = file.file.read(cfg.max_image_bytes + 1)
        if len(data) > cfg.max_image_bytes:
            raise HTTPException(413, f'Gambar maksimal {cfg.max_image_bytes//1024//1024} MB.')
        try:
            return decode_image(data, cfg.max_pixels), hashlib.sha256(data).hexdigest()
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from None

    @app.get('/')
    def home():
        return FileResponse(ROOT / 'app/static/index.html')

    @app.get('/api/health')
    def health():
        return {'app': 'JerukDeteksi', 'version': '0.2.0', 'model': vision.health(),
                'mode': cfg.mode, 'auth_mode': 'access_code' if cfg.cloud_mode else 'pairing',
                'max_upload_bytes': cfg.max_image_bytes}

    @app.get('/api/local-pairing')
    def local_pairing(request: Request):
        if cfg.cloud_mode:
            raise HTTPException(404, 'Pairing lokal tidak tersedia pada deployment cloud.')
        if request.client.host not in {'127.0.0.1', '::1', 'testclient'} or request.url.hostname not in {'localhost', '127.0.0.1', 'testserver', '::1'}:
            raise HTTPException(403, 'Kode pairing hanya ditampilkan di laptop melalui localhost.')
        if time.time() >= code_expires:
            raise HTTPException(410, 'Kode kedaluwarsa; jalankan ulang server untuk kode baru.')
        return {'code': code, 'expires_at_unix': code_expires}

    @app.post('/api/pair')
    def pair(body: PairInput, request: Request, response: Response):
        if cfg.cloud_mode:
            raise HTTPException(404, 'Gunakan login cloud.')
        key = request.client.host
        with lock:
            recent = attempts[key]
            while recent and recent[0] < time.time() - 60:
                recent.popleft()
            if len(recent) >= 8:
                raise HTTPException(429, 'Terlalu banyak percobaan. Tunggu satu menit.')
            recent.append(time.time())
            if time.time() > code_expires or not secrets.compare_digest(code, body.code):
                raise HTTPException(401, 'Kode tidak cocok atau kedaluwarsa. Lihat kode pada laptop.')
            token = store.new_client()
        response.set_cookie('jeruk_session', token, max_age=86400, httponly=True,
                            secure=request.url.scheme == 'https', samesite='strict', path='/')
        return {'paired': True, 'session_id': store.setting('session_id')}

    @app.post('/api/login')
    def login(body: LoginInput, request: Request, response: Response):
        if not cfg.cloud_mode:
            raise HTTPException(404, 'Gunakan pairing lokal.')
        # The proxy overwrites this header, so callers cannot choose another rate key.
        address = request.headers.get('x-jeruk-client-ip', request.client.host)
        key = hashlib.sha256(address.encode()).hexdigest()
        with lock:
            recent = attempts[key]
            while recent and recent[0] < time.time() - 60:
                recent.popleft()
            if len(recent) >= 8:
                raise HTTPException(429, 'Terlalu banyak percobaan. Tunggu satu menit.')
            recent.append(time.time())
            if not secrets.compare_digest(hashlib.sha256(body.access_code.encode()).digest(),
                                          hashlib.sha256(cfg.access_code.encode()).digest()):
                raise HTTPException(401, 'Kode akses tidak cocok.')
            token = store.new_client()
        response.set_cookie('jeruk_session', token, max_age=86400, httponly=True,
                            secure=True, samesite='strict', path='/')
        return {'paired': True, 'session_id': store.setting('session_id')}

    @app.get('/api/status')
    def status(identity=Depends(client)):
        raw = store.setting('calibration')
        return {'model': vision.health(), 'cloud': cloud.health(), 'summary': store.summary(),
                'gate': json.loads(store.setting('gate'))['state'], 'calibration': json.loads(raw) if raw else None,
                'captures': capture_counts()}

    def capture_counts():
        with store.connect() as db:
            records = [json.loads(r[0]) for r in db.execute('SELECT payload FROM captures')]
        return {name: sum(1 for r in records if r['class_name'] == name) for name in CLASSES.values()}

    @app.post('/api/analyze')
    def analyze(file: UploadFile = File(...), camera_key: str = Form('upload', max_length=100),
                captured_at: str = Form('', max_length=60), identity=Depends(client)):
        image, digest = read_upload(file)
        sample = PUBLIC_SAMPLES.get(digest)
        source = 'public_photo' if sample else ('camera' if camera_key.startswith('camera:') else 'upload')
        if sample:
            camera_key = f'upload:public:{sample}'
        observer = (identity, sample)
        h, w = image.shape[:2]
        geometry = f'{camera_key}:{w}x{h}'
        frame_id = str(uuid.uuid4())
        base = {'frame_id': frame_id, 'source': source, 'sample_id': sample,
                'captured_at': captured_at or utcnow(), 'image_width': w, 'image_height': h,
                'geometry': geometry, 'ready_to_commit': False}
        if sample:
            base['sample_sha256'] = digest
        with lock:
            if not vision.health()['ready']:
                return base | {'status': 'model_not_ready', 'message': vision.health()['reason']}
            started = time.perf_counter()
            try:
                detections = vision.predict(image)
                if (source == 'camera' and len(detections) == 1
                        and detections[0]['confidence'] < cfg.confidence):
                    initial = detections[0]
                    retry = vision.predict(brighten_for_detection(image))
                    if (len(retry) == 1 and retry[0]['class_id'] == initial['class_id']
                            and retry[0]['confidence'] >= cfg.confidence
                            and overlap(retry[0]['bbox'], initial['bbox']) >= .65):
                        detections = retry
            except Exception:
                raise HTTPException(503, 'Inferensi gagal. Periksa runtime dan checkpoint pada server aplikasi.') from None
            roi = [.10*w, .10*h, .90*w, .90*h]
            valid = [d for d in detections if roi[0] <= (d['bbox'][0]+d['bbox'][2])/2 <= roi[2]
                     and roi[1] <= (d['bbox'][1]+d['bbox'][3])/2 <= roi[3]]
            # Identified files have a separate one-per-hash lock. Never reset the physical camera gate.
            station = store.analysis_settings() if not sample else {}
            gate = json.loads(station['gate']) if not sample else {'state': 'WAITING'}
            now = time.monotonic()
            if not valid:
                observed.pop(observer, None)
                # Object elsewhere in the picture is not proof that it was removed.
                if gate['state'] == 'WAIT_REMOVAL':
                    empty = (gate.get('empty', 0) + 1) if not detections else 0
                    if empty >= cfg.empty_frames:
                        gate = {'state': 'WAITING', 'empty': 0}
                        store.set_setting('gate', json.dumps(gate))
                    elif empty != gate.get('empty', 0):
                        gate['empty'] = empty
                        store.set_setting('gate', json.dumps(gate))
                elif gate['state'] != 'WAITING':
                    store.set_setting('gate', json.dumps({'state': 'WAITING', 'empty': 0}))
                return base | {'status': 'no_object', 'message': 'Letakkan satu jeruk di area ukur.', 'gate': gate['state']}
            if gate['state'] == 'WAIT_REMOVAL':
                if gate.get('empty', 0):
                    gate['empty'] = 0
                    store.set_setting('gate', json.dumps(gate))
                return base | {'status': 'wait_removal', 'message': 'Hasil sudah dicatat. Angkat jeruk hingga area kosong.'}
            if len(detections) != 1 or len(valid) != 1:
                observed.pop(observer, None)
                if gate['state'] != 'WAITING':
                    store.set_setting('gate', json.dumps({'state': 'WAITING', 'empty': 0}))
                return base | {'status': 'multiple_objects', 'message': 'Gunakan satu jeruk pada satu waktu.'}
            detection = valid[0]
            if detection['class_id'] not in CLASSES:
                raise HTTPException(503, 'Model mengembalikan kelas di luar konfigurasi proyek.')
            previous = observed.get(observer)
            accepted = detection['confidence'] >= cfg.confidence
            if source == 'camera' and accepted:
                raw_class_id = detection['class_id']
                class_id = camera_color_class(image, detection)
                if class_id != raw_class_id:
                    detection = detection | {'class_id': class_id, 'raw_class_id': raw_class_id,
                                             'raw_class_name': CLASSES[raw_class_id],
                                             'classification_method': 'yolo_color_check'}
            stable = previous and previous['class_id'] == detection['class_id'] and previous['accepted'] == accepted and previous['geometry'] == geometry and overlap(previous['bbox'], detection['bbox']) >= .65 and now-previous['last'] < cfg.observation_gap_seconds
            observation = {'class_id': detection['class_id'], 'bbox': detection['bbox'], 'geometry': geometry,
                           'count': previous['count']+1 if stable else 1,
                           'since': previous['since'] if stable else now, 'last': now, 'accepted': accepted}
            observed[observer] = observation
            raw = station.get('calibration')
            measurements = measure(image, detection['bbox'], json.loads(raw) if raw else None, geometry)
            if cfg.check_green_color and accepted and detection['class_id'] == 0 and measurements['rgb_mean']:
                red, green, blue = measurements['rgb_mean']
                # Experimental veto for strongly red/orange samples, including possible hand occlusion.
                if red > 1.5 * green and green > 1.15 * blue and red - blue > 40:
                    observed.pop(observer, None)
                    if gate['state'] != 'WAITING':
                        store.set_setting('gate', json.dumps({'state': 'WAITING', 'empty': 0}))
                    return base | {'status': 'color_conflict', 'raw_class_id': 0,
                                   'bbox': detection['bbox'], 'rgb_mean': measurements['rgb_mean'],
                                   'message': 'Model membaca mentah, tetapi warna tengah tampak kemerahan. '
                                              'Letakkan jeruk di alas putih, jauhkan tangan dan ulangi dengan cahaya merata.'}
            payload = base | detection | measurements | {'status': 'detected', 'class_name': CLASSES[detection['class_id']],
                       'model_version': vision.version, 'model_sha256': vision.sha256,
                       'inference_ms': round((time.perf_counter()-started)*1000, 1),
                       'stable_frames': observation['count'],
                       'ready_to_commit': observation['count'] >= cfg.stable_frames and now-observation['since'] >= cfg.stable_seconds}
            if detection['confidence'] < cfg.confidence:
                payload.update(status='rejected', decision_status='rejected', raw_class_id=detection['class_id'],
                               raw_class_name=CLASSES[detection['class_id']], class_id=None, class_name=None,
                               rejection_reason='confidence_below_threshold')
            else:
                payload.update(decision_status='accepted', rejection_reason=None)
            if sample:
                payload['already_recorded'] = bool(store.setting('sample:' + digest))
                if payload['already_recorded'] or not accepted:
                    payload['ready_to_commit'] = False
                if not payload['ready_to_commit']:
                    return payload
                return payload | {'analysis_id': store.save_analysis(identity, payload)}
            if not payload['ready_to_commit']:
                if gate['state'] != 'WAITING':
                    store.set_setting('gate', json.dumps({'state': 'WAITING', 'empty': 0}))
                return payload
            analysis_id = store.save_analysis(identity, payload, station=True)
            return payload | {'analysis_id': analysis_id}

    @app.post('/api/events')
    def commit_event(body: EventInput, identity=Depends(client)):
        with lock:
            try:
                return store.commit(identity, str(body.analysis_id), str(body.event_id), cfg.analysis_ttl)
            except Conflict as exc:
                raise HTTPException(409, str(exc)) from None

    @app.get('/api/events')
    def events(limit: int = 30, offset: int = 0, identity=Depends(client)):
        if not 1 <= limit <= 200 or offset < 0:
            raise HTTPException(422, 'Batas halaman tidak valid.')
        return {'events': store.get_events(limit, offset), 'summary': store.summary()}

    @app.get('/api/events.csv')
    def export_csv(identity=Depends(client)):
        keys = ['sequence', 'event_id', 'session_id', 'captured_at', 'committed_at', 'class_name', 'confidence', 'decision_status', 'rejection_reason',
                'rgb_mean', 'rgb_method', 'diameter_mask_status', 'diameter_cm', 'size_class', 'virtual_bin', 'simulated_servo_angle_deg', 'actuator_mode',
                'model_version', 'model_sha256', 'calibration_id', 'frame_id', 'cloud_status',
                'source', 'sample_id', 'sample_sha256']
        output = StringIO(newline='')
        writer = csv.DictWriter(output, fieldnames=keys, extrasaction='ignore')
        writer.writeheader()
        for record in reversed(store.get_events(1_000_000)):
            cleaned = {}
            for key in keys:
                val = record.get(key)
                if isinstance(val, list):
                    val = json.dumps(val)
                if isinstance(val, str) and val.lstrip().startswith(('=', '+', '-', '@', '\t', '\r')):
                    val = "'" + val
                cleaned[key] = val
            writer.writerow(cleaned)
        return Response('\ufeff' + output.getvalue(), media_type='text/csv; charset=utf-8',
                        headers={'Content-Disposition': 'attachment; filename="jeruk-hasil.csv"'})

    @app.post('/api/calibrations')
    def calibrate(body: CalibrationInput, identity=Depends(client)):
        if body.small_cm >= body.large_cm:
            raise HTTPException(422, 'Batas kecil harus lebih rendah dari batas besar.')
        width, height = map(int, body.geometry.rsplit(':', 1)[1].split('x'))
        if min(width, height) < 48 or width * height > cfg.max_pixels:
            raise HTTPException(422, 'Resolusi gambar acuan di luar batas aplikasi.')
        if body.pixel_span > math.hypot(width, height):
            raise HTTPException(422, 'Jarak antartanda melebihi ukuran gambar acuan.')
        record = body.model_dump() | {'id': str(uuid.uuid4()), 'pixels_per_cm': body.pixel_span/body.reference_cm,
                                      'created_at': utcnow(), 'method': 'manual_reference_estimate'}
        with lock, store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('INSERT INTO calibrations VALUES (?,?)', (record['id'], json.dumps(record)))
            store.write_setting(db, 'calibration', json.dumps(record))
        return record

    @app.delete('/api/calibrations/current')
    def invalidate_calibration(identity=Depends(client)):
        with lock, store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('DELETE FROM settings WHERE key=?', ('calibration',))
        return {'invalidated': True}

    @app.post('/api/captures')
    def capture(file: UploadFile = File(...), class_id: int = Form(...), fruit_id: str = Form(..., min_length=1, max_length=60),
                note: str = Form('', max_length=300), identity=Depends(client)):
        if class_id not in CLASSES:
            raise HTTPException(422, 'Label harus salah satu dari tiga kelas proyek.')
        image, _ = read_upload(file)
        capture_id = str(uuid.uuid4())
        ok, encoded = cv2.imencode('.jpg', image, [cv2.IMWRITE_JPEG_QUALITY, 94])
        if not ok:
            raise HTTPException(422, 'Gambar gagal disimpan.')
        image_data = encoded.tobytes()
        if cfg.cloud_mode:
            from app.capture_storage import store_capture
            try:
                file_reference = store_capture(cfg, CLASSES[class_id], capture_id, image_data)
            except ValueError as exc:
                raise HTTPException(503, str(exc)) from None
        else:
            folder = cfg.data_dir / 'captures' / CLASSES[class_id]
            folder.mkdir(parents=True, exist_ok=True)
            target = folder / f'{capture_id}.jpg'
            target.write_bytes(image_data)
            file_reference = str(target.relative_to(cfg.data_dir))
        record = {'id': capture_id, 'class_id': class_id, 'class_name': CLASSES[class_id], 'fruit_id': fruit_id,
                  'note': note, 'captured_at': utcnow(), 'sha256': hashlib.sha256(image_data).hexdigest(),
                  'file': file_reference, 'source': 'operator_capture',
                  'annotation_status': 'needs_bounding_box_review'}
        if not cfg.cloud_mode:
            target.with_suffix('.json').write_text(json.dumps(record, indent=2), encoding='utf-8')
        with store.connect() as db:
            db.execute('INSERT INTO captures VALUES (?,?)', (capture_id, json.dumps(record)))
        return record

    app.mount('/static', StaticFiles(directory=ROOT / 'app/static'), name='static')
    return app
