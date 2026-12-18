# YOLOv5 · `yolov5m-a1000`

Object detection · NX-3 (A1000) · BSTNNX `8.3.1-de1720ad` · model `yolov5m`

## Test environment

| Item | Value |
|---|---|
| Board | Kalos · NX-3 (A1000) |
| System | BST OS `2.1.0_20261117-001338_371859`, kernel `5.10.59+2.0.0-rt52` |
| Runtime | libbsnnrt `0.13.0`, bstnpu `0.1.5`, firmware `master-v8.0.0`, auto engine |
| Tool | `tools/bench/bsnn_bench` (native C++17 build) |
| Method | Random input, batch 1. One untimed warm-up. Each of three rounds averages N synchronous `bsnn_run` + `bsnn_wait` calls. Report the median of the round means. Exclude input copies, explicit memory synchronization, CPU preprocessing and postprocessing. |
| Round length | A separate probe selects 50, 20, 8 or 3 calls per round at thresholds of 15, 80 and 300 ms. |
| Stability | Separate back-to-back run for at least 5 seconds after timing. |
| Date | 2026-12-18 |

## Results

| Item | Value |
|---|---|
| Timing status | Completed |
| Latency (median) | **11.449 ms** (rounds: 11.449, 11.448, 11.454 ms, 50 inferences per round) |
| Equivalent rate | **87.35 FPS** |
| Probe latency | 11.458 ms |
| NPU memory | 38.8 MiB (weights 20.3 MiB, internal 15.2 MiB, I/O 3.2 MiB) |
| Stability | 423 inferences in 5.00 s, 0 failures |
| Model UID | `0x8e128bf1` |

Equivalent FPS uses the unrounded package latency. A split-model estimate sums the displayed per-package latencies once each, excluding inter-stage work and repeated calls. Stability counts use a separate wall-clock interval. This timing test does not validate output accuracy.

## Inputs and outputs

| Tensor | Shape | Type | Format | Layout |
|-|-|-|-|-|
| input `images` | 1x3x640x640 | UINT8 | RGB888P | WHD |
| outputs | 3 tensors | | | |

## Package

Directory `model/a1000/yolov5m-a1000/`, compiled from [`conversion/configs/a1000/yolov5m-a1000/detect.yaml`](../../../conversion/configs/a1000/yolov5m-a1000/detect.yaml).

| File | Size (bytes) | SHA256 |
|-|-:|-|
| `weights.bin` | 21,319,296 | `51bb6999574cc5596b478ecdd289f852f6ca42302a3af4e4a13beb68d3cca310` |
| `yolov5m.ModelGraph.bin` | 72 | `482dcff259a53f99946de2242ea5a1c8b1a0f51d18b249dfbe6ed7378cd3034f` |
| `yolov5m.ModelGraph.bin.txt` | 1,048 | `b8dc809ca963b4a3227d9d50ffde828f12dca95290ffdb62fea32fee7ecf2959` |
| `yolov5m.meta` | 14,492 | `7602c805b658fee23d015c9a018684f15b2ab71f6dcfd6f1af8f86bdae99f27e` |
| `yolov5m.sdag.bin` | 14,848 | `568d9bbe20aa1cf0a5ec8fc720c572afefe5cb6d1217a7229a4b725aa3c12ebf` |

## Reproduce

On the board, from the repository root:

```bash
sh tools/verify.sh --chip a1000 yolov5m
sh tools/benchmark.sh yolov5m --chip a1000
```
