"""Verify deployed real-model analysis with source test references; never commits sorting events."""
import json
from pathlib import Path
import time

import httpx

ROOT=Path(__file__).resolve().parent.parent


if __name__=='__main__':
    results=[];base=ROOT/'data/datasets/jeruk-reviewed-v1'
    with httpx.Client(base_url='http://127.0.0.1:8000',timeout=45) as client:
        code=client.get('/api/local-pairing').json()['code']
        pair=client.post('/api/pair',json={'code':code});pair.raise_for_status()
        before=client.get('/api/status').json()['summary']['total']
        health=client.get('/api/health').json()['model']
        assert health['ready'],'Deployment model not ready'
        for ci in range(3):
            label=next(p for p in sorted((base/'labels/test').glob('*.txt')) if p.read_text().split()[0]==str(ci))
            image=base/'images/test'/(label.stem+'.jpg')
            responses=[]
            for i in range(3):
                response=client.post('/api/analyze',files={'file':(image.name,image.read_bytes(),'image/jpeg')},
                                     data={'camera_key':f'verification-source-c{ci}'})
                response.raise_for_status();responses.append(response.json())
                if i<2:time.sleep(.4)
            final=responses[-1]
            assert final['status']=='detected' and final['class_id']==ci,final
            assert final['ready_to_commit'],'Real model result did not pass stability gate'
            assert final['diameter_cm'] is None,'No physical calibration should be invented'
            results.append({'source':'public held-out image; not physical camera','image':image.name,'expected_class':ci,
                            'predicted_class':final['class_id'],'confidence':final['confidence'],'rgb_mean':final['rgb_mean'],
                            'diameter_cm':final['diameter_cm'],'stable':final['ready_to_commit'],'inference_ms':final['inference_ms']})
        after=client.get('/api/status').json()['summary']['total']
        assert before==after,'Verification must not add mock/reference sorting events to project ledger'
    output={'model':health,'results':results,'ledger_count_before':before,'ledger_count_after':after,
            'physical_android_camera':'not tested','blynk_delivery':'not tested'}
    (ROOT/'data/verification/model-api.json').write_text(json.dumps(output,indent=2),encoding='utf-8')
    print(json.dumps(output,indent=2))
