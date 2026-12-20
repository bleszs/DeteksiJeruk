"""Behavior tests use explicit stubs and temporary databases only, never project results."""
from io import BytesIO
import json
import uuid

from fastapi.testclient import TestClient
from PIL import Image, ImageDraw
import pytest

from app.config import Settings
from app.main import create_app
from app.vision import Detector, decode_image, measure


class StubDetector:
    version = 'TEST-STUB-ONLY'
    sha256 = '0' * 64
    def __init__(self):
        self.detections = [{'class_id': 0, 'confidence': .9, 'bbox': [50, 50, 150, 150]}]
    def health(self):
        return {'ready': True, 'reason': None, 'version': self.version, 'sha256': self.sha256}
    def predict(self, image):
        return self.detections


def image_bytes(color='green'):
    image = Image.new('RGB', (200, 200), 'white')
    ImageDraw.Draw(image).ellipse((52,52,148,148), fill=color)
    output=BytesIO();image.save(output,format='JPEG');return output.getvalue()


@pytest.fixture
def setup(tmp_path):
    config=Settings(data_dir=tmp_path,model_path=tmp_path/'absent.pt',stable_frames=2,stable_seconds=0)
    detector=StubDetector();app=create_app(config,detector)
    with TestClient(app) as client:
        assert client.post('/api/pair',json={'code':app.state.pair_code}).status_code==200
        yield app,client,detector


def analyze(client, **extra):
    response=client.post('/api/analyze',files={'file':('fruit.jpg',image_bytes(),'image/jpeg')},data=extra)
    assert response.status_code==200,response.text
    return response.json()


def stable(client):
    analyze(client);return analyze(client)


def test_public_photo_verification_and_duplicate_lock(setup, monkeypatch):
    import hashlib
    from app.public_samples import PUBLIC_SAMPLES
    app, client, detector = setup
    monkeypatch.setitem(PUBLIC_SAMPLES, hashlib.sha256(image_bytes()).hexdigest(), 'P01')
    gate = json.dumps({'state':'WAIT_REMOVAL','empty':0})
    app.state.store.set_setting('gate', gate)
    detector.detections[0]['confidence'] = .35
    low = stable(client)
    assert not low['ready_to_commit'] and 'analysis_id' not in low
    detector.detections[0]['confidence'] = .9
    first = stable(client)
    second = analyze(client)
    assert first['source']=='public_photo' and first['sample_id']=='P01'
    assert first['diameter_cm'] is None
    body = dict(event_id=str(uuid.uuid4()), analysis_id=first['analysis_id'])
    for _ in range(2):
        assert client.post('/api/events',json=body).status_code==200
    other = dict(event_id=str(uuid.uuid4()),analysis_id=second['analysis_id'])
    assert client.post('/api/events',json=other).status_code==409
    assert analyze(client)['already_recorded']
    assert app.state.store.setting('gate')==gate
    summary = app.state.store.summary()
    assert summary['camera_count']==0 and summary['public_photos']==summary['total']==1
    _, pins = app.state.cloud.snapshot()
    assert 'Foto publik P01' in pins['v8'] and '1 foto publik' in pins['v12']
    assert 'public_photo,P01' in client.get('/api/events.csv').text


def test_trial_color_conflict_invalidates_stability_and_prior_commit(tmp_path):
    config = Settings(data_dir=tmp_path, stable_frames=2, stable_seconds=0,
                      check_green_color=True, blynk_token='', database_url='', mode='local')
    detector = StubDetector()
    app = create_app(config, detector)
    with TestClient(app) as client:
        client.post('/api/pair', json={'code': app.state.pair_code}).raise_for_status()
        before = stable(client)
        assert before['ready_to_commit']
        for color in [(97, 30, 12), (235, 121, 15)]:
            result = client.post('/api/analyze', files={'file': ('fruit.jpg', image_bytes(color), 'image/jpeg')}).json()
            assert result['status'] == 'color_conflict'
            assert not result['ready_to_commit'] and 'analysis_id' not in result and 'class_name' not in result
        assert client.post('/api/events', json={'analysis_id': before['analysis_id'],
                                                 'event_id': str(uuid.uuid4())}).status_code == 409
        assert analyze(client)['stable_frames'] == 1
        assert app.state.store.summary()['total'] == 0
        detector.detections[0]['class_id'] = 2
        assert client.post('/api/analyze', files={'file': ('fruit.jpg', image_bytes('orange'), 'image/jpeg')}).json()['class_name'] == 'matang'


