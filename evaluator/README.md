English | [简体中文](./README_cn.md)

# YOLOv5 Evaluation

This document describes how the benchmark and accuracy figures in this repository are measured.

## Requirements

- Board: NX-3000-D008-M or NX-5000-D016-M with libbsnnrt `0.13.0` and PyBSNN.
- Model packages under `model/<chip>/` verified by `sh tools/verify.sh --chip <chip>`.

## NPU inference benchmark

2026-12-18 · libbsnnrt 0.13.0 · firmware master-v8.0.0 · automatic engine selection.

| Board | System | Kernel | bstnpu driver |
|---|---|---|---|
| NX-3000-D008-M | 2.1.0_20261117-001338_371859 | 5.10.59+2.0.0-rt52 | 0.1.5 |
| NX-5000-D016-M | V2.1.1_20261210-224245_391612 | 6.1.64-rt17 | 0.2.3 |

Each package runs with random inputs and batch size 1. After one warm-up, a monotonic clock on the board measures only `bsnn_run` and `bsnn_wait`. Input copies, explicit memory synchronization and CPU pre- and post-processing are excluded. Each of three rounds averages N calls. The reported latency is the median of the three round means. Equivalent FPS is 1000 divided by latency in milliseconds.

An independent two-call probe sets N to 50 below 15 ms, 20 from 15 to under 80 ms, 8 from 80 to under 300 ms, or 3 at 300 ms and above. Single-package rates use unrounded latency. Split estimates add the reported millisecond values. A separate stability test runs for at least five seconds and counts calls by completion status. Numbered links lead to the reports. Timing does not verify accuracy.

| Model | Packages | NX-3000-D008-M (ms / FPS) | NX-5000-D016-M (ms / FPS) |
|---|---:|---:|---:|
| `yolov5n` | 1 | 22.174 / 45.10 ([1](../benchmarks/a1000/yolov5n-a1000/detect.md)) | 9.844 / 101.58 ([1](../benchmarks/c1200/yolov5n-c1200/detect.md)) |
| `yolov5s` | 1 | 27.141 / 36.84 ([1](../benchmarks/a1000/yolov5s-a1000/detect.md)) | 13.841 / 72.25 ([1](../benchmarks/c1200/yolov5s-c1200/detect.md)) |
| `yolov5m` | 1 | 11.449 / 87.35 ([1](../benchmarks/a1000/yolov5m-a1000/detect.md)) | 6.871 / 145.54 ([1](../benchmarks/c1200/yolov5m-c1200/detect.md)) |
| `yolov5l` | 1 | 62.281 / 16.06 ([1](../benchmarks/a1000/yolov5l-a1000/detect.md)) | 36.789 / 27.18 ([1](../benchmarks/c1200/yolov5l-c1200/detect.md)) |

### Reproduce on the board

Install g++ with C++17 support and the libbsnnrt and libbsrpc development files on the board. Start Bash at the repository root and select the target platform.

```bash
CHIP=c1200  # NX-5000-D016-M: c1200, NX-3000-D008-M: a1000
sh tools/bench/build.sh
sh tools/verify.sh --chip "$CHIP" yolov5n
sh tools/benchmark.sh yolov5n --chip "$CHIP"
```

## Accuracy

| Model | Dataset | Metric | FP32 (ONNX Runtime) | NX-3000-D008-M (INT8) | NX-5000-D016-M (INT8) |
|-|-|-|-:|-:|-:|
| `yolov5n` | COCO val2017 (5000 images) | box mAP50-95 / mAP50 (%) | 27.65 / 45.41 | - | 20.54 / 35.45 |
| `yolov5s` | COCO val2017 (5000 images) | box mAP50-95 / mAP50 (%) | 37.09 / 56.48 | - | 29.71 / 47.47 |
| `yolov5m` | COCO val2017 (5000 images) | box mAP50-95 / mAP50 (%) | 42.79 / 61.84 | - | 35.72 / 54.57 |
| `yolov5l` | COCO val2017 (5000 images) | box mAP50-95 / mAP50 (%) | 48.47 / 66.77 | - | 40.05 / 59.70 |

Inspect the evaluation options from the repository root. Prepare the held-out data described in the script. Use the host for float references and scoring, and the board for PyBSNN inference.

```bash
python3 evaluator/eval_coco.py --help
```
