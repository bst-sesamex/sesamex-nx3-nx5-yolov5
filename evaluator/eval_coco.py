#!/usr/bin/env python3
"""COCO val2017 mAP for the YOLOv5 family (n/s/m/l), float ONNX or board model, same decode.

Preprocessing, decode and NMS follow runtime/python/pybsnn_demo.py (letterbox 640, pad 114, RGB uint8
input fed to the board; float ONNX gets the same pixels / 255).  Two NMS protocols are written per run:
  demo : score 0.25, IoU 0.45, class-agnostic NMS (the thresholds of the demo runtime)
  coco : score 0.001, IoU 0.60, per-class NMS, max 300 detections (the usual COCO mAP setting)

  python3 eval_coco.py --backend ort   --model yolov5n.onnx --images val2017 --ann instances_val2017.json --tag yolov5n_float
  python3 eval_coco.py --backend board --model ../model/c1200/yolov5n-c1200 --images val2017 --ann ... --tag yolov5n_board
Add --limit N for a quick subset.  The board has no pycocotools: run with --dets-only there (writes the
detection json only), then score on a PC with: python3 eval_coco.py --score-only --ann ... --tag <tag> --out <dir>  Detections are saved to <out>/<tag>_<protocol>.json.
"""
import argparse
import json
import os
import time

import cv2
import numpy as np

STRIDES = [8, 16, 32]
ANCHORS = np.array([[[10, 13], [16, 30], [33, 23]],
                    [[30, 61], [62, 45], [59, 119]],
                    [[116, 90], [156, 198], [373, 326]]], dtype=np.float32)
PROTOCOLS = {"demo": dict(conf=0.25, iou=0.45, agnostic=True, max_det=1000),
             "coco": dict(conf=0.001, iou=0.60, agnostic=False, max_det=300)}
# 80 contiguous ids -> COCO category ids
COCO91 = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 27, 28, 31, 32,
          33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59,
          60, 61, 62, 63, 64, 65, 67, 70, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 84, 85, 86, 87, 88, 89, 90]


def letterbox(img, size=640):
    h, w = img.shape[:2]
    r = min(size / h, size / w)
    sw, sh = int(round(w * r)), int(round(h * r))
    dw, dh = (size - sw) / 2, (size - sh) / 2
    inter = cv2.resize(img, (sw, sh), interpolation=cv2.INTER_LINEAR)
    top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
    left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
    pad = cv2.copyMakeBorder(inter, top, bottom, left, right, cv2.BORDER_CONSTANT, value=(114, 114, 114))
    return pad, r, left, top  # BGR 640x640


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def decode(outputs, min_conf):
    """3 raw heads (255 ch, any layout) -> candidate boxes xywh (input pixels), scores, class ids."""
    boxes, scores, cls = [], [], []
    for i, stride in enumerate(STRIDES):
        out = np.asarray(outputs[i], dtype=np.float32)
        shape = list(out.shape)
        c_idx = shape.index(255) if 255 in shape else shape.index(256)
        axes = [d for d in range(len(shape)) if d != c_idx] + [c_idx]
        out = out.transpose(*axes)
        out = out.reshape(out.shape[-3:])[..., :255]
        h, w, _ = out.shape
        out = out.reshape(h, w, 3, 85).transpose(2, 0, 1, 3)  # 3,H,W,85
        # cheap pre-filter on logits before the full sigmoid
        obj_logit = out[..., 4]
        keep = obj_logit > np.log(min_conf / (1 - min_conf)) if min_conf < 1 else obj_logit > 0
        a, y, x = np.where(keep)
        if a.size == 0:
            continue
        p = sigmoid(out[a, y, x])
        sc = p[:, 4:5] * p[:, 5:]
        cid = sc.argmax(1)
        s = sc[np.arange(len(cid)), cid]
        m = s > min_conf
        a, y, x, p, cid, s = a[m], y[m], x[m], p[m], cid[m], s[m]
        cx = (p[:, 0] * 2 - 0.5 + x) * stride
        cy = (p[:, 1] * 2 - 0.5 + y) * stride
        pw = (p[:, 2] * 2) ** 2 * ANCHORS[i][a, 0]
        ph = (p[:, 3] * 2) ** 2 * ANCHORS[i][a, 1]
        boxes.append(np.stack([cx - pw / 2, cy - ph / 2, pw, ph], 1))
        scores.append(s)
        cls.append(cid)
    if not boxes:
        return np.zeros((0, 4)), np.zeros(0), np.zeros(0, int)
    return np.concatenate(boxes), np.concatenate(scores), np.concatenate(cls)


