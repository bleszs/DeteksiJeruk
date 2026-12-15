"""Cloud access and persistence checks. Real database tests use a disposable private schema."""
import json
from pathlib import Path
import uuid

from dotenv import dotenv_values
from fastapi.testclient import TestClient
import pytest

from app.config import Settings
from app.main import create_app
from app.postgres import PostgresLease, connect_raw, valid_schema, close_pool
from app.storage import Store
from test_app import StubDetector, analyze, stable


def test_cloud_configuration_fails_closed(tmp_path):
    with pytest.raises(ValueError, match='DATABASE_URL'):
        create_app(Settings(mode='cloud', data_dir=tmp_path, database_url=''))
    with pytest.raises(ValueError):
        valid_schema('jeruk; DROP SCHEMA public')


def test_real_postgres_cloud_login_ledger_and_lease(tmp_path):
    # Connection stays private; no mock results ever touch the deployment schema.
    values = dotenv_values(Path(__file__).resolve().parent.parent / '.env.cloud')
    database_url = values.get('DATABASE_URL')
    if not database_url:
        pytest.skip('Private PostgreSQL credential is not configured')
    schema = 'jeruk_test_' + uuid.uuid4().hex[:12]
    config = Settings(mode='cloud', data_dir=tmp_path, database_url=database_url, database_schema=schema,
                      model_path=tmp_path/'test.onnx', access_code='TEST-ACCESS-CODE-ONLY', proxy_secret='TEST-PROXY-KEY-'+'x'*32,
                      public_origins='https://dashboard.example', blynk_token='', stable_frames=2, stable_seconds=0)
    detector = StubDetector()
    first_lease = second_lease = None
    try:
        app = create_app(config, detector)
        with TestClient(app, base_url='https://dashboard.example') as client:
            assert client.get('/api/health').json()['auth_mode'] == 'access_code'
            assert client.get('/api/status').status_code == 403
            client.headers['x-jeruk-proxy-key'] = config.proxy_secret
            client.headers['origin'] = 'https://dashboard.example'
            assert client.get('/api/status').status_code == 401
            assert client.post('/api/login', json={'access_code':'INCORRECT-CODE-ONLY'}).status_code == 401
            response = client.post('/api/login', json={'access_code':config.access_code})
            assert response.status_code == 200
            assert 'Secure' in response.headers['set-cookie'] and 'HttpOnly' in response.headers['set-cookie']
            assert client.get('/api/local-pairing').status_code == 404
            assert client.post('/api/pair',json={'code':'123456'}).status_code == 404
            bad = client.post('/api/login',json={'access_code':config.access_code},headers={'origin':'https://untrusted.example'})
            assert bad.status_code == 403
            result = stable(client)
            assert result['ready_to_commit'],result
            payload={'analysis_id':result['analysis_id'],'event_id':str(uuid.uuid4())}
            assert client.post('/api/events',json=payload).status_code == 200
            assert client.post('/api/events',json=payload).status_code == 200
            assert client.get('/api/status').json()['summary']['total'] == 1
            assert client.get('/api/events').json()['events'][0]['class_name'] == 'mentah'
            assert 'TEST-STUB-ONLY' in client.get('/api/events.csv').text
            assert analyze(client)['status'] == 'wait_removal'
            restarted=Store(tmp_path/'restart',database_url,schema)
            assert restarted.summary()['counts']['mentah'] == 1
            assert json.loads(restarted.setting('gate'))['state'] == 'WAIT_REMOVAL'
            event, counts = restarted.cloud_snapshot()
            assert event['event_id']==payload['event_id'] and counts['mentah']==1
            assert not (tmp_path/'jeruk.sqlite3').exists(), 'Cloud cannot silently fall back to SQLite'
            with restarted.connect() as db:
                row=db.execute("SELECT relrowsecurity FROM pg_class WHERE oid='events'::regclass").fetchone()
                assert row[0] is True
        first_lease=PostgresLease(database_url,schema);second_lease=PostgresLease(database_url,schema)
        assert first_lease.acquire()
        assert not second_lease.acquire()
        first_lease.close()
        assert second_lease.acquire()
    finally:
        if first_lease:first_lease.close()
        if second_lease:second_lease.close()
        close_pool(database_url,schema)
        # Only the explicit random test schema is removed, never jeruk or public.
        assert schema.startswith('jeruk_test_') and valid_schema(schema)
        with connect_raw(database_url,autocommit=True) as connection:
            connection.execute(f'DROP SCHEMA IF EXISTS {schema} CASCADE')
