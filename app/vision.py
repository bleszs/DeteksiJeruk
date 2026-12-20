from datetime import datetime
from io import BytesIO
from pathlib import Path
import hashlib
import json
from math import ceil
import threading
import warnings

import cv2
import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from app.config import CLASSES


def decode_image(data, max_pixels):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error', Image.DecompressionBombWarning)
            with Image.open(BytesIO(data)) as source:
                if source.format not in {'JPEG', 'PNG', 'WEBP'} or source.width * source.height > max_pixels:
                    raise ValueError('Gunakan JPG, PNG, atau WebP maksimal 16 megapiksel.')
                if min(source.size) < 48:
                    raise ValueError('Resolusi gambar terlalu kecil.')
                image = ImageOps.exif_transpose(source).convert('RGB')
                return cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2BGR)
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise ValueError('Berkas tidak dapat dibaca sebagai gambar yang aman.') from None


class Detector:
    def __init__(self, settings):
        self.settings = settings
        self.model = None
        self.reason = 'Checkpoint tiga kelas belum tersedia. Siapkan dataset dan jalankan training.'
        self.sha256 = None
        self.version = None
        self.input_size = settings.image_size
        self.lock = threading.Lock()
        path = settings.model_path
        meta_path = path.with_suffix('.json')
        if not path.is_file() or not meta_path.is_file():
            return
        try:
            meta = json.loads(meta_path.read_text(encoding='utf-8'))
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if meta.get('sha256') != digest or meta.get('architecture') != 'yolo11n' or meta.get('classes') != list(CLASSES.values()):
                self.reason = 'Metadata atau checksum checkpoint tidak cocok.'
                return
            size = int(meta.get('input_size', settings.image_size))
            if not 256 <= size <= 1280 or size % 32:
                self.reason = 'Ukuran input pada metadata model tidak valid.'
                return
            if path.suffix.lower() == '.onnx':
                from app.onnx_detector import OnnxRunner
                model = OnnxRunner(path, size)
            else:
                from ultralytics import YOLO
                model = YOLO(str(path), task='detect')
            names = {int(k): v for k, v in model.names.items()}
            if names != CLASSES or model.task != 'detect':
                self.reason = 'Checkpoint bukan detector dengan tiga kelas proyek yang benar.'
                return
            self.model, self.sha256 = model, digest
            self.input_size = size
            if not 256 <= self.input_size <= 1280 or self.input_size % 32:
                self.model = None
                self.reason = 'Ukuran input pada metadata model tidak valid.'
                return
            self.version = meta.get('version', digest[:12])
            self.reason = None
        except Exception:
            self.reason = 'Checkpoint gagal dimuat. Periksa metadata dan runtime model pada laptop.'

    def health(self):
        return {'ready': self.model is not None, 'reason': self.reason,
                'architecture': 'YOLO11n', 'version': self.version, 'sha256': self.sha256, 'input_size': self.input_size,
                'runtime': 'onnxruntime' if self.settings.model_path.suffix.lower() == '.onnx' else 'pytorch'}

    def predict(self, image):
        with self.lock:
            if self.settings.model_path.suffix.lower() == '.onnx':
                return self.model.infer(image, min(.2, self.settings.confidence))
            result = self.model.predict(image, conf=min(.2, self.settings.confidence), imgsz=self.input_size,
                                        device=self.settings.device, verbose=False)[0]
        return [{'class_id': int(b.cls.item()), 'confidence': float(b.conf.item()),
                 'bbox': [round(float(v), 2) for v in b.xyxy[0].tolist()]} for b in result.boxes]


def camera_color_class(image, detection):
    """Disambiguate yellow from orange inside a YOLO fruit box."""
    if detection['class_id'] != 2:
        return detection['class_id']
    x1, y1, x2, y2 = map(int, detection['bbox'])
    crop = image[y1:y2, x1:x2]
    if min(crop.shape[:2]) < 24:
        return 2
    hue, saturation, brightness = cv2.cvtColor(
        cv2.resize(crop, (64, 64), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2HSV
    ).transpose(2, 0, 1)
    # Sample inside the fruit outline, excluding dim pixels and glare.
    center = (np.arange(64) + .5 - 32) / 28.8
    inside = center[:, None]**2 + center[None, :]**2 <= 1
    usable = inside & (saturation >= 50) & (brightness >= 50) & (brightness < 240)
    if usable.sum() < .75 * inside.sum():
        return 2
    colors = hue[usable]
    yellow = (19 <= colors) & (colors < 32)
    if yellow.mean() >= .90 and (colors < 19).mean() <= .06:
        return 1
    return 2


def brighten_for_detection(image):
    """Lift shadows while preserving relative hue for a single inference retry."""
    lut = np.uint8(np.rint(255 * (np.arange(256) / 255)**.7))
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    hsv[:, :, 2] = cv2.LUT(hsv[:, :, 2], lut)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)


