"""Export a verified custom checkpoint; preserve the original model and provenance."""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import shutil


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--model', type=Path, default=Path('models/best.pt'))
    parser.add_argument('--output', type=Path, default=Path('models/jeruk11n.onnx'))
    parser.add_argument('--size', type=int, help='Optional square inference input size for the export')
    args = parser.parse_args()
    metadata = json.loads(args.model.with_suffix('.json').read_text(encoding='utf-8'))
    digest = hashlib.sha256(args.model.read_bytes()).hexdigest()
    if digest != metadata['sha256'] or metadata['classes'] != ['mentah', 'setengah_matang', 'matang']:
        raise SystemExit('Checkpoint/metadata tidak cocok.')
    if args.output.exists() or args.output.with_suffix('.json').exists():
        raise SystemExit('Tujuan sudah ada; gunakan path baru agar provenance tidak tertimpa.')
    if args.model.with_suffix('.json').resolve() == args.output.with_suffix('.json').resolve():
        raise SystemExit('Nama output harus berbeda agar metadata PyTorch tidak tertimpa.')
    from ultralytics import YOLO
    size = args.size if args.size is not None else metadata['input_size']
    if not 256 <= size <= 1280 or size % 32:
        parser.error('--size must be a multiple of 32 between 256 and 1280')
    exported = Path(YOLO(str(args.model)).export(format='onnx', imgsz=size, batch=1,
                                               dynamic=False, simplify=False, opset=17, half=False, nms=False, device='cpu'))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if exported.resolve() != args.output.resolve():
        shutil.copy2(exported, args.output)
    metadata.update(source_pytorch_sha256=digest, sha256=hashlib.sha256(args.output.read_bytes()).hexdigest(),
                    format='onnx', input_layout='NCHW', dtype='float32', export_opset=17,
                    input_size=size,
                    training_origin=metadata.get('training_origin','not recorded in source metadata'),
                    export_note='Export does not retrain; training provenance is preserved.',
                    export_packages={name: importlib.metadata.version(name) for name in ['ultralytics', 'onnx', 'torch']},
                    onnx_parity_status='not yet measured')
    if args.size is not None:
        metadata['version'] = args.output.stem
    args.output.with_suffix('.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    print(f'ONNX dan metadata disimpan: {args.output}. Training source tidak diubah.')
