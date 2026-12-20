"""Single serialized worker; absolute counters, no logging of token-bearing URLs."""
import asyncio
import logging
import re
import os
from datetime import datetime
from zoneinfo import ZoneInfo

import httpx
from app.config import LABELS

# The official Blynk API carries its token in the query string. Never let an
# INFO-level HTTP client trace turn a request URL into a credential leak.
logging.getLogger('httpx').setLevel(logging.WARNING)
logging.getLogger('httpcore').setLevel(logging.WARNING)


class CloudLease:
    """OS releases this exclusive byte lock even when a server process exits."""
    def __init__(self, path):
        self.path, self.handle = path, None

    def acquire(self):
        if self.handle:
            return True
        handle = self.path.open('a+b')
        if handle.seek(0, 2) == 0:
            handle.write(b'0')
            handle.flush()
        handle.seek(0)
        try:
            if os.name == 'nt':
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except (OSError, BlockingIOError):
            handle.close()
            return False
        self.handle = handle
        return True

    def close(self):
        if self.handle:
            self.handle.close()
            self.handle = None


class BlynkSync:
    def __init__(self, settings, store):
        self.settings, self.store = settings, store
        self.configured = bool(settings.blynk_token) and bool(re.fullmatch(r'(?:[a-z0-9-]+\.)?blynk\.cloud', settings.blynk_server))
        self.state = 'not_configured' if not self.configured else 'pending'
        self.error = None

    def health(self):
        if hasattr(self.store,'sync_state'):
            latest,synced=self.store.sync_state()
        else:
            synced=int(self.store.setting('synced_sequence','0'))
            snapshot=self.store.cloud_snapshot() if self.configured else None
            latest=snapshot[0]['sequence'] if snapshot else 0
        # Another listener may own the sender, or this process may have restarted.
        # The durable acknowledgement is authoritative in both cases.
        status = self.state
        if self.configured and latest:
            status = 'synced' if latest <= synced else ('sending' if self.state == 'sending' else 'pending')
        return {'configured': self.configured, 'status': status,
                'error': None if status == 'synced' else self.error, 'last_sequence': synced}

    def snapshot(self):
        snapshot = self.store.cloud_snapshot()
        if not snapshot:
            return None
        event, counts = snapshot
        when = datetime.fromisoformat(event['committed_at']).astimezone(ZoneInfo('Asia/Jakarta')).strftime('%d/%m/%Y %H:%M:%S WIB')
        servo = f"Simulasi: {LABELS.get(event['virtual_bin'], 'Tolak')}"
        if event['simulated_servo_angle_deg'] is not None:
            servo += f", {event['simulated_servo_angle_deg']} derajat"
        if event.get('sample_id'):
            servo = f"Foto publik {event['sample_id']} · {servo}"
        params = {'v4': LABELS.get(event['class_name'], 'Tidak terklasifikasi'), 'v5': counts['mentah'], 'v6': counts['setengah_matang'],
                  'v7': counts['matang'], 'v8': servo,
                  'v9': event['confidence'], 'v10': counts['tolak'], 'v11': event['event_id'],
                  'v12': f"RGB: {event['mask_status']}; diameter: {'valid' if event['diameter_cm'] is not None else 'tidak tersedia'}",
                  'v13': when, 'v14': event['session_id']}
        if event.get('public_photos'):
            params['v12'] = f"Total termasuk {event['public_photos']} foto publik · " + params['v12']
        if event.get('rgb_mean') is not None:
            params.update({f'v{i}': v for i, v in enumerate(event['rgb_mean'])})
        if event.get('diameter_cm') is not None:
            params['v3'] = event['diameter_cm']
        return event['sequence'], params

    async def sync_once(self):
        if not self.configured:
            return False
        snapshot = await asyncio.to_thread(self.snapshot)
        synced = int(await asyncio.to_thread(self.store.setting,'synced_sequence','0'))
        if not snapshot or snapshot[0] <= synced:
            if snapshot:
                self.state, self.error = 'synced', None
            return True
        seq, params = snapshot
        self.state = 'sending'
        try:
            async with httpx.AsyncClient(timeout=8, follow_redirects=False, trust_env=False) as client:
                result = await client.get(f'https://{self.settings.blynk_server}/external/api/batch/update',
                                          params={'token': self.settings.blynk_token, **params})
            if result.status_code != 200:
                self.state, self.error = 'pending', f'Blynk HTTP {result.status_code}; periksa token dan datastream.'
                return False
            await asyncio.to_thread(self.store.set_setting,'synced_sequence',str(seq))
            self.state, self.error = 'synced', None
            return True
        except (httpx.HTTPError, ValueError):
            self.state, self.error = 'pending', 'Koneksi cloud gagal; catatan lokal tetap tersimpan.'
            return False

    async def run(self):
        delay = 3
        if getattr(self.store, 'database_url', ''):
            from app.postgres import PostgresLease
            lease = PostgresLease(self.store.database_url, self.store.database_schema)
        else:
            lease = CloudLease(self.store.path.parent / 'cloud-worker.lock')
        try:
            while True:
                if not self.configured:
                    await asyncio.sleep(15)
                    continue
                if not await asyncio.to_thread(lease.acquire):
                    self.state = 'pending'
                    await asyncio.sleep(5)
                    continue
                ok = await self.sync_once()
                delay = 3 if ok else min(delay * 2, 60)
                await asyncio.sleep(delay)
        finally:
            lease.close()
