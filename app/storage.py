"""SQLite transactions: the event ledger is the source of truth."""
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import secrets
import sqlite3
import time
import uuid

from app.public_samples import PUBLIC_SAMPLES


def utcnow():
    return datetime.now(timezone.utc).isoformat()


class Conflict(Exception):
    pass


class Store:
    def __init__(self, directory: Path, database_url='', database_schema='jeruk'):
        directory.mkdir(parents=True, exist_ok=True)
        self.path = directory / 'jeruk.sqlite3'
        self.database_url = database_url
        self.database_schema = database_schema
        if database_url:
            from app.postgres import initialize
            initialize(database_url, database_schema)
        else:
            with self.connect() as db:
                db.executescript('''
                PRAGMA journal_mode=WAL;
                CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS clients (token_hash TEXT PRIMARY KEY, expires REAL NOT NULL);
                CREATE TABLE IF NOT EXISTS analyses (
                    id TEXT PRIMARY KEY, client TEXT NOT NULL, created REAL NOT NULL,
                    payload TEXT NOT NULL, committed INTEGER NOT NULL DEFAULT 0);
                CREATE TABLE IF NOT EXISTS events (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT, event_id TEXT UNIQUE NOT NULL,
                    analysis_id TEXT UNIQUE NOT NULL, session_id TEXT NOT NULL,
                    class_name TEXT, committed_at TEXT NOT NULL, payload TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS calibrations (id TEXT PRIMARY KEY, payload TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS captures (id TEXT PRIMARY KEY, payload TEXT NOT NULL);
                ''')
        with self.connect() as db:
            db.execute('INSERT OR IGNORE INTO settings VALUES (?,?)', ('session_id', str(uuid.uuid4())))
            db.execute('INSERT OR IGNORE INTO settings VALUES (?,?)', ('gate', json.dumps({'state': 'WAITING', 'empty': 0})))
            db.execute('INSERT OR IGNORE INTO settings VALUES (?,?)', ('synced_sequence', '0'))

    @contextmanager
    def connect(self):
        if self.database_url:
            from app.postgres import connect
            with connect(self.database_url, self.database_schema) as db:
                yield db
            return
        db = sqlite3.connect(self.path, timeout=15)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    @staticmethod
    def read_setting(db, key, default=None):
        row = db.execute('SELECT value FROM settings WHERE key=?', (key,)).fetchone()
        return row[0] if row else default

    @staticmethod
    def write_setting(db, key, value):
        db.execute('INSERT OR REPLACE INTO settings VALUES (?,?)', (key, value))

    def setting(self, key, default=None):
        with self.connect() as db:
            return self.read_setting(db, key, default)

    def set_setting(self, key, value):
        with self.connect() as db:
            self.write_setting(db, key, value)

    def new_client(self):
        token = secrets.token_urlsafe(32)
        digest = hashlib.sha256(token.encode()).hexdigest()
        with self.connect() as db:
            db.execute('DELETE FROM clients WHERE expires<?', (time.time(),))
            db.execute('INSERT INTO clients VALUES (?,?)', (digest, time.time() + 86400))
        return token

    def authenticate(self, token):
        digest = hashlib.sha256(token.encode()).hexdigest()
        with self.connect() as db:
            row = db.execute('SELECT * FROM clients WHERE token_hash=? AND expires>?', (digest, time.time())).fetchone()
        return digest if row else None

    def analysis_settings(self):
        with self.connect() as db:
            rows = db.execute("SELECT key, value FROM settings WHERE key IN ('gate', 'calibration')")
            return {row[0]: row[1] for row in rows}

    def save_analysis(self, client, payload, *, station=False):
        analysis_id = str(uuid.uuid4())
        with self.connect() as db:
            db.execute('DELETE FROM analyses WHERE created<? AND committed=0', (time.time() - 3600,))
            db.execute('INSERT INTO analyses(id,client,created,payload) VALUES (?,?,?,?)',
                       (analysis_id, client, time.time(), json.dumps(payload)))
            if station:
                self.write_setting(db, 'gate', json.dumps({'state': 'OBSERVING', 'analysis_id': analysis_id, 'empty': 0}))
        return analysis_id

    def get_events(self, limit=50, offset=0):
        with self.connect() as db:
            rows = db.execute('SELECT * FROM events ORDER BY sequence DESC LIMIT ? OFFSET ?', (limit, offset)).fetchall()
            synced = int(self.read_setting(db, 'synced_sequence', '0'))
        result = []
        for row in rows:
            value = json.loads(row['payload'])
            value.setdefault('source', 'camera' if value.get('geometry', '').startswith('camera:') else 'upload')
            value.update(sequence=row['sequence'], cloud_status='synced' if row['sequence'] <= synced else 'pending')
            result.append(value)
        return result

    def summary(self):
        with self.connect() as db:
            geometry = "CAST(payload AS jsonb)->>'geometry'" if self.database_url else "json_extract(payload, '$.geometry')"
            row = db.execute(f'''SELECT COUNT(*) total,
                (SELECT COUNT(*) FROM settings WHERE substr(key,1,7)='sample:') public_photos,
                COUNT(CASE WHEN ({geometry}) LIKE ? THEN 1 END) camera_count,
                COUNT(CASE WHEN class_name='mentah' THEN 1 END) mentah,
                COUNT(CASE WHEN class_name='setengah_matang' THEN 1 END) setengah_matang,
                COUNT(CASE WHEN class_name='matang' THEN 1 END) matang,
                COUNT(CASE WHEN class_name IS NULL THEN 1 END) tolak,
                COALESCE(SUM(CASE WHEN sequence>CAST(COALESCE((SELECT value FROM settings WHERE key='synced_sequence'),'0') AS BIGINT) THEN 1 ELSE 0 END),0) pending,
                (SELECT value FROM settings WHERE key='session_id') session_id FROM events''',
                ('camera:%',)).fetchone()
        return {'counts': {k: row[k] for k in ['mentah', 'setengah_matang', 'matang', 'tolak']},
                'total': row['total'], 'pending': row['pending'], 'session_id': row['session_id'],
                'public_photos': row['public_photos'], 'camera_count': row['camera_count']}

    def sync_state(self):
        with self.connect() as db:
            row=db.execute("SELECT COALESCE(MAX(sequence),0) latest, (SELECT value FROM settings WHERE key='synced_sequence') synced FROM events").fetchone()
        return int(row['latest']),int(row['synced'] or 0)

    def commit(self, client, analysis_id, event_id, ttl):
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            existing = db.execute('SELECT * FROM events WHERE event_id=? OR analysis_id=?', (event_id, analysis_id)).fetchone()
            if existing:
                owner = db.execute('SELECT client FROM analyses WHERE id=?', (existing['analysis_id'],)).fetchone()
                if existing['event_id'] != event_id or existing['analysis_id'] != analysis_id or not owner or owner[0] != client:
                    raise Conflict('ID hasil sudah dipakai untuk pengukuran lain.')
                return json.loads(existing['payload']) | {'sequence': existing['sequence']}
            row = db.execute('SELECT * FROM analyses WHERE id=? AND client=?', (analysis_id, client)).fetchone()
            if not row or time.time() - row['created'] > ttl:
                raise Conflict('Analisis kedaluwarsa. Ambil gambar kembali.')
            payload = json.loads(row['payload'])
            if payload.get('status') not in {'detected', 'rejected'} or not payload.get('ready_to_commit'):
                raise Conflict('Hasil belum stabil atau tidak dapat dicatat.')
            gate = json.loads(self.read_setting(db, 'gate'))
            sample = payload.get('sample_id')
            if sample:
                digest = payload.get('sample_sha256')
                if PUBLIC_SAMPLES.get(digest) != sample or payload['status'] != 'detected':
                    raise Conflict('Foto uji belum valid.')
                if self.read_setting(db, 'sample:' + digest):
                    raise Conflict(f'Foto publik {sample} sudah tercatat.')
            elif gate.get('state') == 'WAIT_REMOVAL' or gate.get('analysis_id') != analysis_id:
                raise Conflict('Angkat jeruk sebelum pengukuran berikutnya.')
            if payload.get('calibration_id'):
                raw = self.read_setting(db, 'calibration')
                if not raw or json.loads(raw).get('id') != payload['calibration_id']:
                    raise Conflict('Kalibrasi telah berubah. Analisis ulang jeruk sebelum mencatat hasil.')
            payload.update(event_id=event_id, analysis_id=analysis_id, session_id=self.read_setting(db, 'session_id'),
                           committed_at=utcnow(), actuator_mode='simulation',
                           virtual_bin=payload['class_name'] or 'tolak', simulated_servo_angle_deg={0: 30, 1: 90, 2: 150}.get(payload['class_id']))
            cur = db.execute('INSERT INTO events(event_id,analysis_id,session_id,class_name,committed_at,payload) VALUES (?,?,?,?,?,?)',
                             (event_id, analysis_id, payload['session_id'], payload['class_name'], payload['committed_at'], json.dumps(payload)))
            db.execute('UPDATE analyses SET committed=1 WHERE id=?', (analysis_id,))
            if sample:
                self.write_setting(db, 'sample:' + digest, event_id)
            else:
                self.write_setting(db, 'gate', json.dumps({'state': 'WAIT_REMOVAL', 'empty': 0}))
            return payload | {'sequence': cur.lastrowid}

    def cloud_snapshot(self):
        # One read transaction keeps latest event and absolute counters consistent.
        with self.connect() as db:
            db.execute('BEGIN')
            row = db.execute('SELECT * FROM events ORDER BY sequence DESC LIMIT 1').fetchone()
            if not row:
                return None
            counts = {r['class_name'] or 'tolak': r['n'] for r in db.execute(
                'SELECT class_name,COUNT(*) n FROM events GROUP BY class_name')}
            payload = json.loads(row['payload']) | {'sequence': row['sequence']}
            payload['public_photos'] = db.execute("SELECT COUNT(*) FROM settings WHERE substr(key,1,7)='sample:'").fetchone()[0]
            return payload, {name: counts.get(name, 0) for name in ['mentah', 'setengah_matang', 'matang', 'tolak']}

