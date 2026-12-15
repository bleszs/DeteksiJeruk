"""Held-out source-image evaluation. This is NOT the required physical-fruit test."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import time

import numpy as np
import yaml

NAMES=['mentah','setengah_matang','matang']


def iou(a,b):
    x=max(0,min(a[2],b[2])-max(a[0],b[0]));y=max(0,min(a[3],b[3])-max(a[1],b[1]))
    intersection=x*y;union=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-intersection
    return intersection/union if union>0 else 0


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--model',type=Path,default=Path('models/best.pt'))
    parser.add_argument('--data',type=Path,required=True)
    parser.add_argument('--device',default='cpu')
    parser.add_argument('--output',type=Path,default=Path('data/evaluation/source-baseline'))
    args=parser.parse_args()
    if args.output.exists():raise SystemExit('Output sudah ada; gunakan folder evaluasi baru.')
    from ultralytics import YOLO
    metadata=json.loads(args.model.with_suffix('.json').read_text())
    if hashlib.sha256(args.model.read_bytes()).hexdigest()!=metadata['sha256']:raise SystemExit('Checksum model tidak cocok.')
    model=YOLO(str(args.model))
    size=metadata['input_size']
    metrics=model.val(data=str(args.data.resolve()),split='test',imgsz=size,device=args.device,batch=4,workers=0,half=False,
                      plots=True,project=str(args.output.parent.resolve()),name=args.output.name,exist_ok=False)
    config=yaml.safe_load(args.data.read_text())
    root=Path(config['path']);test_images=root/config['test']
    matrix=[[0]*4 for _ in range(3)];rows=[];timings=[]
    predictions=model.predict(source=str(test_images),stream=True,conf=.5,imgsz=size,device=args.device,half=False,verbose=False)
    for result in predictions:
        filename=Path(result.path).name
        labels=(root/'labels/test'/(Path(filename).stem+'.txt')).read_text().splitlines()
        if len(labels)!=1:raise SystemExit('Evaluator baseline memerlukan satu label per gambar.')
        ci,x,y,w,h=map(float,labels[0].split());ci=int(ci)
        ih,iw=result.orig_shape;truth=[(x-w/2)*iw,(y-h/2)*ih,(x+w/2)*iw,(y+h/2)*ih]
        boxes=result.boxes
        predicted='tolak';score=None;match_iou=None;reason='no_detection' if len(boxes)==0 else 'multiple_objects'
        if len(boxes)==1:
            box=boxes[0];coordinates=box.xyxy[0].tolist();score=float(box.conf.item());match_iou=iou(coordinates,truth)
            cx=(coordinates[0]+coordinates[2])/2;cy=(coordinates[1]+coordinates[3])/2
            if not(.1*iw<=cx<=.9*iw and .1*ih<=cy<=.9*ih):reason='outside_roi'
            elif match_iou<.5:reason='localization_miss'
            else:predicted=NAMES[int(box.cls.item())];reason='accepted'
        column=NAMES.index(predicted) if predicted in NAMES else 3
        matrix[ci][column]+=1
        rows.append({'image_id':filename,'ground_truth':NAMES[ci],'prediction':predicted,'confidence':score,'iou':match_iou,'reason':reason})
        timings.append(float(result.speed.get('inference',0)))
    total=len(rows);correct=sum(matrix[i][i] for i in range(3))
    report={'task':'exploratory held-out source-image evaluation; not physical Android/30-fruit validation',
            'total_images':total,'correct_decisions':correct,'decision_accuracy_percent':100*correct/total,
            'class_order':NAMES,'confusion_matrix_3x3':[r[:3] for r in matrix],
            'confusion_matrix_3x4':matrix,'fourth_column':'reject/missing/multiple/outside ROI/localization miss',
            'metrics':{key:float(value) for key,value in metrics.results_dict.items()},
            'inference_ms_median':float(np.median(timings)),'inference_ms_p95':float(np.percentile(timings,95)),
            'device':args.device,'input_size':size,'runtime_confidence':.5,'correct_localization_iou':.5,
            'model_sha256':metadata['sha256'],'manifest_sha256':hashlib.sha256((root/'manifest.json').read_bytes()).hexdigest(),
            'physical_fruit_identity_known':False,'assignment_30_physical_fruits_completed':False,
            'limitations':['Perceptual groups approximate image similarity, not verified distinct fruits.',
                           'Dataset curated to clear color anchors; orchard-dominant domain.',
                           'Use new physical fruit and actual Android camera for final accuracy.']}
    (args.output/'metrics.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    with (args.output/'image-predictions.csv').open('w',newline='',encoding='utf-8') as target:
        writer=csv.DictWriter(target,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(json.dumps(report,indent=2))