def test_auth_and_pairing_security(setup):
    app,client,_=setup
    with TestClient(app) as unauth:
        assert unauth.get('/api/events').status_code==401
        assert unauth.post('/api/pair',json={'code':'bad'}).status_code==422
        assert unauth.get('/api/local-pairing',headers={'host':'attacker.example'}).status_code==403
        assert unauth.post('/api/pair',json={'code':app.state.pair_code},headers={'origin':'https://attacker.example'}).status_code==403
        assert unauth.post('/api/pair',json={'code':app.state.pair_code}).status_code==200
        assert 'httponly' in unauth.cookies.__repr__().lower() or 'HttpOnly' in unauth.post('/api/pair',json={'code':app.state.pair_code}).headers['set-cookie']


def test_missing_model_never_creates_predictions(tmp_path):
    config=Settings(data_dir=tmp_path,model_path=tmp_path/'missing.pt')
    app=create_app(config)
    with TestClient(app) as client:
        client.post('/api/pair',json={'code':app.state.pair_code})
        result=analyze(client)
        assert result['status']=='model_not_ready'
        assert 'class_id' not in result and 'confidence' not in result
        response=client.post('/api/events',json={'analysis_id':str(uuid.uuid4()),'event_id':str(uuid.uuid4())})
        assert response.status_code==409
        assert app.state.store.summary()['total']==0


def test_bad_model_metadata_prevents_loading(tmp_path):
    path=tmp_path/'best.pt';path.write_bytes(b'not a model')
    path.with_suffix('.json').write_text(json.dumps({'architecture':'yolo11n','sha256':'wrong','classes':['mentah','setengah_matang','matang']}))
    detector=Detector(Settings(data_dir=tmp_path/'data',model_path=path))
    assert detector.health()['ready'] is False
    assert 'checksum' in detector.reason


def test_idempotent_event_and_no_duplicate_analysis(setup):
    app,client,_=setup
    result=stable(client);assert result['ready_to_commit']
    payload={'analysis_id':result['analysis_id'],'event_id':str(uuid.uuid4())}
    first=client.post('/api/events',json=payload)
    assert first.status_code==200,first.text
    assert first.json()['actuator_mode']=='simulation'
    again=client.post('/api/events',json=payload)
    assert again.status_code==200 and again.json()['event_id']==first.json()['event_id']
    assert app.state.store.summary()['total']==1
    duplicate=client.post('/api/events',json=payload|{'event_id':str(uuid.uuid4())})
    assert duplicate.status_code==409
    assert analyze(client)['status']=='wait_removal'


def test_stale_analysis_cannot_commit_after_object_leaves(setup):
    app,client,detector=setup
    result=stable(client);detector.detections=[];analyze(client)
    response=client.post('/api/events',json={'analysis_id':result['analysis_id'],'event_id':str(uuid.uuid4())})
    assert response.status_code==409
    assert app.state.store.summary()['total']==0


def test_calibration_rejects_reference_span_outside_image(setup):
    _,client,_=setup
    data={'geometry':'upload:200x200','pixel_span':300,'reference_cm':10,'note':'Penyangga tetap'}
    response=client.post('/api/calibrations',json=data)
    assert response.status_code==422
    assert client.get('/api/status').json()['calibration'] is None


@pytest.mark.parametrize('change', ['replace','delete'])
def test_calibration_change_invalidates_unsaved_diameter_but_allows_retry(setup, change):
    app,client,_=setup
    data={'geometry':'upload:200x200','pixel_span':100,'reference_cm':5,'note':'Penyangga tetap'}
    original=client.post('/api/calibrations',json=data)
    assert original.status_code==200
    result=stable(client)
    assert result['ready_to_commit'] and result['diameter_cm'] is not None
    assert result['calibration_id']==original.json()['id']
    payload={'analysis_id':result['analysis_id'],'event_id':str(uuid.uuid4())}
    if change=='replace':
        assert client.post('/api/calibrations',json=data|{'pixel_span':110}).status_code==200
    else:
        assert client.delete('/api/calibrations/current').status_code==200
    conflict=client.post('/api/events',json=payload)
    assert conflict.status_code==409 and 'Kalibrasi telah berubah' in conflict.json()['detail']
    assert app.state.store.summary()['total']==0
    latest=stable(client)
    payload={'analysis_id':latest['analysis_id'],'event_id':str(uuid.uuid4())}
    committed=client.post('/api/events',json=payload)
    assert committed.status_code==200
    assert committed.json()['diameter_cm']==latest['diameter_cm']
    assert client.delete('/api/calibrations/current').status_code==200
    assert client.post('/api/events',json=payload).json()==committed.json()
    assert app.state.store.summary()['total']==1


