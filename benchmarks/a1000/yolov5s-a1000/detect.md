# YOLOv5 · `yolov5s-a1000`

Object detection · NX-3 (A1000) · BSTNNX `8.3.1-de1720ad` · model `yolov5s`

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
| Latency (median) | **27.141 ms** (rounds: 27.146, 27.141, 27.138 ms, 20 inferences per round) |
| Equivalent rate | **36.84 FPS** |
| Probe latency | 27.171 ms |
| NPU memory | 72.6 MiB (weights 7.0 MiB, internal 62.4 MiB, I/O 3.2 MiB) |
| Stability | 182 inferences in 5.02 s, 0 failures |
| Model UID | `0xc85d51d8` |

Equivalent FPS uses the unrounded package latency. A split-model estimate sums the displayed per-package latencies once each, excluding inter-stage work and repeated calls. Stability counts use a separate wall-clock interval. This timing test does not validate output accuracy.

## Inputs and outputs

| Tensor | Shape | Type | Format | Layout |
|-|-|-|-|-|
| input `images` | 1x3x640x640 | UINT8 | RGB888P | WHD |
| outputs | 3 tensors | | | |

## Package

Directory `model/a1000/yolov5s-a1000/`, compiled from [`conversion/configs/a1000/yolov5s-a1000/detect.yaml`](../../../conversion/configs/a1000/yolov5s-a1000/detect.yaml).

| File | Size (bytes) | SHA256 |
|-|-:|-|
| `weights.bin` | 7,304,448 | `dfe6db14826e2e2025a871598fa76915a5873a261548d8404a27ec3d9cc7c1b4` |
| `yolov5s.ModelGraph.bin` | 952 | `9c0fe565ee9837f7b837e0e08062dd78a083e0482a4aa00e74f8335422ab2e4e` |
| `yolov5s.ModelGraph.bin.txt` | 16,877 | `67b410c093f20101d38493cb99ee588393e48481de60d711eac4ca43cf351c55` |
| `yolov5s.meta` | 14,125 | `5e7a2d60db32f9c6cf99e0457aa864d4ec05da1c83cbbc7ce9b56b3a9eef91e8` |
| `yolov5s.sdag.bin` | 223,232 | `5d7ead4d9da99676ce022818e1a64d97e5d7261d924badc5ea77248f013dcf71` |

## Reproduce

On the board, from the repository root:

```bash
sh tools/verify.sh --chip a1000 yolov5s
sh tools/benchmark.sh yolov5s --chip a1000
```
