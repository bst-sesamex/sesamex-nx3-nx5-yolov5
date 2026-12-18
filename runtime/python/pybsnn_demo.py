import math
import cv2
import numpy as np
import os
import sys
from pybsnn import BSNNLite

def sigmoid(x):
    return 1 / (1 + np.exp(-x))

class YOLOv5Demo:
    def __init__(self, model_path, conf_threshold=0.25, iou_threshold=0.45):
        self.model = BSNNLite(model_path)
        self.out_info = self.model.get_output_info() if hasattr(self.model, "get_output_info") else None
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold
        self.input_size = (640, 640)
        self.strides = [8, 16, 32]
        orig_anchors = [
            [[10, 13], [16, 30], [33, 23]],      # stride 8
            [[30, 61], [62, 45], [59, 119]],     # stride 16
            [[116, 90], [156, 198], [373, 326]]  # stride 32
        ]
        self.anchors = np.array([orig_anchors[0], orig_anchors[1], orig_anchors[2]], dtype=np.float32)
        p = min(max(float(conf_threshold), 1e-6), 1.0 - 1e-6)
        self.logit_thr = math.log(p / (1.0 - p))

    def preprocess(self, img):
        h, w = img.shape[:2]
        r = min(self.input_size[0] / h, self.input_size[1] / w)
        sw, sh = int(round(w * r)), int(round(h * r))
        dw, dh = (self.input_size[1] - sw) / 2, (self.input_size[0] - sh) / 2
        inter = cv2.resize(img, (sw, sh), interpolation=cv2.INTER_LINEAR)
        top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
        left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
        padded = cv2.copyMakeBorder(inter, top, bottom, left, right, cv2.BORDER_CONSTANT, value=(114, 114, 114))
        return np.ascontiguousarray(padded.transpose(2, 0, 1), dtype=np.uint8)

    def postprocess(self, raw_outputs):
        all_boxes = []
        all_scores = []
        all_class_ids = []

        for i, stride in enumerate(self.strides):
            out = raw_outputs[i] 
            shape = list(out.shape)
            if 255 in shape or 256 in shape:
                c_idx = shape.index(255) if 255 in shape else shape.index(256)
                if c_idx != len(shape) - 1:
                    axes = [d for d in range(len(shape)) if d != c_idx] + [c_idx]
                    out = out.transpose(*axes)
            
            H_d, W_d, _ = out.shape
            out = out[..., :255].reshape(H_d, W_d, 3, 85)
            out = out.transpose(2, 0, 1, 3) # -> (3, H, W, 85)
            
            out = sigmoid(out)
            conf = out[..., 4] 
            cls_p = out[..., 5:] 
            scores = conf[..., None] * cls_p
            
            class_ids = np.argmax(scores, axis=-1)
            max_scores = np.max(scores, axis=-1)
            print(f"Max score at stride {stride}: {max_scores.max()}")
            
            mask = max_scores > self.conf_threshold
            a_idxs, y_idxs, x_idxs = np.where(mask)
            
            for a, y, x in zip(a_idxs, y_idxs, x_idxs):
                score = max_scores[a, y, x]
                cid = class_ids[a, y, x]
                dx, dy, dw, dh = out[a, y, x, :4]
                
                cx = (dx * 2 - 0.5 + x) * stride
                cy = (dy * 2 - 0.5 + y) * stride
                pw = (dw * 2)**2 * self.anchors[i][a][0]
                ph = (dh * 2)**2 * self.anchors[i][a][1]
                
                all_boxes.append([cx - pw/2, cy - ph/2, pw, ph])
                all_scores.append(score)
                all_class_ids.append(cid)

        if not all_boxes: return []
        all_boxes = np.array(all_boxes)
        all_scores = np.array(all_scores)
        all_class_ids = np.array(all_class_ids)

        indices = cv2.dnn.NMSBoxes(all_boxes.tolist(), all_scores.tolist(), 
                                  self.conf_threshold, self.iou_threshold)
        results = []
        if len(indices) > 0:
            for idx in indices.flatten():
                x, y, w, h = all_boxes[idx]
                results.append({'box': [x, y, x + w, y + h], 'score': all_scores[idx], 'class_id': all_class_ids[idx]})
        return results

    def postprocess_raw(self, raw_outputs):
        all_boxes = []
        all_scores = []
        all_class_ids = []

        for i, stride in enumerate(self.strides):
            out = raw_outputs[i]
            info = self.out_info[i]
            shape = list(out.shape)
            if 255 in shape or 256 in shape:
                c_idx = shape.index(255) if 255 in shape else shape.index(256)
                if c_idx != len(shape) - 1:
                    axes = [d for d in range(len(shape)) if d != c_idx] + [c_idx]
                    out = out.transpose(*axes)

            H_d, W_d, _ = out.shape
            raw4 = out[..., :255].reshape(H_d, W_d, 3, 85)
            per_ch = info.get("per_channel", False)
            scales = np.asarray(info.get("scales", [info.get("scale", 1.0)]), dtype=np.float32)

            if not per_ch and float(scales[0]) > 0.0 and raw4.dtype in (np.int8, np.int16):
                sc = float(scales[0])
                raw_thr = math.floor(self.logit_thr / sc)
                y_idxs, x_idxs, a_idxs = np.nonzero(raw4[..., 4] > raw_thr)
                if a_idxs.size == 0:
                    continue
                sel = sigmoid(raw4[y_idxs, x_idxs, a_idxs].astype(np.float32) * np.float32(sc))
            else:
                if per_ch:
                    sc_vec = scales[:255].reshape(3, 85)
                    max_sc = float(sc_vec[:, 4].max())
                    raw_thr = math.floor(self.logit_thr / max(max_sc, 1e-6))
                    y_idxs, x_idxs, a_idxs = np.nonzero(raw4[..., 4] > raw_thr)
                    if a_idxs.size == 0:
                        continue
                    sel = sigmoid(raw4[y_idxs, x_idxs, a_idxs].astype(np.float32) * sc_vec[a_idxs])
                else:
                    sel = sigmoid(raw4.astype(np.float32) * np.float32(scales[0]))
                    y_idxs, x_idxs, a_idxs = np.nonzero(sel[..., 4] > self.conf_threshold)
                    if a_idxs.size == 0:
                        continue
                    sel = sel[y_idxs, x_idxs, a_idxs]

            scores_mat = sel[:, 4:5] * sel[:, 5:]
            cids = np.argmax(scores_mat, axis=1)
            best_sc = scores_mat[np.arange(len(cids)), cids]
            keep = best_sc > self.conf_threshold
            if not keep.any():
                continue

            a_k, y_k, x_k = a_idxs[keep], y_idxs[keep], x_idxs[keep]
            sel_k, cids_k, sc_k = sel[keep], cids[keep], best_sc[keep]
            cx = (sel_k[:, 0] * 2.0 - 0.5 + x_k) * stride
            cy = (sel_k[:, 1] * 2.0 - 0.5 + y_k) * stride
            anc_k = self.anchors[i][a_k]
            pw = (sel_k[:, 2] * 2.0) ** 2 * anc_k[:, 0]
            ph = (sel_k[:, 3] * 2.0) ** 2 * anc_k[:, 1]
            bx = cx - pw * 0.5
            by = cy - ph * 0.5
            for j in range(len(sc_k)):
                all_boxes.append([float(bx[j]), float(by[j]), float(pw[j]), float(ph[j])])
                all_scores.append(float(sc_k[j]))
                all_class_ids.append(int(cids_k[j]))

        if not all_boxes:
            return []
        indices = cv2.dnn.NMSBoxes(all_boxes, all_scores, self.conf_threshold, self.iou_threshold)
        results = []
        if len(indices) > 0:
            for idx in indices.flatten():
                x, y, w, h = all_boxes[idx]
                results.append({'box': [x, y, x + w, y + h], 'score': all_scores[idx], 'class_id': all_class_ids[idx]})
        return results

    def run(self, image_path):
        img_orig = cv2.imread(image_path)
        if img_orig is None: return None, None
        img_input = self.preprocess(img_orig)
        import time
        if self.out_info is not None:
            _ = self.model.inference([img_input], dequant=False)
            t0 = time.perf_counter()
            raw_outputs = self.model.inference([img_input], dequant=False)
            infer_time = (time.perf_counter() - t0) * 1000
            print(f"-> bsnn model inference time : {infer_time:.3f} ms")
            results = self.postprocess_raw(raw_outputs)
        else:
            _ = self.model.inference([img_input])
            t0 = time.perf_counter()
            raw_outputs = self.model.inference([img_input])
            infer_time = (time.perf_counter() - t0) * 1000
            print(f"-> bsnn model inference time : {infer_time:.3f} ms")
            results = self.postprocess(raw_outputs)
        return results, img_orig