def test_removal_gate_survives_restart_and_needs_consecutive_empty_frames(setup):
    app,client,detector=setup
    result=stable(client)
    client.post('/api/events',json={'analysis_id':result['analysis_id'],'event_id':str(uuid.uuid4())})
    restarted=create_app(app.state.settings,detector)
    assert json.loads(restarted.state.store.setting('gate'))['state']=='WAIT_REMOVAL'
    detector.detections=[];analyze(client);analyze(client)
    detector.detections=[{'class_id':0,'confidence':.9,'bbox':[50,50,150,150]}]
    assert analyze(client)['status']=='wait_removal'
    detector.detections=[]
    for _ in range(3):analyze(client)
    assert json.loads(app.state.store.setting('gate'))['state']=='WAITING'
    assert app.state.store.summary()['total']==1


def test_multiobject_blocks_commit(setup):
    _,client,detector=setup
    detector.detections*=2
    result=analyze(client)
    assert result['status']=='multiple_objects' and not result['ready_to_commit']


def test_low_confidence_is_a_rejection_not_a_fourth_class(setup):
    app,client,detector=setup
    detector.detections[0]['confidence']=.3
    result=stable(client)
    assert result['status']=='rejected' and result['class_id'] is None
    response=client.post('/api/events',json={'analysis_id':result['analysis_id'],'event_id':str(uuid.uuid4())})
    assert response.status_code==200
    assert response.json()['virtual_bin']=='tolak' and response.json()['simulated_servo_angle_deg'] is None
    assert app.state.store.summary()['counts']['tolak']==1
    assert app.state.store.summary()['counts']['mentah']==0


def test_camera_yellow_retains_raw_yolo_and_waits_for_stability(setup):
    app, client, detector = setup
    detector.detections[0]['class_id'] = 2
    files = {'file': ('fruit.jpg', image_bytes((200, 157, 55)), 'image/jpeg')}
    first = client.post('/api/analyze', files=files, data={'camera_key':'camera:test'}).json()
    assert first['class_name'] == 'setengah_matang'
    assert first['raw_class_name'] == 'matang' and first['confidence'] == .9
    assert not first['ready_to_commit'] and 'analysis_id' not in first
    stable_result = client.post('/api/analyze', files=files, data={'camera_key':'camera:test'}).json()
    assert stable_result['ready_to_commit']
    event = client.post('/api/events', json={
        'event_id':str(uuid.uuid4()), 'analysis_id':stable_result['analysis_id']
    }).raise_for_status().json()
    assert event['simulated_servo_angle_deg'] == 90
    assert event['raw_class_name'] == 'matang' and event['diameter_cm'] is None
    assert app.state.store.summary()['counts']['setengah_matang'] == 1


@pytest.mark.parametrize('retry_class,retry_box,expected_status', [
    (0, [51, 51, 149, 149], 'detected'),
    (1, [51, 51, 149, 149], 'rejected'),
    (0, [90, 90, 190, 190], 'rejected'),
])
def test_camera_exposure_retry_requires_matching_candidate(setup, monkeypatch, retry_class, retry_box, expected_status):
    _, client, detector = setup
    responses = iter([
        [{'class_id': 0, 'confidence': .35, 'bbox': [50, 50, 150, 150]}],
        [{'class_id': retry_class, 'confidence': .70, 'bbox': retry_box}],
    ])
    monkeypatch.setattr(detector, 'predict', lambda image: next(responses))
    result = analyze(client, camera_key='camera:test')
    assert result['status'] == expected_status and not result['ready_to_commit']


def test_ownership_and_ttl(setup):
    app,client,_=setup
    result=stable(client);payload={'analysis_id':result['analysis_id'],'event_id':str(uuid.uuid4())}
    with TestClient(app) as other:
        other.post('/api/pair',json={'code':app.state.pair_code})
        assert other.post('/api/events',json=payload).status_code==409
    with app.state.store.connect() as db:db.execute('UPDATE analyses SET created=0')
    assert client.post('/api/events',json=payload).status_code==409


