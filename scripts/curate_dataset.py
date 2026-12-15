"""Conservative color-domain filtering and similarity-group splits, never relabeling.

These color rules curate clear training examples; runtime class predictions still
come from the trained YOLO model. Output requires a separate visual review.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import shutil

import cv2
import numpy as np
from PIL import Image, ImageOps, ImageDraw
import yaml

NAMES=['mentah','setengah_matang','matang']


def fractions(image,row):
    _,x,y,w,h=map(float,row)
    ih,iw=image.shape[:2]
    crop=image[max(0,int((y-h/2)*ih)):min(ih,int((y+h/2)*ih)),max(0,int((x-w/2)*iw)):min(iw,int((x+w/2)*iw))]
    if crop.size==0:return 0.,0.,0.
    hsv=cv2.cvtColor(crop,cv2.COLOR_BGR2HSV);hue=hsv[:,:,0]
    skin=(hsv[:,:,1]>=55)&(hsv[:,:,2]>=40)&(hue<=95)
    n=max(1,int(skin.sum()))
    return (float(((hue<=23)&skin).sum())/n,float(((hue>23)&(hue<38)&skin).sum())/n,float(((hue>=38)&skin).sum())/n)


def dhashes(image):
    tiny=np.asarray(image.convert('L').resize((9,8)))
    def value(a):return int(''.join('1' if v else '0' for v in (a[:,1:]>a[:,:-1]).flatten()),2)
    return value(tiny),value(np.fliplr(tiny))


def curate(source,output):
    if output.exists():raise ValueError('Output sudah ada; gunakan folder baru agar sumber tetap utuh.')
    output.mkdir(parents=True)
    items=[];excluded=[]
    for oldsplit in ['train','val','test']:
        for image in sorted((source/'images'/oldsplit).glob('*')):
            label=source/'labels'/oldsplit/(image.stem+'.txt')
            rows=[r.split() for r in label.read_text().splitlines() if r.strip()]
            if len(rows)!=1:
                excluded.append({'image':f'{oldsplit}/{image.name}','reason':'baseline requires exactly one annotated fruit'});continue
            ci=int(rows[0][0]);im=cv2.imread(str(image));o,y,g=fractions(im,rows[0])
            keep=g>=.65 if ci==0 else (y>=.15 and g>=.05 and o<=.35) if ci==1 else o>=.55
            if not keep:
                excluded.append({'image':f'{oldsplit}/{image.name}','reason':'ambiguous for project color definition',
                                 'source_class':NAMES[ci],'orange_yellow_green_fractions':[o,y,g]});continue
            with Image.open(image) as loaded:normal,mirror=dhashes(loaded)
            stem=re.split(r'\.rf\.',image.stem)[0]
            items.append({'image':image,'label':label,'class_id':ci,'old_split':oldsplit,'stem':stem,
                          'dhash':normal,'mirror_dhash':mirror,'color_fractions':[o,y,g]})
    parent=list(range(len(items)))
    def find(a):
        while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
        return a
    for i,a in enumerate(items):
        for j in range(i):
            b=items[j]
            if a['class_id']==b['class_id'] and (a['stem']==b['stem'] or min((a['dhash']^b['dhash']).bit_count(),(a['dhash']^b['mirror_dhash']).bit_count(),(a['mirror_dhash']^b['dhash']).bit_count())<=6):
                ra,rb=find(i),find(j)
                if ra!=rb:parent[ra]=rb
    grouped=defaultdict(list)
    for i,item in enumerate(items):grouped[(item['class_id'],find(i))].append(item)
    split_items=defaultdict(list);group_counts={};group_assignments={}
    for ci in range(3):
        groups=[(key,members) for key,members in grouped.items() if key[0]==ci]
        if len(groups)<10:raise ValueError(f'Kelas {NAMES[ci]} hanya {len(groups)} kelompok; data perlu ditambah.')
        groups.sort(key=lambda pair:(-len(pair[1]),pair[0]))
        total=sum(len(g) for _,g in groups);targets={k:max(1,total*ratio) for k,ratio in [('train',.7),('val',.2),('test',.1)]}
        counts={k:0 for k in targets};group_counts[NAMES[ci]]=len(groups)
        for key,members in groups:
            split=min(targets,key=lambda k:(counts[k]+len(members))/targets[k])
            counts[split]+=len(members)
            group_id=f'{ci}-{key[1]}'
            group_assignments[group_id]={'split':split,'images':len(members),'class_name':NAMES[ci]}
            for item in members:split_items[split].append(item|{'group_id':group_id})
    manifest=[];stats={}
    for split in ['train','val','test']:
        images=output/'images'/split;labels=output/'labels'/split;images.mkdir(parents=True);labels.mkdir(parents=True)
        for item in split_items[split]:
            name=item['old_split']+'_'+item['image'].name
            shutil.copy2(item['image'],images/name)
            shutil.copy2(item['label'],labels/(Path(name).stem+'.txt'))
            manifest.append({'image':f'{split}/{name}','class_id':item['class_id'],'group_id':item['group_id'],
                             'source':f"{item['old_split']}/{item['image'].name}",
                             'sha256':hashlib.sha256(item['image'].read_bytes()).hexdigest(),
                             'color_fractions':item['color_fractions']})
        stats[split]={'images':len(split_items[split]),'objects_per_class':dict(Counter(NAMES[i['class_id']] for i in split_items[split]))}
    conf={'path':str(output.resolve()),'train':'images/train','val':'images/val','test':'images/test','names':dict(enumerate(NAMES))}
    (output/'data.yaml').write_text(yaml.safe_dump(conf,sort_keys=False),encoding='utf-8')
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    (output/'excluded.json').write_text(json.dumps(excluded,indent=2),encoding='utf-8')
    (output/'groups.json').write_text(json.dumps(group_assignments,indent=2),encoding='utf-8')
    report={'source':str(source),'counts':stats,'groups_per_class':group_counts,'excluded_count':len(excluded),
            'errors':[],'exact_duplicates_cross_split':[],'visual_review':'pending','training_allowed':False,
            'curation':'retain original labels only; conservative color filtering; no pseudo labels or hue edits',
            'color_rule_hsv':'OpenCV H 0-179; S>=55 V>=40 H<=95; orange H<=23 yellow 23<H<38 green H>=38',
            'selection_rules':{'mentah':'green>=0.65','setengah_matang':'yellow>=0.15 green>=0.05 orange<=0.35','matang':'orange>=0.55'},
            'grouping':'same source stem or flip-aware full-image dHash distance <=6; transitive components within class',
            'fruit_identity_known':False,'limitations':['Physical fruit identity unknown; similar scenes may remain across splits.',
              'Selected for clear color anchors; real Android domain and ambiguous fruit require separate evaluation.',
              'Only original source annotations retained; labels not expert-verified.']}
    # Check rather than merely assume that the derived split has no exact duplicate.
    seen={}
    for item in manifest:
        split=item['image'].split('/')[0]
        if item['sha256'] in seen and seen[item['sha256']]!=split:report['exact_duplicates_cross_split'].append(item['image'])
        seen[item['sha256']]=split
    (output/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    review=output/'review';review.mkdir()
    for ci,name in enumerate(NAMES):
        choices=[i for i in manifest if i['class_id']==ci]
        # Evenly sample across the deterministic new split order.
        indices=np.linspace(0,len(choices)-1,min(24,len(choices))).astype(int)
        sheet=Image.new('RGB',(960,4*190),'#f4f4f0');draw=ImageDraw.Draw(sheet)
        for j,index in enumerate(indices):
            row=choices[index];split,filename=row['image'].split('/',1)
            with Image.open(output/'images'/split/filename) as im:thumb=ImageOps.contain(im.convert('RGB'),(152,150))
            x=(j%6)*160;y=(j//6)*190;sheet.paste(thumb,(x+(160-thumb.width)//2,y+20))
            draw.text((x+4,y+3),f'{name}/{split}',fill='black');draw.text((x+4,y+173),row['group_id'],fill='black')
        sheet.save(review/f'{name}.jpg')
    print(json.dumps({'counts':stats,'groups':group_counts,'excluded':len(excluded),'output':str(output)},indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    try:curate(args.source,args.output)
    except ValueError as exc:raise SystemExit(str(exc)) from None
