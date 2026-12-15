"""Train only after real dataset audit. Outputs deployment metadata alongside best.pt."""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import shutil
import sys

import yaml

ROOT=Path(__file__).resolve().parent.parent


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--data',type=Path,required=True)
    parser.add_argument('--audit',type=Path,required=True)
    parser.add_argument('--epochs',type=int,default=50)
    parser.add_argument('--batch',type=int,default=4)
    parser.add_argument('--device',default='cpu')
    parser.add_argument('--imgsz',type=int,default=640)
    args=parser.parse_args()
    audit=json.loads(args.audit.read_text(encoding='utf-8'))
    if audit.get('errors') or audit.get('exact_duplicates_cross_split') or audit.get('visual_review')!='passed' or not audit.get('training_allowed'):
        raise SystemExit('Dataset belum lulus audit/visual review. Perbaiki data dan catat reviewer serta keputusan di audit.json; jangan menandai lulus tanpa pemeriksaan.')
    config=yaml.safe_load(args.data.read_text(encoding='utf-8'))
    expected=['mentah','setengah_matang','matang']
    if config.get('names') not in [dict(enumerate(expected)),expected]:raise SystemExit('Urutan kelas tidak cocok.')
    if not 1<=args.epochs<=300 or args.batch<1 or args.imgsz<256 or args.imgsz%32:raise SystemExit('Parameter training tidak valid.')
    from ultralytics import YOLO
    model=YOLO('yolo11n.pt')
    model.train(data=str(args.data.resolve()),epochs=args.epochs,batch=args.batch,device=args.device,imgsz=args.imgsz,
                hsv_h=0.0,hsv_s=0.0,hsv_v=0.0,degrees=10,fliplr=.5,seed=42,deterministic=True,
                project=str(ROOT/'runs'),name='jeruk11n',exist_ok=False,workers=0)
    checkpoint=Path(model.trainer.best)
    if not checkpoint.is_file():raise SystemExit('Training tidak menghasilkan best.pt.')
    destination=ROOT/'models';destination.mkdir(exist_ok=True)
    target=destination/'best.pt'
    if target.exists():raise SystemExit(f'Checkpoint sudah ada; arsipkan manual sebelum mengganti. Hasil baru: {checkpoint}')
    shutil.copy2(checkpoint,target)
    metadata={'architecture':'yolo11n','classes':expected,'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
              'version':checkpoint.parent.parent.name,'source_checkpoint':str(checkpoint),
              'input_size':args.imgsz,'epochs_requested':args.epochs,'batch':args.batch,'training_device':args.device,
              'dataset_sha256':hashlib.sha256(args.data.read_bytes()).hexdigest(),
              'audit_sha256':hashlib.sha256(args.audit.read_bytes()).hexdigest(),
              'python':sys.version,'packages':{name:importlib.metadata.version(name) for name in ['ultralytics','torch','torchvision']},
              'evaluation_status':'held-out evaluation not yet run'}
    manifest=args.data.parent/'manifest.json'
    if manifest.exists():metadata['manifest_sha256']=hashlib.sha256(manifest.read_bytes()).hexdigest()
    target.with_suffix('.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    print(f'Model tersimpan di {target}. Restart aplikasi; evaluasi test dan Android tetap diperlukan.')
