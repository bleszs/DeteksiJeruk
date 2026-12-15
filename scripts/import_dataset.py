"""Safe import/remapping of a licensed YOLO detection ZIP; source files are preserved."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import zipfile

from PIL import Image
import numpy as np
import yaml

NAMES = ['mentah', 'setengah_matang', 'matang']
MAPPING = {'jeruk mentah': 0, 'jeruk setengah matang': 1, 'jeruk matang': 2,
           'mentah': 0, 'setengah_matang': 1, 'matang': 2}


def safe_extract(archive, destination):
    root = destination.resolve()
    with zipfile.ZipFile(archive) as z:
        if sum(i.file_size for i in z.infolist()) > 3_000_000_000 or len(z.infolist()) > 50000:
            raise ValueError('Arsip terlalu besar untuk impor ini.')
        for info in z.infolist():
            name = info.filename
            if '\\' in name or ':' in name or name.startswith('/') or '..' in PurePosixPath(name).parts or (info.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError('Arsip mengandung path atau tautan yang tidak aman.')
            target = (root/name).resolve()
            if not target.is_relative_to(root):
                raise ValueError('Path arsip berada di luar folder tujuan.')
        z.extractall(root)


def import_zip(archive, output):
    if output.exists():
        raise ValueError('Tujuan sudah ada. Gunakan folder baru; sumber tidak ditimpa.')
    source = output/'source'
    source.mkdir(parents=True)
    safe_extract(archive, source)
    configs = list(source.rglob('data.yaml'))
    if len(configs) != 1:
        raise ValueError('Harus ada tepat satu data.yaml pada arsip.')
    config = yaml.safe_load(configs[0].read_text(encoding='utf-8'))
    names = config.get('names')
    source_names = dict(enumerate(names)) if isinstance(names, list) else {int(k): v for k, v in names.items()}
    if set(source_names.values()) - set(MAPPING) or len(source_names) != 3:
        raise ValueError(f'Label sumber belum didukung: {list(source_names.values())}. Audit/remap manual diperlukan.')
    base = configs[0].parent
    dataset = output/'prepared'
    hashes, perceptual, counts, manifest = {}, defaultdict(list), {}, []
    errors, duplicate_cross_split, near_cross_split = [], [], []
    for source_split, split in [('train','train'),('valid','val'),('test','test')]:
        images = base/source_split/'images'
        labels = base/source_split/'labels'
        if source_split == 'valid' and not images.exists():
            images, labels = base/'val/images', base/'val/labels'
        split_counts = Counter()
        target_images, target_labels = dataset/'images'/split, dataset/'labels'/split
        target_images.mkdir(parents=True)
        target_labels.mkdir(parents=True)
        for image in sorted(images.glob('*')):
            if image.suffix.lower() not in {'.jpg','.jpeg','.png','.webp'}:
                continue
            label = labels/f'{image.stem}.txt'
            if not label.exists():
                errors.append(f'{source_split}/{image.name}: label absen'); continue
            try:
                raw_rows = [r.split() for r in label.read_text().splitlines() if r.strip()]
                rows=[]
                for row in raw_rows:
                    if len(row)!=5: raise ValueError('label bukan bounding box detection')
                    source_id=int(row[0]); coords=list(map(float,row[1:]))
                    x,y,w,h=coords
                    if not all(np.isfinite(coords)) or w<=0 or h<=0 or min(x-w/2,y-h/2)<-.001 or max(x+w/2,y+h/2)>1.001:
                        raise ValueError('koordinat box tidak valid')
                    class_id=MAPPING[source_names[source_id]];split_counts[NAMES[class_id]]+=1
                    rows.append(f'{class_id} '+ ' '.join(f'{v:.8f}' for v in coords))
                with Image.open(image) as loaded:
                    loaded.verify()
                with Image.open(image) as loaded:
                    tiny=np.asarray(loaded.convert('L').resize((9,8)))
                    dhash=int(''.join('1' if v else '0' for v in (tiny[:,1:]>tiny[:,:-1]).flatten()),2)
                digest=hashlib.sha256(image.read_bytes()).hexdigest()
                if digest in hashes and hashes[digest][0]!=split:
                    duplicate_cross_split.append([hashes[digest][1],f'{split}/{image.name}'])
                hashes[digest]=(split,f'{split}/{image.name}')
                for old_split, old_name in perceptual[dhash]:
                    if old_split!=split:near_cross_split.append([old_name,f'{split}/{image.name}'])
                perceptual[dhash].append((split,f'{split}/{image.name}'))
                shutil.copy2(image,target_images/image.name)
                (target_labels/f'{image.stem}.txt').write_text('\n'.join(rows)+'\n',encoding='utf-8')
                manifest.append({'image':f'{split}/{image.name}','sha256':digest,'objects':len(rows),'source_split':source_split})
            except (ValueError, KeyError, OSError) as exc:
                errors.append(f'{source_split}/{image.name}: {type(exc).__name__}')
        counts[split]={'images':len(list(target_images.iterdir())),'objects_per_class':dict(split_counts)}
    report={'source_zip_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'source_names':source_names,
            'project_names':NAMES,'counts':counts,'errors':errors,'exact_duplicates_cross_split':duplicate_cross_split,
            'same_dhash_cross_split':near_cross_split,'visual_review':'pending',
            'fruit_identity_known':False,'training_allowed':False}
    (output/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    training_yaml={'path':str(dataset.resolve()),'train':'images/train','val':'images/val','test':'images/test','names':dict(enumerate(NAMES))}
    (dataset/'data.yaml').write_text(yaml.safe_dump(training_yaml,sort_keys=False),encoding='utf-8')
    print(json.dumps(counts,indent=2));print(f'Audit: {output / "audit.json"}. Training tetap terkunci hingga review visual dan split selesai.')
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--zip',type=Path,required=True)
    parser.add_argument('--output',type=Path,default=Path('data/datasets/buah-jeruk-v1'))
    args=parser.parse_args()
    try:import_zip(args.zip,args.output)
    except (ValueError, zipfile.BadZipFile) as exc:raise SystemExit(str(exc)) from None
