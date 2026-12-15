"""Validate a real Colab output archive; stage by default, preserve previous deployment on apply."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))
from scripts.import_dataset import safe_extract
from app.config import Settings
from app.vision import Detector


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--zip',type=Path,required=True)
    parser.add_argument('--recheck-parity',action='store_true',help='Ulangi parity 94 gambar dengan pemeriksa lokal sebelum import.')
    parser.add_argument('--apply',action='store_true')
    args=parser.parse_args()
    archive_hash=hashlib.sha256(args.zip.read_bytes()).hexdigest()
    stage=ROOT/'data/colab-results'/archive_hash[:12]
    if not stage.exists():
        stage.mkdir(parents=True)
        safe_extract(args.zip,stage)
    pytorch=stage/'models/colab.pt';onnx=stage/'models/jeruk11n.onnx'
    training=json.loads(pytorch.with_suffix('.json').read_text())
    metadata=json.loads(onnx.with_suffix('.json').read_text())
    metrics=json.loads((stage/'evaluation/source-test/metrics.json').read_text())
    original_parity=json.loads((stage/'evaluation/onnx-parity.json').read_text())
    parity_report=ROOT/'data/verification'/f'colab-parity-{archive_hash[:12]}.json'
    if args.recheck_parity:
        subprocess.run([sys.executable,str(ROOT/'scripts/check_onnx.py'),'--pytorch',str(pytorch),
                        '--onnx',str(onnx),'--data',str(ROOT/'data/datasets/jeruk-reviewed-v1'),
                        '--output',str(parity_report)],check=True,capture_output=True,text=True)
    parity=json.loads(parity_report.read_text()) if args.recheck_parity else original_parity
    expected=['mentah','setengah_matang','matang']
    assert training.get('training_origin')=='google_colab','Output tidak mencatat run Google Colab.'
    assert training.get('classes')==expected and metadata.get('classes')==expected
    pytorch_hash=hashlib.sha256(pytorch.read_bytes()).hexdigest()
    onnx_hash=hashlib.sha256(onnx.read_bytes()).hexdigest()
    assert training['sha256']==pytorch_hash==metadata['source_pytorch_sha256']==metrics['model_sha256']
    assert metadata['sha256']==onnx_hash==parity['onnx_sha256']
    assert parity['images']==94 and not parity['parity_disagreements']
    assert parity['onnx_ready'] and parity['same_preprocessing']=='static square letterbox 416; PyTorch rect=False'
    assert parity['parity_tolerance']=='same class/count, confidence delta <0.001, box IoU >0.99'
    assert metrics['total_images']==94 and metrics['manifest_sha256']==training['manifest_sha256']
    original=json.loads((ROOT/'data/colab/manifest.json').read_text())
    assert training['dataset_zip_sha256']==original['zip_sha256'],'Arsip input berbeda dari paket kurasi yang diberikan.'
    # Early notebook bundles used a generic export note; the actual training metadata
    # and source checkpoint hash above establish the origin without relabelling a laptop run.
    metadata['training_origin']=training['training_origin']
    metadata['colab_archive_sha256']=archive_hash
    onnx.with_suffix('.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    detector=Detector(Settings(model_path=onnx))
    assert detector.health()['ready'],detector.health()
    report={'artifact_verified':True,'origin':'google_colab','archive_sha256':archive_hash,
            'source_test_accuracy_percent':metrics['decision_accuracy_percent'],'onnx_source_accuracy_percent':parity['decision_accuracy_percent'],
            'physical_fruit_accuracy':'not measured by this notebook','apply':args.apply,'stage':str(stage)}
    if args.recheck_parity:
        report['original_colab_parity_disagreements']=len(original_parity['parity_disagreements'])
        report['local_parity_report_sha256']=hashlib.sha256(parity_report.read_bytes()).hexdigest()
        report['parity_verified_locally_after_nms_correction']=True
    if args.apply:
        destination=ROOT/'models/jeruk11n.onnx'
        if destination.exists():
            previous=hashlib.sha256(destination.read_bytes()).hexdigest()[:12]
            backup=ROOT/'models/archive'/previous;backup.mkdir(parents=True,exist_ok=True)
            shutil.copy2(destination,backup/destination.name)
            shutil.copy2(destination.with_suffix('.json'),backup/destination.with_suffix('.json').name)
        shutil.copy2(onnx,destination);shutil.copy2(onnx.with_suffix('.json'),destination.with_suffix('.json'))
        report['deployment_files_updated']=True
        report['hosting_redeploy_required']=True
    (ROOT/'data/verification/colab-import.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
