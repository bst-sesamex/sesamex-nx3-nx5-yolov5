# YOLOv5 · `yolov5l-c1200`

Object detection · NX-5 (C1200) · BSTNNX `8.3.1-de1720ad` · model `yolov5l`

## Test environment

| Item | Value |
|---|---|
| Board | Aura · NX-5 (C1200) |
| System | BST OS `V2.1.1_20261210-224245_391612`, kernel `6.1.64-rt17` |
| Runtime | libbsnnrt `0.13.0`, bstnpu `0.2.3`, firmware `master-v8.0.0`, auto engine |
| Tool | `tools/bench/bsnn_bench` (native C++17 build) |
| Method | Random input, batch 1. One untimed warm-up. Each of three rounds averages N synchronous `bsnn_run` + `bsnn_wait` calls. Report the median of the round means. Exclude input copies, explicit memory synchronization, CPU preprocessing and postprocessing. |
| Round length | A separate probe selects 50, 20, 8 or 3 calls per round at thresholds of 15, 80 and 300 ms. |
| Stability | Separate back-to-back run for at least 5 seconds after timing. |
| Date | 2026-12-18 |

## Results

| Item | Value |
|---|---|
| Timing status | Completed |
| Latency (median) | **36.789 ms** (rounds: 36.789, 36.798, 36.785 ms, 20 inferences per round) |
| Equivalent rate | **27.18 FPS** |
| Probe latency | 36.776 ms |
| NPU memory | 247.1 MiB (weights 44.6 MiB, internal 199.3 MiB, I/O 3.2 MiB) |
| Stability | 136 inferences in 5.04 s, 0 failures |
| Model UID | `0x4aab94f5` |

Equivalent FPS uses the unrounded package latency. A split-model estimate sums the displayed per-package latencies once each, excluding inter-stage work and repeated calls. Stability counts use a separate wall-clock interval. This timing test does not validate output accuracy.

## Inputs and outputs

| Tensor | Shape | Type | Format | Layout |
|-|-|-|-|-|
| input `images` | 1x3x640x640 | UINT8 | RGB888P | WHD |
| outputs | 3 tensors | | | |

## Package

Directory `model/c1200/yolov5l-c1200/`, compiled from [`conversion/configs/c1200/yolov5l-c1200/detect.yaml`](../../../conversion/configs/c1200/yolov5l-c1200/detect.yaml).

| File | Size (bytes) | SHA256 |
|-|-:|-|
| `weights.bin` | 46,762,496 | `3dec4107b4163a7c68938850a8c3005e3e0fa6ddc09c4e7fe134d345af1c0374` |
| `yolov5l.ModelGraph.bin` | 1,656 | `edbfb68d1bd97b89d31579897481c7a74156fbc20f31fe2c1615c433199529f3` |
| `yolov5l.ModelGraph.bin.txt` | 29,766 | `ea04659e451f82fd726411e0fe06fb74aaeebcdd8fc9005b146657ba135e72ae` |
| `yolov5l.meta` | 14,141 | `4d09d4ceef28b9856a7f93e87f0efc9935d5d475f1d627665a484687ae2532fa` |
| `yolov5l.sdag.bin` | 148,224 | `94bc1ae02cff8cc1ab77a6e1dbf5de5cf76fc15c31a4a3247b5a97df7b49755c` |

## Reproduce

On the board, from the repository root:

```bash
sh tools/verify.sh --chip c1200 yolov5l
sh tools/benchmark.sh yolov5l --chip c1200
```