def measure(image, bbox, calibration, geometry):
    height, width = image.shape[:2]
    x1, y1, x2, y2 = [int(round(v)) for v in bbox]
    x1, y1, x2, y2 = max(0, x1), max(0, y1), min(width, x2), min(height, y2)
    value = {'rgb_mean': None, 'diameter_cm': None, 'size_class': None, 'diameter_px': None,
             'mask_status': 'invalid', 'diameter_mask_status': 'invalid', 'rgb_method': None,
             'calibration_id': None, 'measurement_reason': 'Mask kulit belum valid.'}
    box_w, box_h = x2 - x1, y2 - y1
    if box_w <= 0 or box_h <= 0:
        return value

    # Allow a slightly tight detector box to recover the whole fruit outline.
    pad_x, pad_y = ceil(.12 * box_w), ceil(.12 * box_h)
    left, top = max(0, x1 - pad_x), max(0, y1 - pad_y)
    crop = image[top:min(height, y2 + pad_y), left:min(width, x2 + pad_x)]
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, np.array([0, 55, 35], dtype=np.uint8), np.array([95, 255, 255], dtype=np.uint8))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))

    # Sample color within the original detector box independently of diameter.
    box_left, box_top = x1 - left, y1 - top
    patch = np.s_[box_top + int(.2*box_h):box_top + ceil(.8*box_h),
                  box_left + int(.2*box_w):box_left + ceil(.8*box_w)]
    rgb_mask = mask[patch]
    if cv2.countNonZero(rgb_mask) >= max(25, rgb_mask.size * .60):
        blue, green, red, _ = cv2.mean(crop[patch], mask=rgb_mask)
        value.update(rgb_mean=[round(red, 1), round(green, 1), round(blue, 1)], mask_status='valid', rgb_method='central_skin_hsv_patch')
        value['measurement_reason'] = 'RGB tersedia dari area tengah kulit; kontur diameter belum valid.'

    center_xy = (box_left + box_w / 2, box_top + box_h / 2)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contour = max((c for c in contours if cv2.pointPolygonTest(c, center_xy, False) >= 0),
                  key=cv2.contourArea, default=None)
    if contour is None:
        return value
    crop_h, crop_w = mask.shape
    bx, by, bw, bh = cv2.boundingRect(contour)
    area = cv2.contourArea(contour)
    perimeter = cv2.arcLength(contour, True)
    (_, _), (rect_w, rect_h), _ = cv2.minAreaRect(contour)
    if rect_w * rect_h > 0 and area / (rect_w * rect_h) > .88:
        value.update(rgb_mean=None, mask_status='invalid', rgb_method=None,
                     measurement_reason='Batas jeruk sulit dipisahkan dari latar. Gunakan alas putih polos.')
        return value
    if bx == 0 or by == 0 or bx + bw == crop_w or by + bh == crop_h:
        value['measurement_reason'] = 'Batas jeruk terpotong atau menyatu dengan latar. Gunakan alas putih polos dan tampilkan seluruh jeruk.'
        return value

    if area < box_w * box_h * .25 or perimeter == 0:
        return value
    # An attached leaf can leave a deep notch between it and the main body.
    # A smooth oval still fills its convex hull closely.
    hull_area = cv2.contourArea(cv2.convexHull(contour))
    if area < .95 * hull_area or 4 * np.pi * area / perimeter**2 < .45:
        value['measurement_reason'] = 'Bentuk tepi jeruk meragukan. Singkirkan daun atau benda yang menyentuh jeruk, lalu coba lagi.'
        return value
    if value['rgb_mean'] is None:
        skin_mask = np.zeros(mask.shape, dtype=np.uint8)
        cv2.drawContours(skin_mask, [contour], -1, 255, -1)
        skin_mask = cv2.bitwise_and(skin_mask, mask)
        blue, green, red, _ = cv2.mean(crop, mask=skin_mask)
        value.update(rgb_mean=[round(red, 1), round(green, 1), round(blue, 1)], mask_status='valid', rgb_method='validated_skin_contour')
    diameter_px = float(max(rect_w, rect_h))
    value.update(diameter_px=round(diameter_px, 2), diameter_mask_status='valid')
    if not calibration or calibration.get('geometry') != geometry:
        value['measurement_reason'] = 'Kalibrasi belum ada atau kamera/resolusi berubah.'
        return value
    diameter_cm = diameter_px / calibration['pixels_per_cm']
    if not .1 <= diameter_cm <= 30:
        value['measurement_reason'] = 'Estimasi di luar rentang aplikasi 0,1-30 cm. Periksa skala acuan dan posisi kamera.'
        return value
    value.update(diameter_cm=round(diameter_cm, 2), calibration_id=calibration['id'],
                 size_class='kecil' if diameter_cm < calibration['small_cm'] else 'sedang' if diameter_cm <= calibration['large_cm'] else 'besar',
                 measurement_reason='Estimasi pada setup terkalibrasi; validasi penggaris tetap diperlukan.')
    return value

