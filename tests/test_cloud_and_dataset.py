import asyncio
import json
import zipfile

import httpx
import pytest

from app.cloud import BlynkSync, CloudLease
from scripts.import_dataset import safe_extract


class SnapshotStore:
    def __init__(self):
        self.synced='0'
    def setting(self,key,default=None):return self.synced
    def set_setting(self,key,value):self.synced=value
    def cloud_snapshot(self):
        return ({'sequence':1,'class_name':'matang','virtual_bin':'matang','simulated_servo_angle_deg':150,
                 'confidence':.9,'event_id':'TEST-ONLY','mask_status':'invalid','diameter_cm':None,
                 'rgb_mean':None,'committed_at':'2026-12-14T00:00:00Z','session_id':'TEST'},
                {'mentah':0,'setengah_matang':0,'matang':1,'tolak':0})


def test_blynk_retry_absolute_counters_and_no_invalid_numbers(monkeypatch):
    from app.config import Settings
    config=Settings(blynk_token='TEST-TOKEN-NOT-REAL')
    store=SnapshotStore();worker=BlynkSync(config,store)
    requests=[];responses=[500,200]
    def handle(request):
        requests.append(request)
        return httpx.Response(responses.pop(0))
    original=httpx.AsyncClient
    monkeypatch.setattr(httpx,'AsyncClient',lambda **kwargs:original(transport=httpx.MockTransport(handle),**kwargs))
    assert asyncio.run(worker.sync_once()) is False
    assert store.synced=='0'
    assert asyncio.run(worker.sync_once()) is True
    assert store.synced=='1'
    assert len(requests)==2
    for request in requests:
        assert request.url.params['v7']=='1'
        assert 'v3' not in request.url.params and 'v0' not in request.url.params
        assert request.url.params['v4']=='Matang'
        assert request.url.params['v13']=='14/12/2026 07:00:00 WIB'
    assert asyncio.run(worker.sync_once()) is True and len(requests)==2


def test_blynk_sends_calibrated_diameter_to_v3_only_for_valid_result():
    from app.config import Settings

    class CalibratedStore(SnapshotStore):
        def cloud_snapshot(self):
            event, counts = super().cloud_snapshot()
            event['diameter_cm'] = 6.42
            return event, counts

    worker = BlynkSync(Settings(blynk_token='TEST-TOKEN-NOT-REAL'), CalibratedStore())
    _, params = worker.snapshot()
    assert params['v3'] == 6.42
    assert 'diameter: valid' in params['v12']


def test_cloud_error_does_not_leak_token(monkeypatch):
    from app.config import Settings
    worker=BlynkSync(Settings(blynk_token='TEST-SECRET'),SnapshotStore())
    def handle(request):raise httpx.ConnectError('TEST-SECRET url',request=request)
    original=httpx.AsyncClient
    monkeypatch.setattr(httpx,'AsyncClient',lambda **kwargs:original(transport=httpx.MockTransport(handle),**kwargs))
    assert not asyncio.run(worker.sync_once())
    assert 'TEST-SECRET' not in json.dumps(worker.health())


def test_cloud_health_restores_acknowledgement_without_resending(monkeypatch):
    from app.config import Settings
    store = SnapshotStore()
    store.synced = '1'
    worker = BlynkSync(Settings(blynk_token='TEST-ONLY'), store)
    def unexpected_request(**kwargs):
        pytest.fail('Acknowledged snapshots must not be sent again after restart')
    monkeypatch.setattr(httpx, 'AsyncClient', unexpected_request)
    assert worker.health()['status'] == 'synced'
    assert asyncio.run(worker.sync_once()) is True
    assert worker.health()['last_sequence'] == 1
    store.synced = '0'
    # A new unsent event must override an older in-memory synced state.
    assert worker.health()['status'] == 'pending'


def test_only_one_cloud_worker_can_own_database(tmp_path):
    first=CloudLease(tmp_path/'worker.lock');second=CloudLease(tmp_path/'worker.lock')
    try:
        assert first.acquire()
        assert not second.acquire()
        first.close()
        assert second.acquire()
    finally:
        first.close();second.close()


@pytest.mark.parametrize('name',['../escape.txt','C:/escape.txt','..\\escape.txt','/absolute.txt'])
def test_archive_cannot_escape_workspace(tmp_path,name):
    archive=tmp_path/'bad.zip'
    with zipfile.ZipFile(archive,'w') as z:z.writestr(name,'not data')
    with pytest.raises(ValueError):safe_extract(archive,tmp_path/'destination')