def test_measurement_null_without_valid_calibration_and_excludes_background():
    image=decode_image(image_bytes(),16_000_000)
    invalid=measure(image,[50,50,150,150],None,'camera:200x200')
    assert invalid['diameter_cm'] is None and invalid['rgb_mean'][1]>invalid['rgb_mean'][0]*2
    calibration={'geometry':'camera:200x200','pixels_per_cm':20,'id':'test','small_cm':6,'large_cm':8}
    valid=measure(image,[50,50,150,150],calibration,'camera:200x200')
    assert valid['diameter_cm'] is not None
    changed=measure(image,[50,50,150,150],calibration,'other:200x200')
    assert changed['diameter_cm'] is None
    implausible=measure(image,[50,50,150,150],calibration|{'pixels_per_cm':.01},'camera:200x200')
    assert implausible['diameter_cm'] is None


@pytest.mark.parametrize(('scene', 'estimated', 'reason'), [
    ('tight_box', 7.0, None),
    ('oval', 7.0, None),
    ('brown_background', None, 'latar'),
    ('green_rectangle', None, 'latar'),
    ('clipped_fruit', None, 'terpotong'),
    ('attached_leaf', None, 'daun'),
])
def test_diameter_uses_whole_fruit_and_rejects_ambiguous_outlines(scene, estimated, reason):
    geometry = 'test-camera:480x480'
    calibration = {'id': 'test', 'geometry': geometry, 'pixels_per_cm': 40,
                   'small_cm': 6, 'large_cm': 8}
    background = '#c19158' if scene == 'brown_background' else 'white'
    picture = Image.new('RGB', (480, 480), background)
    draw = ImageDraw.Draw(picture)
    bbox = (86, 86, 394, 394)
    fruit = (100, 100, 380, 380)
    if scene == 'tight_box':
        bbox = (111, 111, 369, 369)
    elif scene == 'oval':
        fruit = (100, 132, 380, 348)
    elif scene == 'clipped_fruit':
        fruit = (-24, 100, 256, 380)
        bbox = (0, 86, 270, 394)
    elif scene == 'green_rectangle':
        draw.rectangle((95, 95, 385, 385), fill='#497a24')
    elif scene == 'attached_leaf':
        draw.ellipse((350, 225, 446, 251), fill='#37802e')
        bbox = (86, 86, 447, 394)
    draw.ellipse(fruit, fill='#ee8c00')
    output = BytesIO()
    picture.save(output, format='JPEG', quality=90)
    result = measure(decode_image(output.getvalue(), 16_000_000), bbox, calibration, geometry)
    if estimated is not None:
        assert result['diameter_cm'] == pytest.approx(estimated, abs=.10)
        assert result['diameter_mask_status'] == 'valid'
    else:
        assert result['diameter_mask_status'] == 'invalid'
        assert result['diameter_cm'] is result['size_class'] is result['diameter_px'] is None
        assert reason in result['measurement_reason']


def test_invalid_files_and_missing_values(setup):
    _,client,_=setup
    assert client.post('/api/analyze',files={'file':('fake.jpg',b'not an image','image/jpeg')}).status_code==422
    assert client.post('/api/calibrations',json={'geometry':'x','pixel_span':100,'reference_cm':5,'note':'position'}).status_code==422
    assert client.get('/api/events?limit=999').status_code==422


def test_capture_is_not_sorting_and_csv_is_real_ledger(setup):
    app,client,_=setup
    capture=client.post('/api/captures',files={'file':('fruit.jpg',image_bytes(),'image/jpeg')},
                        data={'class_id':'0','fruit_id':'test-fruit-1'})
    assert capture.status_code==200 and capture.json()['annotation_status']=='needs_bounding_box_review'
    assert app.state.store.summary()['total']==0
    result=stable(client)
    client.post('/api/events',json={'analysis_id':result['analysis_id'],'event_id':str(uuid.uuid4())})
    csv=client.get('/api/events.csv')
    assert csv.status_code==200 and 'TEST-STUB-ONLY' in csv.text
    assert 'BLYNK_AUTH_TOKEN' not in csv.text
    assert app.state.store.summary()['counts']['mentah']==1


def test_no_pairing_code_to_remote_client(tmp_path):
    app=create_app(Settings(data_dir=tmp_path,model_path=tmp_path/'none'))
    with TestClient(app,client=('192.168.1.45',5000)) as remote:
        assert remote.get('/api/local-pairing').status_code==403

