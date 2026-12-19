English | [简体中文](./README_cn.md)

# YOLOv5

Supported platforms: **NX-3000-D008-M** and **NX-5000-D016-M**.

Ultralytics YOLOv5 object detection family (`yolov5n`, `yolov5s`, `yolov5m` BST ReLU, `yolov5l`; 640x640 RGB). Models are compiled with BSTNNX 8.3.1 for both platforms. This repository provides the compiled packages, Python and C++ samples, conversion configs and test reports.

## Overview

- **Task**: Object detection
- **Paper / Reference**: https://github.com/ultralytics/yolov5
- **Upstream**: [ultralytics/yolov5](https://github.com/ultralytics/yolov5)
- **Toolchain**: BSTNNX 8.3.1 (`8.3.1-de1720ad`)
- **Board runtime**: libbsnnrt 0.13.0

Training code is not part of this repository.

### Deployment notes

- Input: 640x640 RGB letterbox (pad 114), planar uint8 (RGB888P WHD); normalization runs on the NPU input stage.
- `yolov5m` uses BST ReLU retrained weights (`yolov5m_bst.onnx`), while `yolov5n`/`s`/`l` use official Ultralytics v7.0 SiLU weights.
- Output: 3 detection heads (strides 8/16/32); sigmoid, anchor decoding and NMS run on CPU.

## Supported models

| Model | Task | Input | Parts | NX-3000-D008-M (FPS) | NX-5000-D016-M (FPS) |
|-|-|-|-:|-:|-:|
| `yolov5n` | Object detection | 1x3x640x640 | 1 | [45.10](benchmarks/a1000/yolov5n-a1000/detect.md) | [101.58](benchmarks/c1200/yolov5n-c1200/detect.md) |
| `yolov5s` | Object detection | 1x3x640x640 | 1 | [36.84](benchmarks/a1000/yolov5s-a1000/detect.md) | [72.25](benchmarks/c1200/yolov5s-c1200/detect.md) |
| `yolov5m` | Object detection | 1x3x640x640 | 1 | [87.35](benchmarks/a1000/yolov5m-a1000/detect.md) | [145.54](benchmarks/c1200/yolov5m-c1200/detect.md) |
| `yolov5l` | Object detection | 1x3x640x640 | 1 | [16.06](benchmarks/a1000/yolov5l-a1000/detect.md) | [27.18](benchmarks/c1200/yolov5l-c1200/detect.md) |

Each package runs with random inputs and batch size 1. After one warm-up, a monotonic clock on the board measures only `bsnn_run` and `bsnn_wait`. Input copies, explicit memory synchronization and CPU pre- and post-processing are excluded. Each of three rounds averages N calls. The reported latency is the median of the three round means. Equivalent FPS is 1000 divided by latency in milliseconds. Single-package rates use the unrounded latency. Split-model sums use the displayed millisecond values. Stability is measured separately. [Method](./evaluator/README.md)

## Accuracy

| Model | Dataset | Metric | FP32 (ONNX Runtime) | NX-3000-D008-M (INT8) | NX-5000-D016-M (INT8) |
|-|-|-|-:|-:|-:|
| `yolov5n` | COCO val2017 (5000 images) | box mAP50-95 / mAP50 (%) | 27.65 / 45.41 | - | 20.54 / 35.45 |
| `yolov5s` | COCO val2017 (5000 images) | box mAP50-95 / mAP50 (%) | 37.09 / 56.48 | - | 29.71 / 47.47 |
| `yolov5m` | COCO val2017 (5000 images) | box mAP50-95 / mAP50 (%) | 42.79 / 61.84 | - | 35.72 / 54.57 |
| `yolov5l` | COCO val2017 (5000 images) | box mAP50-95 / mAP50 (%) | 48.47 / 66.77 | - | 40.05 / 59.70 |

For the evaluation method, see [evaluator/README.md](./evaluator/README.md).

## Model packages

| Platform | Model | Package directories (execution order) | Size | Config | Report |
|-|-|-|-:|-|-|
| NX-3000-D008-M | `yolov5n` | `yolov5n-a1000` | 2.1 MiB | [1](conversion/configs/a1000/yolov5n-a1000/detect.yaml) | [1](benchmarks/a1000/yolov5n-a1000/detect.md) |
| NX-5000-D016-M | `yolov5n` | `yolov5n-c1200` | 1.9 MiB | [1](conversion/configs/c1200/yolov5n-c1200/detect.yaml) | [1](benchmarks/c1200/yolov5n-c1200/detect.md) |
| NX-3000-D008-M | `yolov5s` | `yolov5s-a1000` | 7.2 MiB | [1](conversion/configs/a1000/yolov5s-a1000/detect.yaml) | [1](benchmarks/a1000/yolov5s-a1000/detect.md) |
| NX-5000-D016-M | `yolov5s` | `yolov5s-c1200` | 7.1 MiB | [1](conversion/configs/c1200/yolov5s-c1200/detect.yaml) | [1](benchmarks/c1200/yolov5s-c1200/detect.md) |
| NX-3000-D008-M | `yolov5m` | `yolov5m-a1000` | 20.4 MiB | [1](conversion/configs/a1000/yolov5m-a1000/detect.yaml) | [1](benchmarks/a1000/yolov5m-a1000/detect.md) |
| NX-5000-D016-M | `yolov5m` | `yolov5m-c1200` | 20.3 MiB | [1](conversion/configs/c1200/yolov5m-c1200/detect.yaml) | [1](benchmarks/c1200/yolov5m-c1200/detect.md) |
| NX-3000-D008-M | `yolov5l` | `yolov5l-a1000` | 44.9 MiB | [1](conversion/configs/a1000/yolov5l-a1000/detect.yaml) | [1](benchmarks/a1000/yolov5l-a1000/detect.md) |
| NX-5000-D016-M | `yolov5l` | `yolov5l-c1200` | 44.8 MiB | [1](conversion/configs/c1200/yolov5l-c1200/detect.yaml) | [1](benchmarks/c1200/yolov5l-c1200/detect.md) |

The model packages are stored in this repository under `model/<chip>/<package>/` and can be used on the board right after cloning. Run `sh tools/verify.sh --chip <chip> <model>` to check every file against the SHA256 in `manifest.yaml`.

## Layout

```text
.
├── README.md / README_cn.md
├── LICENSE                                # MIT
├── manifest.yaml                          # model index and per-file SHA256
├── model/<chip>/<package>/                # compiled model packages
├── conversion/                            # export assets and compile configs
├── benchmarks/<chip>/<package>/<task>.md  # per-package test report
├── runtime/{common,cpp*,python}/          # Python and C++ samples, shared headers
├── evaluator/                             # benchmark and accuracy instructions
├── test_data/                             # sample inputs and reference outputs
└── tools/                                 # zoo.py, verify / run / benchmark scripts, bsnn_bench
```

## Quick start

Requirements on the board: libbsnnrt 0.13.0 with PyBSNN, Python 3 with numpy, opencv-python and PyYAML, and g++ / CMake for the C++ sample.

Check the board installation with `python3 -c "import pybsnn"`. To install PyBSNN, obtain a wheel matching the board image, Python ABI and libbsnnrt from the corresponding SDK release. Copy it to the board. The repository does not include a wheel.

```bash
read -r -p "PyBSNN wheel path: " PYBSNN_WHEEL
sh tools/install_pybsnn.sh "$PYBSNN_WHEEL"
```

```bash
# On the board, from the repository root (use --chip a1000 on NX-3000-D008-M where supported)
python3 tools/zoo.py list
sh tools/verify.sh --chip c1200 yolov5s
sh tools/run.sh yolov5s --chip c1200
sh tools/benchmark.sh yolov5s --chip c1200

# Python sample (PyBSNN)
(cd runtime/python && python3 pybsnn_demo.py)

# C++ sample (native build on the board)
sh tools/build.sh
(cd runtime/cpp && bash run_demo.sh)
```

To compile the models yourself, see [conversion/README.md](./conversion/README.md).

## License

The code and documentation in this repository are licensed under the MIT License, see [LICENSE](./LICENSE).

The models are derived from the third-party projects and datasets below. Use and redistribution of the compiled models must also follow their licenses:

| Component | Source | License |
|-|-|-|
| Model code and weights | [ultralytics/yolov5](https://github.com/ultralytics/yolov5) | GPL-3.0 |
| Training data | [COCO 2017](https://cocodataset.org/) | CC BY 4.0 |