def nms(boxes, scores, cls, conf, iou, agnostic, max_det):
    m = scores > conf
    boxes, scores, cls = boxes[m], scores[m], cls[m]
    if len(scores) > 3000:
        t = np.argsort(-scores)[:3000]
        boxes, scores, cls = boxes[t], scores[t], cls[t]
    if len(scores) == 0:
        return boxes, scores, cls
    b = boxes.copy()
    if not agnostic:
        b[:, 0] += cls * 4096.0
    idx = cv2.dnn.NMSBoxes(b.tolist(), scores.tolist(), conf, iou)
    idx = np.array(idx).reshape(-1)[:max_det]
    return boxes[idx], scores[idx], cls[idx]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=["ort", "board"])
    ap.add_argument("--model", help="ONNX file (ort) or model dir with .meta (board)")
    ap.add_argument("--images")
    ap.add_argument("--dets-only", action="store_true", help="skip COCOeval (no pycocotools on board)")
    ap.add_argument("--score-only", action="store_true", help="only score existing <out>/<tag>_<protocol>.json")
    ap.add_argument("--ann", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--out", default="./eval_out")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    if args.dets_only:
        class COCO:  # minimal stand-in: only image info is needed to write detections
            def __init__(self, f):
                self.imgs = {i["id"]: i for i in json.load(open(f))["images"]}

            def getImgIds(self):
                return list(self.imgs)

            def loadImgs(self, i):
                return [self.imgs[i]]
    else:
        from pycocotools.coco import COCO
        from pycocotools.cocoeval import COCOeval
    gt = COCO(args.ann)
    img_ids = sorted(gt.getImgIds())
    if args.limit:
        img_ids = img_ids[:args.limit]
    dets = {k: [] for k in PROTOCOLS}
    if args.score_only:
        for name in PROTOCOLS:
            dets[name] = json.load(open(os.path.join(args.out, f"{args.tag}_{name}.json")))
        return score(gt, COCOeval, dets, img_ids, args)

    if args.backend is None or not (args.model and args.images):
        ap.error("--backend, --model and --images are required unless --score-only")
    if args.backend == "ort":
        import onnxruntime as ort
        sess = ort.InferenceSession(args.model, providers=["CPUExecutionProvider"])
        in_name = sess.get_inputs()[0].name

        def infer(bgr640):
            x = cv2.cvtColor(bgr640, cv2.COLOR_BGR2RGB).transpose(2, 0, 1)[None].astype(np.float32) / 255.0
            return sess.run(None, {in_name: x})
    else:
        from pybsnn import BSNNLite
        model = BSNNLite(args.model)

        def infer(bgr640):
            rgb = np.ascontiguousarray(cv2.cvtColor(bgr640, cv2.COLOR_BGR2RGB).transpose(2, 0, 1), dtype=np.uint8)
            return model.inference([rgb])

    t0 = time.time()
    for n, iid in enumerate(img_ids):
        info = gt.loadImgs(iid)[0]
        img = cv2.imread(os.path.join(args.images, info["file_name"]))
        pad, r, left, top = letterbox(img)
        boxes, scores, cls = decode(infer(pad), min(p["conf"] for p in PROTOCOLS.values()))
        for name, p in PROTOCOLS.items():
            b, s, c = nms(boxes, scores, cls, p["conf"], p["iou"], p["agnostic"], p["max_det"])
            for bb, ss, cc in zip(b, s, c):
                x1 = np.clip((bb[0] - left) / r, 0, info["width"])
                y1 = np.clip((bb[1] - top) / r, 0, info["height"])
                x2 = np.clip((bb[0] + bb[2] - left) / r, 0, info["width"])
                y2 = np.clip((bb[1] + bb[3] - top) / r, 0, info["height"])
                dets[name].append({"image_id": iid, "category_id": COCO91[int(cc)],
                                   "bbox": [round(float(x1), 2), round(float(y1), 2),
                                            round(float(x2 - x1), 2), round(float(y2 - y1), 2)],
                                   "score": round(float(ss), 5)})
        if n % 200 == 0:
            print(f"{n}/{len(img_ids)} {time.time() - t0:.0f}s", flush=True)

    for name, d in dets.items():
        json.dump(d, open(os.path.join(args.out, f"{args.tag}_{name}.json"), "w"))
    if not args.dets_only:
        score(gt, COCOeval, dets, img_ids, args)


def score(gt, COCOeval, dets, img_ids, args):
    res = {}
    for name, d in dets.items():
        path = os.path.join(args.out, f"{args.tag}_{name}.json")
        if not d:
            res[name] = [0.0, 0.0]
            continue
        ev = COCOeval(gt, gt.loadRes(path), "bbox")
        ev.params.imgIds = img_ids
        ev.evaluate(); ev.accumulate(); ev.summarize()
        res[name] = [float(ev.stats[0]), float(ev.stats[1])]
    print("RESULT", args.tag, json.dumps({k: {"mAP50-95": round(v[0], 4), "mAP50": round(v[1], 4)} for k, v in res.items()}))


if __name__ == "__main__":
    main()
