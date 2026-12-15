"""Create only the authorized free Render service; never prints env values or upgrades plans."""
import json
from pathlib import Path

from dotenv import dotenv_values
import httpx


if __name__=='__main__':
    config=dotenv_values('.env.cloud')
    if not config.get('RENDER_API_KEY'):raise SystemExit('Isi RENDER_API_KEY pada .env.cloud; jangan kirim ke chat.')
    secrets=[value for value in config.values() if value and len(value)>10]
    def safe_error(response):
        try:message=json.dumps(response.json())
        except ValueError:message='Non-JSON provider response'
        for secret in secrets:message=message.replace(secret,'<private>')
        return f'Render HTTP {response.status_code}: {message[:800]}'
    with httpx.Client(base_url='https://api.render.com/v1',headers={'Authorization':'Bearer '+config['RENDER_API_KEY'],'Accept':'application/json'},timeout=30,trust_env=False) as client:
        owners=client.get('/owners')
        if owners.status_code!=200:raise SystemExit(safe_error(owners))
        entries=owners.json()
        if len(entries)!=1:raise SystemExit('Ada beberapa workspace Render; pilih workspace proyek melalui konfigurasi sebelum membuat service.')
        owner=entries[0]['owner']['id']
        services=client.get('/services',params={'ownerId':owner,'limit':100})
        if services.status_code!=200:raise SystemExit(safe_error(services))
        existing=next((row['service'] for row in services.json() if row['service']['name']=='deteksijeruk-api'),None)
        if existing:
            print(json.dumps({'existing_service':True,'service_id':existing['id'],'url':existing.get('serviceDetails',{}).get('url')}))
            raise SystemExit(0)
        keys=['DATABASE_URL','JERUK_ACCESS_CODE','JERUK_PROXY_SECRET','JERUK_PUBLIC_ORIGINS','BLYNK_SERVER','BLYNK_AUTH_TOKEN','SUPABASE_URL','SUPABASE_SERVICE_ROLE_KEY','SUPABASE_STORAGE_BUCKET']
        environment={key:config.get(key,'') for key in keys}
        environment.update(PYTHON_VERSION='3.12.6',JERUK_MODE='cloud',JERUK_MODEL_PATH='models/jeruk11n.onnx',JERUK_DATA_DIR='/tmp/jeruk-runtime')
        payload={'type':'web_service','name':'deteksijeruk-api','ownerId':owner,
                 'repo':'https://github.com/bleszs/DeteksiJeruk','branch':'main','autoDeployTrigger':'off',
                 'envVars':[{'key':key,'value':value} for key,value in environment.items()],
                 'serviceDetails':{'runtime':'python','plan':'free','region':'singapore','numInstances':1,
                                   'healthCheckPath':'/api/health','envSpecificDetails':{
                                       'buildCommand':'pip install -r requirements.cloud.lock.txt',
                                       'startCommand':'python -m uvicorn app.asgi:app --host 0.0.0.0 --port $PORT --workers 1 --no-access-log --no-proxy-headers'}}}
        assert payload['serviceDetails']['plan']=='free'
        result=client.post('/services',json=payload)
        if result.status_code!=201:raise SystemExit(safe_error(result))
        data=result.json();service=data.get('service',data)
        report={'render_service_id':service['id'],'render_name':service['name'],'render_url':service.get('serviceDetails',{}).get('url'),
                'render_plan':'free','render_region':'singapore','deploy_id':data.get('deployId'),'live_verified':False}
        Path('data/verification/render-deploy.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        if report['render_url']:
            path=Path('.env.cloud');text=path.read_text(encoding='utf-8')
            lines=text.splitlines();lines=[line for line in lines if not line.startswith('JERUK_BACKEND_URL=')]
            path.write_text('\n'.join(lines)+'\nJERUK_BACKEND_URL='+report['render_url']+'\n',encoding='utf-8')
        print(json.dumps(report))
