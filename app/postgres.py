"""Small DB-API adapter for the application's fixed SQL, backed by real PostgreSQL."""
from contextlib import contextmanager
from pathlib import Path
import hashlib
import re
import threading
import logging

_pools = {}
_pool_lock = threading.Lock()
logging.getLogger('psycopg.pool').setLevel(logging.CRITICAL)


def connection_kwargs(database_url):
    from urllib.parse import urlsplit
    return {'connect_timeout':10,'prepare_threshold':None,
            'sslmode':'disable' if urlsplit(database_url).hostname in {'localhost','127.0.0.1','::1'} else 'require'}


def get_pool(database_url, schema):
    from psycopg_pool import ConnectionPool
    key=(database_url,valid_schema(schema))
    with _pool_lock:
        if key not in _pools or _pools[key].closed:
            def configure(raw):
                raw.execute(f'SET search_path TO {valid_schema(schema)}, public')
                raw.commit()
            _pools[key]=ConnectionPool(database_url,kwargs=connection_kwargs(database_url),
                                       min_size=1,max_size=3,timeout=15,configure=configure,open=True)
        return _pools[key]


def close_pool(database_url, schema):
    with _pool_lock:
        pool=_pools.pop((database_url,schema),None)
    if pool:pool.close()


def valid_schema(schema):
    if not re.fullmatch(r'[a-z][a-z0-9_]{0,62}', schema):
        raise ValueError('Nama schema database tidak valid.')
    return schema


def lock_key(schema, purpose):
    return int.from_bytes(hashlib.sha256(f'{schema}:{purpose}'.encode()).digest()[:8], 'big', signed=True)


class Row(dict):
    def __getitem__(self, key):
        return list(self.values())[key] if isinstance(key, int) else super().__getitem__(key)


class Result:
    def __init__(self, cursor, returning_sequence=False):
        self.cursor = cursor
        self.lastrowid = cursor.fetchone()[0] if returning_sequence else None

    def _row(self, values):
        return None if values is None else Row(zip([column.name for column in self.cursor.description], values))

    def fetchone(self):
        return self._row(self.cursor.fetchone())

    def fetchall(self):
        return [self._row(row) for row in self.cursor.fetchall()]

    def __iter__(self):
        return iter(self.fetchall())


class Connection:
    def __init__(self, connection, schema):
        self.connection = connection
        self.schema = valid_schema(schema)

    def execute(self, sql, parameters=()):
        statement = sql.strip()
        if statement == 'BEGIN IMMEDIATE':
            # Serialize station mutations across processes, not merely threads.
            statement = 'SELECT pg_advisory_xact_lock(%s)'
            parameters = (lock_key(self.schema, 'station'),)
        elif statement == 'BEGIN':
            statement = 'SET TRANSACTION ISOLATION LEVEL REPEATABLE READ'
        elif statement.startswith('INSERT OR IGNORE INTO settings'):
            statement = statement.replace('INSERT OR IGNORE', 'INSERT') + ' ON CONFLICT (key) DO NOTHING'
        elif statement.startswith('INSERT OR REPLACE INTO settings'):
            statement = statement.replace('INSERT OR REPLACE', 'INSERT') + ' ON CONFLICT (key) DO UPDATE SET value=EXCLUDED.value'
        returning_sequence = statement.startswith('INSERT INTO events(')
        if returning_sequence:
            statement += ' RETURNING sequence'
        cursor = self.connection.execute(statement.replace('?', '%s'), parameters)
        return Result(cursor, returning_sequence)


def connect_raw(database_url, *, autocommit=False, schema='jeruk'):
    import psycopg
    # Supabase Session pooler, port 5432; TLS required in production.
    raw = psycopg.connect(database_url, autocommit=True, **connection_kwargs(database_url))
    raw.execute(f'SET search_path TO {valid_schema(schema)}, public')
    raw.autocommit = autocommit
    return raw


@contextmanager
def connect(database_url, schema='jeruk'):
    with get_pool(database_url,schema).connection() as raw:
        yield Connection(raw, schema)


def initialize(database_url, schema='jeruk'):
    valid_schema(schema)
    path = Path(__file__).resolve().parent.parent / 'supabase/migrations/001_jeruk.sql'
    source = path.read_text(encoding='utf-8').replace('jeruk.',schema+'.').replace('SCHEMA IF NOT EXISTS jeruk;',f'SCHEMA IF NOT EXISTS {schema};')
    with get_pool(database_url,schema).connection() as raw:
        raw.execute(source, prepare=False)


class PostgresLease:
    """Session advisory lock; use Supabase Session pooler, never transaction pooler."""
    def __init__(self, database_url, schema='jeruk'):
        self.database_url = database_url
        self.schema = valid_schema(schema)
        self.connection = None

    def acquire(self):
        try:
            if self.connection and not self.connection.closed:
                self.connection.execute('SELECT 1')
                return True
            raw = connect_raw(self.database_url, autocommit=True, schema=self.schema)
            if raw.execute('SELECT pg_try_advisory_lock(%s)',(lock_key(self.schema,'cloud'),)).fetchone()[0]:
                self.connection = raw
                return True
            raw.close()
        except Exception:
            self.close()
        return False

    def close(self):
        if self.connection:
            self.connection.close()
            self.connection = None
