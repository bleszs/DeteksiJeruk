"""Apply explicit, documented group exclusions after visual review; preserve source."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil

import yaml


def apply_review(source,output,exclusions,note):
    if output.exists():raise ValueError('Output sudah ada; gunakan folder baru.')
    manifest=json.loads((source/'manifest.json').read_text())
    groups=json.loads((source/'groups.json').read_text())
    if set(exclusions)-set(groups):raise ValueError('ID grup pengecualian tidak ditemukan.')
    selected=[row for row in manifest if row['group_id'] not in exclusions]
    output.mkdir(parents=True)
    counts={}
    for split in ['train','val','test']:
        (output/'images'/split).mkdir(parents=True);(output/'labels'/split).mkdir(parents=True)
        rows=[r for r in selected if r['image'].startswith(split+'/')]
        for row in rows:
            _,filename=row['image'].split('/',1)
            shutil.copy2(source/'images'/split/filename,output/'images'/split/filename)
            shutil.copy2(source/'labels'/split/(Path(filename).stem+'.txt'),output/'labels'/split/(Path(filename).stem+'.txt'))
        counts[split]={'images':len(rows),'objects_per_class':dict(Counter(['mentah','setengah_matang','matang'][r['class_id']] for r in rows))}
        if len(counts[split]['objects_per_class'])!=3:raise ValueError('Split kehilangan salah satu kelas.')
    conf=yaml.safe_load((source/'data.yaml').read_text());conf['path']=str(output.resolve())
    (output/'data.yaml').write_text(yaml.safe_dump(conf,sort_keys=False),encoding='utf-8')
    audit=json.loads((source/'audit.json').read_text())
    audit.update(counts=counts,visual_review='passed',training_allowed=True,
                 review_scope='Codex visual spot review: 24 source samples and 24 curated samples per class; not exhaustive/expert annotation certification',
                 review_note=note,manual_excluded_groups={key:groups[key] for key in exclusions},
                 group_manifest_sha256=hashlib.sha256((source/'groups.json').read_bytes()).hexdigest())
    audit['limitations'].append('Known ambiguous groups excluded after spot review; additional ambiguous annotations may remain.')
    (output/'manifest.json').write_text(json.dumps(selected,indent=2),encoding='utf-8')
    (output/'audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
    (output/'groups.json').write_text(json.dumps({k:v for k,v in groups.items() if k not in exclusions},indent=2),encoding='utf-8')
    print(json.dumps({'counts':counts,'excluded_groups':exclusions,'retained':len(selected)},indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--exclude-group',action='append',default=[]);p.add_argument('--note',required=True)
    args=p.parse_args()
    try:apply_review(args.source,args.output,args.exclude_group,args.note)
    except ValueError as exc:raise SystemExit(str(exc)) from None
