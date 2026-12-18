# YOLOv5 · `yolov5l-a1000`

Object detection · NX-3 (A1000) · BSTNNX `8.3.1-de1720ad` · model `yolov5l`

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
| Latency (median) | **62.281 ms** (rounds: 62.281, 62.281, 62.283 ms, 20 inferences per round) |
| Equivalent rate | **16.06 FPS** |
| Probe latency | 62.288 ms |
| NPU memory | 247.0 MiB (weights 44.6 MiB, internal 199.2 MiB, I/O 3.2 MiB) |
| Stability | 80 inferences in 5.01 s, 0 failures |
| Model UID | `0x7124854d` |

Equivalent FPS uses the unrounded package latency. A split-model estimate sums the displayed per-package latencies once each, excluding inter-stage work and repeated calls. Stability counts use a separate wall-clock interval. This timing test does not validate output accuracy.

## Inputs and outputs

| Tensor | Shape | Type | Format | Layout |
|-|-|-|-|-|
| input `images` | 1x3x640x640 | UINT8 | RGB888P | WHD |
| outputs | 3 tensors | | | |

## Package

Directory `model/a1000/yolov5l-a1000/`, compiled from [`conversion/configs/a1000/yolov5l-a1000/detect.yaml`](../../../conversion/configs/a1000/yolov5l-a1000/detect.yaml).

| File | Size (bytes) | SHA256 |
|-|-:|-|
| `weights.bin` | 46,762,496 | `7545b7285477fd31acb7aa71d547a20ebd86ebe2e4f9e694e17dcc45cf461b90` |
| `yolov5l.ModelGraph.bin` | 1,656 | `edbfb68d1bd97b89d31579897481c7a74156fbc20f31fe2c1615c433199529f3` |
| `yolov5l.ModelGraph.bin.txt` | 29,766 | `ea04659e451f82fd726411e0fe06fb74aaeebcdd8fc9005b146657ba135e72ae` |
| `yolov5l.meta` | 14,144 | `7fcbd4b90cf9cf32a8a5db93c821fa6b8d259efe4056f757cdb047fc26117eb9` |
| `yolov5l.sdag.bin` | 288,000 | `be92c5e569bcd13c835051f02fd1d2d3fd0210c48dd18a3d4748799707e6a7d9` |

## Reproduce

On the board, from the repository root:

```bash
sh tools/verify.sh --chip a1000 yolov5l
sh tools/benchmark.sh yolov5l --chip a1000
```
