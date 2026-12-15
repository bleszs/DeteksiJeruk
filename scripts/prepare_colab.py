"""Build a real, unexecuted Colab notebook plus the audited dataset package."""
import hashlib
import json
from pathlib import Path
import textwrap
import zipfile

ROOT = Path(__file__).resolve().parent.parent


def cell(kind, source):
    value = {'cell_type': kind, 'metadata': {}, 'source': textwrap.dedent(source).strip() + '\n'}
    if kind == 'code':
        value.update(execution_count=None, outputs=[])
    return value


if __name__ == '__main__':
    source = ROOT/'data/datasets/jeruk-reviewed-v1'
    audit = json.loads((source/'audit.json').read_text())
    if not audit.get('training_allowed') or audit.get('visual_review') != 'passed':
        raise SystemExit('Dataset belum lulus audit.')
    output = ROOT/'data/colab'; output.mkdir(parents=True, exist_ok=True)
    archive = output/'jeruk-colab-input.zip'
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as target:
        for folder in ['images', 'labels']:
            for path in sorted((source/folder).rglob('*')):
                if path.is_file():target.write(path, 'dataset/'+path.relative_to(source).as_posix())
        for name in ['audit.json', 'manifest.json']:
            target.write(source/name, 'dataset/'+name)
        target.writestr('dataset/data.yaml', 'path: .\ntrain: images/train\nval: images/val\ntest: images/test\nnames:\n  0: mentah\n  1: setengah_matang\n  2: matang\n')
        for name in ['DATA_CARD.md', 'MODEL_REPORT.md']:
            target.write(ROOT/'docs'/name, 'provenance/'+name)
        target.write(ROOT/'models/DATA_SOURCES.md', 'provenance/DATA_SOURCES.md')
        for name in ['evaluate_model.py', 'export_onnx.py', 'check_onnx.py']:
            target.write(ROOT/'scripts'/name, 'scripts/'+name)
        for name in ['__init__.py', 'config.py', 'vision.py', 'onnx_detector.py']:
            path=ROOT/'app'/name
            if path.exists():target.write(path,'app/'+name)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    cells = [cell('markdown', '''
        # JerukDeteksi: training YOLO11n di Google Colab
        Notebook ini belum dijalankan. Semua output sengaja kosong; hasil laptop tidak diberi nama hasil Colab.
        Pilih **Runtime -> Change runtime type -> GPU**. Jalankan sel berurutan.
        Dataset CC BY 4.0: 886 gambar kurasi (614 train, 178 val, 94 test).
        Kelas 0 mentah, 1 setengah_matang, 2 matang. Test sumber bukan uji 30 buah fisik.
        Simpan notebook hasil run dan paket output ke Drive sebelum sesi berakhir.
    '''),cell('code', '''
        import sys, subprocess
        print('Python aktual:',sys.version.split()[0])
        packages=['ultralytics==8.4.238','onnx==1.19.1','onnxruntime==1.32.0','python-dotenv==1.2.4']
        result=subprocess.run([sys.executable,'-m','pip','install','--only-binary=onnx,onnxruntime',*packages],
                              text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        print(result.stdout)
        if result.returncode:
            raise RuntimeError('Instalasi gagal. Salin baris ERROR dari log pip di atas, bukan hanya traceback ini.')
        import torch
        assert torch.cuda.is_available(), 'GPU belum aktif/tersedia. Ubah Runtime ke GPU; jangan membeli paket otomatis.'
        print('GPU aktual:', torch.cuda.get_device_name(0))
        print('PyTorch aktual:', torch.__version__)
    '''),cell('markdown', '''
        ## Unggah paket yang disiapkan
        Pilih `jeruk-colab-input.zip` dari folder `D:\\JerukDeteksi\\data\\colab`.
        Paket berisi dataset terkurasi, audit dan script. Tidak berisi .env atau token.
    '''),cell('code', f'''
        from google.colab import files
        from pathlib import Path, PurePosixPath
        import hashlib, json, zipfile, os, yaml
        uploaded=files.upload()
        assert len(uploaded)==1, 'Pilih tepat satu ZIP input.'
        name,data=next(iter(uploaded.items()))
        assert hashlib.sha256(data).hexdigest()=='{digest}', 'ZIP berbeda dari paket audit yang disiapkan.'
        work=Path('/content/jeruk-colab');work.mkdir(exist_ok=True)
        archive=work/'input.zip';archive.write_bytes(data)
        with zipfile.ZipFile(archive) as z:
            assert sum(i.file_size for i in z.infolist())<3_000_000_000
            for info in z.infolist():
                assert not ('\\\\' in info.filename or ':' in info.filename or info.filename.startswith('/') or '..' in PurePosixPath(info.filename).parts)
                assert (info.external_attr>>16)&0o170000 != 0o120000
            z.extractall(work)
        os.chdir(work);sys.path.insert(0,str(work))
        onnx_runner=work/'app/onnx_detector.py'
        runner_source=onnx_runner.read_text()
        assert 'iou <= .7' in runner_source or 'iou <= .5' in runner_source
        onnx_runner.write_text(runner_source.replace('iou <= .7','iou <= .5'))
        dataset=work/'dataset'
        audit=json.loads((dataset/'audit.json').read_text())
        assert audit['training_allowed'] and audit['visual_review']=='passed'
        manifest=json.loads((dataset/'manifest.json').read_text())
        for entry in manifest:
            image=dataset/'images'/entry['image']
            assert hashlib.sha256(image.read_bytes()).hexdigest()==entry['sha256']
            assert (dataset/'labels'/Path(entry['image']).with_suffix('.txt')).is_file()
        config=yaml.safe_load((dataset/'data.yaml').read_text());config['path']=str(dataset)
        (dataset/'data.yaml').write_text(yaml.safe_dump(config,sort_keys=False))
        print('Gambar terverifikasi:',len(manifest),audit['counts'])
    '''),cell('code', '''
        from ultralytics import YOLO
        import shutil, importlib.metadata
        from datetime import datetime, timezone
        # Latih run baru. Tidak memakai test untuk memilih epoch/parameter tambahan.
        model=YOLO('yolo11n.pt')
        model.train(data=str(dataset/'data.yaml'),epochs=30,imgsz=416,batch=4,device=0,
                    seed=42,deterministic=True,workers=0,hsv_h=0.0,hsv_s=0.0,hsv_v=0.0,
                    degrees=10,fliplr=.5,project=str(work/'runs'),name='jeruk-colab',exist_ok=False)
        artifacts=work/'models';artifacts.mkdir(exist_ok=True)
        checkpoint=artifacts/'colab.pt';shutil.copy2(model.trainer.best,checkpoint)
        metadata={'architecture':'yolo11n','classes':['mentah','setengah_matang','matang'],
                  'sha256':hashlib.sha256(checkpoint.read_bytes()).hexdigest(),'version':Path(model.trainer.save_dir).name,
                  'input_size':416,'epochs_requested':30,'batch':4,'training_device':torch.cuda.get_device_name(0),
                  'training_origin':'google_colab','trained_at':datetime.now(timezone.utc).isoformat(),
                  'python':sys.version,'packages':{p:importlib.metadata.version(p) for p in ['ultralytics','torch','torchvision']},
                  'manifest_sha256':hashlib.sha256((dataset/'manifest.json').read_bytes()).hexdigest(),
                  'audit_sha256':hashlib.sha256((dataset/'audit.json').read_bytes()).hexdigest(),
                  'dataset_zip_sha256':hashlib.sha256(data).hexdigest(),'evaluation_status':'not yet evaluated'}
        checkpoint.with_suffix('.json').write_text(json.dumps(metadata,indent=2))
        (work/'colab-packages.txt').write_text(subprocess.check_output([sys.executable,'-m','pip','freeze'],text=True))
        print('Training selesai. Lanjutkan evaluasi; jangan menyalin metrik run laptop.')
    '''),cell('code', '''
        evaluation=work/'evaluation/source-test'
        subprocess.check_call([sys.executable,'scripts/evaluate_model.py','--model',str(checkpoint),
                               '--data',str(dataset/'data.yaml'),'--device','0','--output',str(evaluation)])
        report=json.loads((evaluation/'metrics.json').read_text())
        metadata['evaluation_status']='source images evaluated; physical Android/fruit test pending'
        metadata['evaluation_report']='evaluation/source-test/metrics.json'
        checkpoint.with_suffix('.json').write_text(json.dumps(metadata,indent=2))
        print({k:v for k,v in report.items() if k!='metrics'})
    '''),cell('code', '''
        onnx=artifacts/'jeruk11n.onnx'
        if not onnx.exists():
            subprocess.check_call([sys.executable,'scripts/export_onnx.py','--model',str(checkpoint),'--output',str(onnx)])
        parity=work/'evaluation/onnx-parity.json'
        result=subprocess.run([sys.executable,'scripts/check_onnx.py','--pytorch',str(checkpoint),'--onnx',str(onnx),
                               '--data',str(dataset),'--output',str(parity)],text=True,capture_output=True)
        print(result.stdout[-5000:]);print(result.stderr[-5000:])
        if result.returncode:
            if parity.exists():
                differences=json.loads(parity.read_text()).get('parity_disagreements',[])
                print('Gambar dengan perbedaan:',differences[:10],'; jumlah:',len(differences))
            raise RuntimeError('Pemeriksaan ONNX gagal; lihat pesan dan daftar gambar di atas.')
        print('Ekspor/parity selesai.')
    '''),cell('code', '''
        result=work/'jeruk-colab-output.zip'
        with zipfile.ZipFile(result,'w',zipfile.ZIP_DEFLATED) as z:
            for folder in ['models','evaluation','runs','provenance']:
                for path in (work/folder).rglob('*'):
                    if path.is_file():z.write(path,path.relative_to(work))
            z.write(work/'colab-packages.txt','colab-packages.txt')
        print('Unduh model, metadata, evaluasi, konfigurasi/log run. Tidak menyertakan token.')
        files.download(str(result))
    '''),cell('markdown', '''
        ## Setelah run selesai
        Simpan notebook beserta outputnya ke Drive. Ekstrak paket hasil di folder eksperimen baru pada laptop.
        Periksa evaluasi/parity sebelum mengganti `models/jeruk11n.onnx` dan pasangan JSON di deployment.
        Akurasi test sumber tidak menggantikan uji Android, kalibrasi ukuran atau 30 buah baru.
        Notebook ini untuk training/eksperimen; backend operasional tetap Render.
    ''')]
    notebook={'nbformat':4,'nbformat_minor':5,'metadata':{'colab':{'name':'JerukDeteksi_Colab.ipynb'},
              'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'accelerator':'GPU'},'cells':cells}
    destination=ROOT/'notebooks';destination.mkdir(exist_ok=True)
    (destination/'JerukDeteksi_Colab.ipynb').write_text(json.dumps(notebook,indent=2,ensure_ascii=False),encoding='utf-8')
    (output/'manifest.json').write_text(json.dumps({'zip_sha256':digest,'bytes':archive.stat().st_size,
                                                   'notebook_executed':False,'images':sum(v['images'] for v in audit['counts'].values())},indent=2),encoding='utf-8')
    print(f'Notebook dan paket siap: {archive.stat().st_size/1024**2:.1f} MiB. Belum ada run Colab.')
