"""Measure export parity and actual ONNX held-out decisions; never creates sorter events."""
import hashlib
import json
from pathlib import Path
import time
import sys
import argparse

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np

from app.config import Settings
from app.vision import Detector, decode_image


def overlap(a, b):
    intersection = max(0,min(a[2],b[2])-max(a[0],b[0])) * max(0,min(a[3],b[3])-max(a[1],b[1]))
    union = (a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-intersection
    return intersection/union if union>0 else 0


if __name__ == '__main__':
    from ultralytics import YOLO
    root = Path(__file__).resolve().parent.parent
    parser=argparse.ArgumentParser()
    parser.add_argument('--pytorch',type=Path,default=root/'models/best.pt')
    parser.add_argument('--onnx',type=Path,default=root/'models/jeruk11n.onnx')
    parser.add_argument('--data',type=Path,default=root/'data/datasets/jeruk-reviewed-v1')
    parser.add_argument('--output',type=Path,default=root/'data/verification/onnx-report.json')
    args=parser.parse_args()
    model = Detector(Settings(model_path=args.onnx))
    assert model.health()['ready'], model.health()
    reference = YOLO(str(args.pytorch))
    source = args.data
    disagreements = []
    rows = []
    matrix = [[0]*4 for _ in range(3)]
    timings = []
    for label in sorted((source/'labels/test').glob('*.txt')):
        image = decode_image((source/'images/test'/(label.stem+'.jpg')).read_bytes(),16_000_000)
        expected = reference.predict(image, imgsz=model.input_size, rect=False, conf=.2, device='cpu', verbose=False)[0]
        expected = [{'class_id':int(box.cls.item()),'confidence':float(box.conf.item()),'bbox':box.xyxy[0].tolist()} for box in expected.boxes]
        start = time.perf_counter(); actual = model.predict(image); timings.append((time.perf_counter()-start)*1000)
        equal = len(expected)==len(actual)
        if equal:
            for left,right in zip(expected,actual):
                equal &= left['class_id']==right['class_id'] and abs(left['confidence']-right['confidence'])<.001 and overlap(left['bbox'],right['bbox'])>.99
        if not equal: disagreements.append(label.name)
        ci,x,y,w,h = map(float,label.read_text().strip().split());ci=int(ci)
        ih,iw=image.shape[:2];truth=[(x-w/2)*iw,(y-h/2)*ih,(x+w/2)*iw,(y+h/2)*ih]
        confident=[box for box in actual if box['confidence']>=.5]
        decision=3;reason='no_detection' if not confident else 'multiple_objects'
        if len(confident)==1:
            box=confident[0];bx=box['bbox'];cx=(bx[0]+bx[2])/2;cy=(bx[1]+bx[3])/2
            if not (.1*iw<=cx<=.9*iw and .1*ih<=cy<=.9*ih):reason='outside_roi'
            elif overlap(bx,truth)<.5:reason='localization_miss'
            else:decision=box['class_id'];reason='accepted'
        matrix[ci][decision]+=1
        rows.append({'image':label.stem,'expected_class':ci,'onnx_decision':decision,'reason':reason,'export_parity':bool(equal)})
    total=len(rows);correct=sum(matrix[i][i] for i in range(3))
    report={'scope':'public source test images, not Android/physical fruit; no sorter commits',
            'images':total,'onnx_ready':True,'same_preprocessing':f'static square letterbox {model.input_size}; PyTorch rect=False',
            'parity_disagreements':disagreements,'parity_tolerance':'same class/count, confidence delta <0.001, box IoU >0.99',
            'correct_decisions':correct,'decision_accuracy_percent':100*correct/total,'confusion_matrix_3x4':matrix,
            'source_evaluation_confidence':.5,'deployment_detection_floor':.2,
            'median_inference_ms':float(np.median(timings)),'p95_inference_ms':float(np.percentile(timings,95)),
            'onnx_sha256':model.sha256,'physical_30_fruit_test_completed':False,'predictions':rows}
    out=args.output;out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2),encoding='utf-8')
    metadata_path=args.onnx.with_suffix('.json');metadata=json.loads(metadata_path.read_text())
    metadata['onnx_parity_status']=f'passed on {total} source test images' if not disagreements else 'differences detected; see report'
    metadata['onnx_parity_report']=str(out)
    metadata_path.write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='predictions'},indent=2))
    if disagreements:raise SystemExit('ONNX parity differences need review.')
