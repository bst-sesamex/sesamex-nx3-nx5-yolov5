# YOLOv5 · `yolov5s-c1200`

Object detection · NX-5 (C1200) · BSTNNX `8.3.1-de1720ad` · model `yolov5s`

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
| Latency (median) | **13.841 ms** (rounds: 13.842, 13.841, 13.838 ms, 50 inferences per round) |
| Equivalent rate | **72.25 FPS** |
| Probe latency | 13.796 ms |
| NPU memory | 72.6 MiB (weights 7.0 MiB, internal 62.4 MiB, I/O 3.2 MiB) |
| Stability | 356 inferences in 5.01 s, 0 failures |
| Model UID | `0x94fc2f91` |

Equivalent FPS uses the unrounded package latency. A split-model estimate sums the displayed per-package latencies once each, excluding inter-stage work and repeated calls. Stability counts use a separate wall-clock interval. This timing test does not validate output accuracy.

## Inputs and outputs

| Tensor | Shape | Type | Format | Layout |
|-|-|-|-|-|
| input `images` | 1x3x640x640 | UINT8 | RGB888P | WHD |
| outputs | 3 tensors | | | |

## Package

Directory `model/c1200/yolov5s-c1200/`, compiled from [`conversion/configs/c1200/yolov5s-c1200/detect.yaml`](../../../conversion/configs/c1200/yolov5s-c1200/detect.yaml).

| File | Size (bytes) | SHA256 |
|-|-:|-|
| `weights.bin` | 7,304,448 | `c9d6cbe1390e855eff78aae68e808e8850b5252e011ec1e8ba16d48f22d913c0` |
| `yolov5s.ModelGraph.bin` | 952 | `9c0fe565ee9837f7b837e0e08062dd78a083e0482a4aa00e74f8335422ab2e4e` |
| `yolov5s.ModelGraph.bin.txt` | 16,877 | `67b410c093f20101d38493cb99ee588393e48481de60d711eac4ca43cf351c55` |
| `yolov5s.meta` | 14,121 | `f9bb5c6a8283dfdc58cff93cad36ea002d9efe20a8f97e9d1ab1b0635688c066` |
| `yolov5s.sdag.bin` | 83,456 | `4ab9d50aa5d1ded062321cdfd9cab0a88605b86bf9e8ff2174e4201e2d6d57d0` |

## Reproduce

On the board, from the repository root:

```bash
sh tools/verify.sh --chip c1200 yolov5s
sh tools/benchmark.sh yolov5s --chip c1200
```
