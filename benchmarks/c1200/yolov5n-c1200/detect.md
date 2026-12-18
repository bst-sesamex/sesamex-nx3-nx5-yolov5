# YOLOv5 · `yolov5n-c1200`

Object detection · NX-5 (C1200) · BSTNNX `8.3.1-de1720ad` · model `yolov5n`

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
| Latency (median) | **9.844 ms** (rounds: 9.844, 9.857, 9.841 ms, 50 inferences per round) |
| Equivalent rate | **101.58 FPS** |
| Probe latency | 9.822 ms |
| NPU memory | 43.1 MiB (weights 1.8 MiB, internal 38.0 MiB, I/O 3.2 MiB) |
| Stability | 496 inferences in 5.00 s, 0 failures |
| Model UID | `0x44d69981` |

Equivalent FPS uses the unrounded package latency. A split-model estimate sums the displayed per-package latencies once each, excluding inter-stage work and repeated calls. Stability counts use a separate wall-clock interval. This timing test does not validate output accuracy.

## Inputs and outputs

| Tensor | Shape | Type | Format | Layout |
|-|-|-|-|-|
| input `images` | 1x3x640x640 | UINT8 | RGB888P | WHD |
| outputs | 3 tensors | | | |

## Package

Directory `model/c1200/yolov5n-c1200/`, compiled from [`conversion/configs/c1200/yolov5n-c1200/detect.yaml`](../../../conversion/configs/c1200/yolov5n-c1200/detect.yaml).

| File | Size (bytes) | SHA256 |
|-|-:|-|
| `weights.bin` | 1,909,376 | `646c30435b2923df8d6412f02c6ba38ce5211c1f276d6cc8125d18f474b61855` |
| `yolov5n.ModelGraph.bin` | 952 | `9c0fe565ee9837f7b837e0e08062dd78a083e0482a4aa00e74f8335422ab2e4e` |
| `yolov5n.ModelGraph.bin.txt` | 16,877 | `67b410c093f20101d38493cb99ee588393e48481de60d711eac4ca43cf351c55` |
| `yolov5n.meta` | 13,940 | `de7326b4e8361fb336ce37bd6d135e9c12cf49ab6ebb97cf6853538d8311eef2` |
| `yolov5n.sdag.bin` | 83,456 | `fe09c01b967a5be7ff07c619b0d5eff48198e89579896f1eb78f55478b6edff1` |

## Reproduce

On the board, from the repository root:

```bash
sh tools/verify.sh --chip c1200 yolov5n
sh tools/benchmark.sh yolov5n --chip c1200
```