if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, os.path.normpath(os.path.join(base_dir, "../common")))
    from pybsnn_paths import resolve_model_dir, resolve_prebuild_asset

    # Variant: yolov5n | yolov5s | yolov5m (default) | yolov5l; pass as argv[1] or VARIANT env.
    variant = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("VARIANT", "yolov5m")
    model_dir = resolve_model_dir(
        base_dir,
        variant,
        inner_model=True,
        extra_candidates=("yolov5_c1200/model", f"model/c1200/{variant}-c1200/model"),
    )
    image_path = resolve_prebuild_asset(base_dir, "139.jpg")
    demo = YOLOv5Demo(model_dir)
    results, img = demo.run(image_path)
    if results is not None:
        print(f"Detected {len(results)} objects.")
        h_orig, w_orig = img.shape[:2]
        input_size = 640
        gain = min(input_size / h_orig, input_size / w_orig)
        pad_w = (input_size - w_orig * gain) / 2
        pad_h = (input_size - h_orig * gain) / 2
        for res in results:
            x1, y1, x2, y2 = res['box']
            x1, y1, x2, y2 = int((x1-pad_w)/gain), int((y1-pad_h)/gain), int((x2-pad_w)/gain), int((y2-pad_h)/gain)
            cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
            label = f"class {res['class_id']} {res['score']:.2f}"
            cv2.putText(img, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            print(f" - {label} at [{x1}, {y1}, {x2}, {y2}]")
        cv2.imwrite("pybsnn_result.jpg", img)
        print("Saved result to pybsnn_result.jpg")
