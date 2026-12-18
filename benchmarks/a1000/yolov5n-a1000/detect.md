# YOLOv5 · `yolov5n-a1000`

Object detection · NX-3 (A1000) · BSTNNX `8.3.1-de1720ad` · model `yolov5n`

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
| Latency (median) | **22.174 ms** (rounds: 22.171, 22.174, 22.276 ms, 20 inferences per round) |
| Equivalent rate | **45.10 FPS** |
| Probe latency | 22.209 ms |
| NPU memory | 35.3 MiB (weights 1.8 MiB, internal 30.2 MiB, I/O 3.2 MiB) |
| Stability | 222 inferences in 5.01 s, 0 failures |
| Model UID | `0x957337a8` |

Equivalent FPS uses the unrounded package latency. A split-model estimate sums the displayed per-package latencies once each, excluding inter-stage work and repeated calls. Stability counts use a separate wall-clock interval. This timing test does not validate output accuracy.

## Inputs and outputs

| Tensor | Shape | Type | Format | Layout |
|-|-|-|-|-|
| input `images` | 1x3x640x640 | UINT8 | RGB888P | WHD |
| outputs | 3 tensors | | | |

## Package

Directory `model/a1000/yolov5n-a1000/`, compiled from [`conversion/configs/a1000/yolov5n-a1000/detect.yaml`](../../../conversion/configs/a1000/yolov5n-a1000/detect.yaml).

| File | Size (bytes) | SHA256 |
|-|-:|-|
| `weights.bin` | 1,909,376 | `0b2ed50a96dc38916ffc6941b97727bd8e5713aeb296bcd3b2b0615b97e9a22c` |
| `yolov5n.ModelGraph.bin` | 952 | `9c0fe565ee9837f7b837e0e08062dd78a083e0482a4aa00e74f8335422ab2e4e` |
| `yolov5n.ModelGraph.bin.txt` | 16,877 | `67b410c093f20101d38493cb99ee588393e48481de60d711eac4ca43cf351c55` |
| `yolov5n.meta` | 13,944 | `0da3bcc5b9d82acd6a41574c2204294fd2ed7dd8142f1a170e74e779cc50cbee` |
| `yolov5n.sdag.bin` | 223,232 | `55a7b118caaa1d9a7d5407101b2e6eadc786c8cd16a25b5e5c21b29f3297d22b` |

## Reproduce

On the board, from the repository root:

```bash
sh tools/verify.sh --chip a1000 yolov5n
sh tools/benchmark.sh yolov5n --chip a1000
```
