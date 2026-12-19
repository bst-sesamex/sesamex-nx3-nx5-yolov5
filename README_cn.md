[English](./README.md) | 简体中文

# YOLOv5

适用平台为 **NX-3000-D008-M** 和 **NX-5000-D016-M**。

Ultralytics YOLOv5 目标检测模型系列（`yolov5n`、`yolov5s`、`yolov5m` BST ReLU 版、`yolov5l`，640x640 RGB 输入）。模型由 BSTNNX 8.3.1 为这两个平台编译。本仓库提供编译后的模型包、Python 与 C++ 示例、转换配置和测试报告。

## 概述

- **任务**：目标检测
- **论文 / 参考**：https://github.com/ultralytics/yolov5
- **上游实现**：[ultralytics/yolov5](https://github.com/ultralytics/yolov5)
- **工具链**：BSTNNX 8.3.1 (`8.3.1-de1720ad`)
- **板端运行时**：libbsnnrt 0.13.0

训练代码不包含在本仓库中。

### 部署说明

- 输入：640x640 RGB letterbox（灰边 114），平面 uint8（RGB888P WHD）；归一化由 NPU 输入级完成。
- `yolov5m` 为 BST ReLU 重训版权重（`yolov5m_bst.onnx`），`yolov5n`/`s`/`l` 为官方 Ultralytics v7.0 SiLU 权重。
- 输出：3 路检测头（stride 8/16/32）；sigmoid、anchor 解码与 NMS 在 CPU 上完成。

## 支持的模型

| 模型 | 任务 | 输入 | 段数 | NX-3000-D008-M (FPS) | NX-5000-D016-M (FPS) |
|-|-|-|-:|-:|-:|
| `yolov5n` | 目标检测 | 1x3x640x640 | 1 | [45.10](benchmarks/a1000/yolov5n-a1000/detect.md) | [101.58](benchmarks/c1200/yolov5n-c1200/detect.md) |
| `yolov5s` | 目标检测 | 1x3x640x640 | 1 | [36.84](benchmarks/a1000/yolov5s-a1000/detect.md) | [72.25](benchmarks/c1200/yolov5s-c1200/detect.md) |
| `yolov5m` | 目标检测 | 1x3x640x640 | 1 | [87.35](benchmarks/a1000/yolov5m-a1000/detect.md) | [145.54](benchmarks/c1200/yolov5m-c1200/detect.md) |
| `yolov5l` | 目标检测 | 1x3x640x640 | 1 | [16.06](benchmarks/a1000/yolov5l-a1000/detect.md) | [27.18](benchmarks/c1200/yolov5l-c1200/detect.md) |

每个模型包使用随机输入，batch 为 1。首次预热后，在板端用单调时钟仅测量 `bsnn_run` 和 `bsnn_wait`，不计输入复制、显式内存同步及 CPU 前后处理。每轮执行 N 次并计算平均时延，取 3 轮平均时延的中位数。折算 FPS 为 1000 除以时延（毫秒）。单包速率采用工具未舍入的时延换算，分段合计采用报告中各段的毫秒值。稳定性测试独立计数。 [测试方法](./evaluator/README_cn.md)

## 精度

| 模型 | 评测集 | 指标 | FP32（ONNX Runtime） | NX-3000-D008-M (INT8) | NX-5000-D016-M (INT8) |
|-|-|-|-:|-:|-:|
| `yolov5n` | COCO val2017 (5000 images) | box mAP50-95 / mAP50 (%) | 27.65 / 45.41 | - | 20.54 / 35.45 |
| `yolov5s` | COCO val2017 (5000 images) | box mAP50-95 / mAP50 (%) | 37.09 / 56.48 | - | 29.71 / 47.47 |
| `yolov5m` | COCO val2017 (5000 images) | box mAP50-95 / mAP50 (%) | 42.79 / 61.84 | - | 35.72 / 54.57 |
| `yolov5l` | COCO val2017 (5000 images) | box mAP50-95 / mAP50 (%) | 48.47 / 66.77 | - | 40.05 / 59.70 |

评测方法见 [evaluator/README_cn.md](./evaluator/README_cn.md)。

## 模型包

| 平台 | 模型 | 包目录（按执行顺序） | 大小 | 编译配置 | 测试报告 |
|-|-|-|-:|-|-|
| NX-3000-D008-M | `yolov5n` | `yolov5n-a1000` | 2.1 MiB | [1](conversion/configs/a1000/yolov5n-a1000/detect.yaml) | [1](benchmarks/a1000/yolov5n-a1000/detect.md) |
| NX-5000-D016-M | `yolov5n` | `yolov5n-c1200` | 1.9 MiB | [1](conversion/configs/c1200/yolov5n-c1200/detect.yaml) | [1](benchmarks/c1200/yolov5n-c1200/detect.md) |
| NX-3000-D008-M | `yolov5s` | `yolov5s-a1000` | 7.2 MiB | [1](conversion/configs/a1000/yolov5s-a1000/detect.yaml) | [1](benchmarks/a1000/yolov5s-a1000/detect.md) |
| NX-5000-D016-M | `yolov5s` | `yolov5s-c1200` | 7.1 MiB | [1](conversion/configs/c1200/yolov5s-c1200/detect.yaml) | [1](benchmarks/c1200/yolov5s-c1200/detect.md) |
| NX-3000-D008-M | `yolov5m` | `yolov5m-a1000` | 20.4 MiB | [1](conversion/configs/a1000/yolov5m-a1000/detect.yaml) | [1](benchmarks/a1000/yolov5m-a1000/detect.md) |
| NX-5000-D016-M | `yolov5m` | `yolov5m-c1200` | 20.3 MiB | [1](conversion/configs/c1200/yolov5m-c1200/detect.yaml) | [1](benchmarks/c1200/yolov5m-c1200/detect.md) |
| NX-3000-D008-M | `yolov5l` | `yolov5l-a1000` | 44.9 MiB | [1](conversion/configs/a1000/yolov5l-a1000/detect.yaml) | [1](benchmarks/a1000/yolov5l-a1000/detect.md) |
| NX-5000-D016-M | `yolov5l` | `yolov5l-c1200` | 44.8 MiB | [1](conversion/configs/c1200/yolov5l-c1200/detect.yaml) | [1](benchmarks/c1200/yolov5l-c1200/detect.md) |

模型包在本仓库 `model/<芯片>/<包目录>/` 下，克隆后可直接在板端使用。执行 `sh tools/verify.sh --chip <芯片> <模型>` 按 `manifest.yaml` 校验每个文件的 SHA256。

## 目录结构

```text
.
├── README.md / README_cn.md
├── LICENSE                                # MIT 许可
├── manifest.yaml                          # 模型索引与逐文件 SHA256
├── model/<chip>/<package>/                # 编译后的模型包
├── conversion/                            # 浮点资产与编译配置
├── benchmarks/<chip>/<package>/<task>.md  # 逐包测试报告
├── runtime/{common,cpp*,python}/          # Python 与 C++ 示例、公共头文件
├── evaluator/                             # 性能与精度评测说明
├── test_data/                             # 示例输入与参考输出
└── tools/                                 # zoo.py、校验 / 运行 / 测速脚本、bsnn_bench
```

## 快速开始

板端需要：libbsnnrt 0.13.0 与 PyBSNN，Python 3 及 numpy、opencv-python、PyYAML，C++ 示例需要 g++ / CMake。

在板端执行 `python3 -c "import pybsnn"` 检查依赖。若未安装，请从目标板系统镜像配套的 SDK 发布包获取匹配 Python ABI 和 libbsnnrt 的 wheel，复制到板端后执行以下命令。仓库不含 wheel。

```bash
read -r -p "PyBSNN wheel path: " PYBSNN_WHEEL
sh tools/install_pybsnn.sh "$PYBSNN_WHEEL"
```

```bash
# 板端，在仓库根目录执行（在 NX-3000-D008-M 平台上使用 --chip a1000）
python3 tools/zoo.py list
sh tools/verify.sh --chip c1200 yolov5s
sh tools/run.sh yolov5s --chip c1200
sh tools/benchmark.sh yolov5s --chip c1200

# Python 示例（PyBSNN）
(cd runtime/python && python3 pybsnn_demo.py)

# C++ 示例（板端原生编译）
sh tools/build.sh
(cd runtime/cpp && bash run_demo.sh)
```

自行编译模型请参考 [conversion/README_cn.md](./conversion/README_cn.md)。

## 许可

本仓库中的代码与文档遵循 MIT 许可，见 [LICENSE](./LICENSE)。

模型衍生自以下第三方项目与数据集，使用和分发编译后的模型同样须遵守其对应许可：

| 组件 | 来源 | 许可 |
|-|-|-|
| Model code and weights | [ultralytics/yolov5](https://github.com/ultralytics/yolov5) | GPL-3.0 |
| Training data | [COCO 2017](https://cocodataset.org/) | CC BY 4.0 |
