[English](./README.md) | 简体中文

# YOLOv5 评测说明

本文说明本仓库性能与精度数据的测试方法。

## 准备

- 板卡：NX-3000-D008-M 或 NX-5000-D016-M，已安装 libbsnnrt `0.13.0` 与 PyBSNN。
- `model/<芯片>/` 下的模型包已通过 `sh tools/verify.sh --chip <芯片>` 校验。

## NPU 推理基准

2026-12-18 · libbsnnrt 0.13.0 · 固件 master-v8.0.0 · 自动选核。

| 板卡 | 系统 | 内核 | bstnpu 驱动 |
|---|---|---|---|
| NX-3000-D008-M | 2.1.0_20261117-001338_371859 | 5.10.59+2.0.0-rt52 | 0.1.5 |
| NX-5000-D016-M | V2.1.1_20261210-224245_391612 | 6.1.64-rt17 | 0.2.3 |

每个模型包使用随机输入，batch 为 1。首次预热后，在板端用单调时钟仅测量 `bsnn_run` 和 `bsnn_wait`，不计输入复制、显式内存同步及 CPU 前后处理。每轮执行 N 次并计算平均时延，取 3 轮平均时延的中位数。折算 FPS 为 1000 除以时延（毫秒）。

先独立探测两次调用的平均时延。低于 15 ms、15 至不足 80 ms、80 至不足 300 ms、300 ms 及以上分别使用 50、20、8、3 次。单包折算速率由工具使用未舍入时延计算。多包使用各段报告中的毫秒值相加。稳定性测试另行连续运行至少 5 秒，按执行状态统计调用次数。数字链接指向逐包报告。本次测试不验证精度。

| 模型 | 包数 | NX-3000-D008-M (ms / FPS) | NX-5000-D016-M (ms / FPS) |
|---|---:|---:|---:|
| `yolov5n` | 1 | 22.174 / 45.10 ([1](../benchmarks/a1000/yolov5n-a1000/detect.md)) | 9.844 / 101.58 ([1](../benchmarks/c1200/yolov5n-c1200/detect.md)) |
| `yolov5s` | 1 | 27.141 / 36.84 ([1](../benchmarks/a1000/yolov5s-a1000/detect.md)) | 13.841 / 72.25 ([1](../benchmarks/c1200/yolov5s-c1200/detect.md)) |
| `yolov5m` | 1 | 11.449 / 87.35 ([1](../benchmarks/a1000/yolov5m-a1000/detect.md)) | 6.871 / 145.54 ([1](../benchmarks/c1200/yolov5m-c1200/detect.md)) |
| `yolov5l` | 1 | 62.281 / 16.06 ([1](../benchmarks/a1000/yolov5l-a1000/detect.md)) | 36.789 / 27.18 ([1](../benchmarks/c1200/yolov5l-c1200/detect.md)) |

### 复测步骤

在目标板安装 g++（C++17）、libbsnnrt 和 libbsrpc 开发文件。从仓库根目录在 Bash 中执行，按板卡选择一个平台。

```bash
CHIP=c1200  # NX-5000-D016-M: c1200, NX-3000-D008-M: a1000
sh tools/bench/build.sh
sh tools/verify.sh --chip "$CHIP" yolov5n
sh tools/benchmark.sh yolov5n --chip "$CHIP"
```

## 精度

| 模型 | 评测集 | 指标 | FP32（ONNX Runtime） | NX-3000-D008-M (INT8) | NX-5000-D016-M (INT8) |
|-|-|-|-:|-:|-:|
| `yolov5n` | COCO val2017 (5000 images) | box mAP50-95 / mAP50 (%) | 27.65 / 45.41 | - | 20.54 / 35.45 |
| `yolov5s` | COCO val2017 (5000 images) | box mAP50-95 / mAP50 (%) | 37.09 / 56.48 | - | 29.71 / 47.47 |
| `yolov5m` | COCO val2017 (5000 images) | box mAP50-95 / mAP50 (%) | 42.79 / 61.84 | - | 35.72 / 54.57 |
| `yolov5l` | COCO val2017 (5000 images) | box mAP50-95 / mAP50 (%) | 48.47 / 66.77 | - | 40.05 / 59.70 |

从仓库根目录查看评测参数。请按脚本说明准备独立评测数据，浮点参考与计分在主机执行，PyBSNN 推理在板端执行。

```bash
python3 evaluator/eval_coco.py --help
```
