"""Provision Vercel project or deploy an allowlisted frontend snapshot; no model/secrets in files."""
import argparse
import base64
import json
from pathlib import Path

from dotenv import dotenv_values
import httpx


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--deploy',action='store_true')
    args=parser.parse_args()
    config=dotenv_values('.env.cloud')
    if not config.get('VERCEL_TOKEN'):raise SystemExit('Isi VERCEL_TOKEN pada .env.cloud; jangan kirim ke chat.')
    private=[value for key,value in config.items() if value and len(value)>10
             and any(term in key for term in ['TOKEN','API_KEY','SECRET','ACCESS_CODE','DATABASE_URL','SERVICE_ROLE_KEY'])]
    def check(response,allowed=(200,201)):
        if response.status_code in allowed:return response.json()
        try:message=json.dumps(response.json())
        except ValueError:message='Non-JSON provider response'
        for value in private:message=message.replace(value,'<private>')
        raise SystemExit(f'Vercel HTTP {response.status_code}: {message[:800]}')
    with httpx.Client(base_url='https://api.vercel.com',headers={'Authorization':'Bearer '+config['VERCEL_TOKEN']},timeout=30,trust_env=False) as client:
        name='deteksijeruk-cloud'
        lookup=client.get('/v9/projects/'+name)
        if lookup.status_code==404:
            project=check(client.post('/v11/projects',json={'name':name,'framework':None,
                'buildCommand':'npm run build','outputDirectory':'web-dist','installCommand':'npm install --ignore-scripts',
                'environmentVariables':[
                    {'key':'JERUK_PROXY_SECRET','value':config['JERUK_PROXY_SECRET'],'type':'encrypted','target':['production','preview']}
                ]}))
        else:
            project=check(lookup)
            if project.get('framework') is not None or project.get('buildCommand')!='npm run build':
                raise SystemExit('Project bernama sama memiliki konfigurasi berbeda; tidak ditimpa.')
        project_id=project['id']
        domains=check(client.get('/v9/projects/'+project_id+'/domains')).get('domains',[])
        report={'project_id':project_id,'project_name':project['name'],
                'domains':[item['name'] for item in domains],'deployment_created':False,'live_verified':False}
        if args.deploy:
            backend=config.get('JERUK_BACKEND_URL','')
            if not backend.startswith('https://'):raise SystemExit('URL backend Render belum tersedia; project Vercel sudah disiapkan, deployment belum dimulai.')
            check(client.post('/v10/projects/'+project_id+'/env',params={'upsert':'true'},json=[
                {'key':'JERUK_BACKEND_URL','value':backend,'type':'encrypted','target':['production','preview']},
                {'key':'JERUK_PROXY_SECRET','value':config['JERUK_PROXY_SECRET'],'type':'encrypted','target':['production','preview']}
            ]))
            paths=[]
            for folder in ['app/static','api','lib']:
                paths.extend(p for p in Path(folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
            paths.extend(Path(name) for name in ['scripts/build-web.mjs','package.json','package-lock.json','vercel.json','.vercelignore'])
            files=[]
            for path in paths:
                data=path.read_bytes()
                assert not path.name.startswith('.env')
                if any(value.encode() in data for value in private):raise SystemExit('Credential terdeteksi pada berkas deployment; nilai tidak ditampilkan.')
                files.append({'file':path.as_posix(),'data':base64.b64encode(data).decode(),'encoding':'base64'})
            deployment=check(client.post('/v13/deployments',json={'name':project['name'],'project':project_id,
                'target':'production','files':files,'projectSettings':{'framework':None,'buildCommand':'npm run build','outputDirectory':'web-dist','installCommand':'npm install --ignore-scripts'}}))
            report.update(deployment_created=True,deployment_id=deployment['id'],deployment_url='https://'+deployment['url'],ready_state=deployment['readyState'])
        Path('data/verification/vercel-deploy.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        print(json.dumps(report))
