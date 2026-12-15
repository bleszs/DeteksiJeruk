"""YOLO11 detection inference using ONNX Runtime only; no PyTorch dependency."""
import ast
import json

import cv2
import numpy as np


class OnnxRunner:
    task = 'detect'

    def __init__(self, path, size):
        import onnxruntime as ort
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        options.inter_op_num_threads = 1
        self.session = ort.InferenceSession(str(path), sess_options=options, providers=['CPUExecutionProvider'])
        inputs = self.session.get_inputs()
        if len(inputs) != 1 or inputs[0].type != 'tensor(float)' or inputs[0].shape != [1, 3, size, size]:
            raise ValueError('ONNX harus FP32 statis, batch 1, NCHW sesuai metadata.')
        metadata = self.session.get_modelmeta().custom_metadata_map
        names = ast.literal_eval(metadata.get('names', '{}'))
        self.names = {int(key): value for key, value in names.items()}
        if metadata.get('task') != 'detect':
            raise ValueError('ONNX bukan task detect.')
        self.input_name = inputs[0].name
        self.size = size

    def infer(self, image, threshold):
        height, width = image.shape[:2]
        ratio = min(self.size / height, self.size / width)
        resized_width, resized_height = round(width * ratio), round(height * ratio)
        left = round((self.size - resized_width) / 2 - .1)
        top = round((self.size - resized_height) / 2 - .1)
        resized = cv2.resize(image, (resized_width, resized_height), interpolation=cv2.INTER_LINEAR)
        canvas = np.full((self.size, self.size, 3), 114, dtype=np.uint8)
        canvas[top:top + resized_height, left:left + resized_width] = resized
        tensor = np.ascontiguousarray(canvas[:, :, ::-1].transpose(2, 0, 1)[None], dtype=np.float32) / 255
        output = self.session.run(None, {self.input_name: tensor})[0]
        if output.ndim != 3 or output.shape[0] != 1 or output.shape[1] != 4 + len(self.names):
            raise ValueError('Output ONNX bukan YOLO11 detection tanpa NMS.')
        rows = output[0].T
        classes = rows[:, 4:].argmax(axis=1)
        scores = rows[np.arange(len(rows)), classes + 4]
        selected = scores >= threshold
        boxes, scores, classes = rows[selected, :4].copy(), scores[selected], classes[selected]
        if not len(boxes):
            return []
        boxes[:, :2] -= boxes[:, 2:] / 2
        boxes[:, 2:] += boxes[:, :2]
        boxes[:, [0, 2]] = (boxes[:, [0, 2]] - left) / ratio
        boxes[:, [1, 3]] = (boxes[:, [1, 3]] - top) / ratio
        # Class-aware greedy NMS, same 0.7 overlap threshold as the baseline runtime.
        order = np.argsort(-scores, kind='stable')
        keep = []
        while len(order) and len(keep) < 300:
            current, rest = order[0], order[1:]
            keep.append(current)
            if not len(rest):
                break
            intersection = np.maximum(0, np.minimum(boxes[current, 2:], boxes[rest, 2:]) -
                                      np.maximum(boxes[current, :2], boxes[rest, :2])).prod(axis=1)
            area = np.maximum(0, boxes[:, 2:] - boxes[:, :2]).prod(axis=1)
            iou = intersection / np.maximum(area[current] + area[rest] - intersection, 1e-7)
            order = rest[(classes[rest] != classes[current]) | (iou <= .7)]
        boxes[:, [0, 2]] = boxes[:, [0, 2]].clip(0, width)
        boxes[:, [1, 3]] = boxes[:, [1, 3]].clip(0, height)
        return [{'class_id': int(classes[i]), 'confidence': float(scores[i]),
                 'bbox': [round(float(v), 2) for v in boxes[i]]} for i in keep]
