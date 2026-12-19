"""Create an allowlisted cloud deployment package and reject actual configured secrets."""
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

from dotenv import dotenv_values

ROOT=Path(__file__).resolve().parent.parent


if __name__=='__main__':
    files=[]
    root_names=['README.md','AGENTS.md','PRD.md','PRODUCT.md','DESIGN.md','.gitignore','.vercelignore',
                '.env.example','.env.cloud.example','vercel.json','render.yaml','Dockerfile','.dockerignore','package.json','package-lock.json',
                'requirements.cloud.txt','requirements.cloud.lock.txt','requirements.in','requirements.lock.txt',
                'requirements.training.lock.txt','run.py','Mulai.ps1','pytest.ini']
    files += [ROOT/name for name in root_names if (ROOT/name).is_file()]
    for folder in ['app','api','lib','scripts','docs','design-system','supabase','configs','tests','notebooks']:
        files += [p for p in (ROOT/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts
                  and p.suffix.lower() in {'.py','.js','.mjs','.html','.css','.svg','.woff2','.txt','.md','.sql','.json','.yaml','.csv','.ipynb'}]
    files += [ROOT/'app/static/orange-scan.jpg',ROOT/'app/static/fonts/Manrope.ttf',
              ROOT/'app/static/fonts/SpaceGrotesk.ttf']
    files += [ROOT/'models/jeruk11n.onnx',ROOT/'models/jeruk11n.json',ROOT/'models/DATA_SOURCES.md']
    sensitive=[]
    for name in ['.env','.env.cloud']:
        for key,value in dotenv_values(ROOT/name).items():
            if value and len(value)>=12 and any(term in key for term in ['TOKEN','API_KEY','SECRET','ACCESS_CODE','DATABASE_URL','SERVICE_ROLE_KEY']):
                sensitive.append(value.encode())
    unique=sorted(set(files))
    for path in unique:
        content=path.read_bytes()
        if any(secret in content for secret in sensitive):
            raise SystemExit(f'Rilis dihentikan: credential terdeteksi pada {path.relative_to(ROOT)}. Nilai tidak ditampilkan.')
        if path.name.startswith('.env') and path.name not in {'.env.example','.env.cloud.example'}:
            raise SystemExit('Berkas environment privat tidak boleh masuk paket.')
    destination=ROOT/'data/release/jeruk-cloud';destination.mkdir(parents=True,exist_ok=True)
    archive=destination.parent/'jeruk-cloud.zip'
    manifest=[]
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for path in unique:
            relative=path.relative_to(ROOT);target=destination/relative
            target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,target)
            z.write(path,relative.as_posix())
            manifest.append({'file':relative.as_posix(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size})
    report={'files':manifest,'credentials_scan_passed':True,'onnx_training_source':'laptop baseline until a real Colab output replaces it',
            'dataset_included':False,'private_env_included':False,'cloud_deployment_verified':False}
    (destination.parent/'manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({'release_files':len(manifest),'zip_mib':archive.stat().st_size/1024**2,'credentials_scan_passed':True,'path':str(destination)}))
