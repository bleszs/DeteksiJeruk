"""Wait for an audited training checkpoint, then evaluate it once locally."""
import hashlib
import json
from pathlib import Path
import subprocess
import time

ROOT=Path(__file__).resolve().parent.parent


if __name__=='__main__':
    checkpoint=ROOT/'models/best.pt';metadata=checkpoint.with_suffix('.json')
    deadline=time.monotonic()+7200
    print('Waiting for completed training checkpoint and metadata.',flush=True)
    while time.monotonic()<deadline:
        if checkpoint.exists() and metadata.exists():
            try:
                info=json.loads(metadata.read_text())
                if hashlib.sha256(checkpoint.read_bytes()).hexdigest()==info['sha256']:break
            except (ValueError,KeyError,OSError):pass
        time.sleep(5)
    else:raise SystemExit('Training checkpoint not ready within wait window; evaluation not run.')
    print('Checkpoint verified. Starting held-out source-image evaluation.',flush=True)
    log=ROOT/'data/verification/model-evaluation.log'
    with log.open('w',encoding='utf-8') as target:
        result=subprocess.run([str(ROOT/'.venv-training/Scripts/python.exe'),str(ROOT/'scripts/evaluate_model.py'),
                               '--data',str(ROOT/'data/datasets/jeruk-reviewed-v1/data.yaml'),'--device','0'],
                              cwd=ROOT,stdout=target,stderr=subprocess.STDOUT)
    if result.returncode:raise SystemExit(f'Evaluation failed; inspect {log}. No success metrics claimed.')
    info['evaluation_status']='source held-out images evaluated; physical Android/fruit validation pending'
    info['evaluation_report']='data/evaluation/source-baseline/metrics.json'
    metadata.write_text(json.dumps(info,indent=2),encoding='utf-8')
    print('Held-out evaluation completed. Report: data/evaluation/source-baseline/metrics.json',flush=True)
