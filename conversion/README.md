English | [简体中文](./README_cn.md)

# YOLOv5 Model Conversion

The packages under `model/` are compiled from the configs under `configs/` with BSTNNX 8.3.1 (`bstnnx_run`, compiler `8.3.1-de1720ad`). Training code is not part of this repository.

## Steps

1. **Float ONNX**: Float ONNX models used by the published packages are placed under `assets/` and referenced by `model_path` in each config.
2. **Calibration data**: Calibration datasets are not bundled; prepare the folder referenced by `input_data_set_path` in the target YAML.
3. **Compile**　Run the following commands from the repository root on a host with BSTNNX 8.3.1.

```bash
cd conversion
bstnnx_run --config configs/c1200/yolov5l-c1200/detect.yaml
```

4. **Verify the output**　Test the new package in a separate directory. Keep the distributed files and checksums intact. When publishing a new version, update the packages, configs, checksum records and test reports together.

## Compile configs

| Chip | Package | Config | Float model (`model_path`) | Included | Calibration input |
|-|-|-|-|-|-|
| A1000 | `yolov5n-a1000` | [configs/a1000/yolov5n-a1000/detect.yaml](configs/a1000/yolov5n-a1000/detect.yaml) | `./assets/yolov5n/yolov5n.onnx` | Yes | `./calibration_images/yolov5n` |
| C1200 | `yolov5n-c1200` | [configs/c1200/yolov5n-c1200/detect.yaml](configs/c1200/yolov5n-c1200/detect.yaml) | `./assets/yolov5n/yolov5n.onnx` | Yes | `./calibration_images/yolov5n` |
| A1000 | `yolov5s-a1000` | [configs/a1000/yolov5s-a1000/detect.yaml](configs/a1000/yolov5s-a1000/detect.yaml) | `./assets/yolov5s/yolov5s.onnx` | Yes | `./calibration_images/yolov5s` |
| C1200 | `yolov5s-c1200` | [configs/c1200/yolov5s-c1200/detect.yaml](configs/c1200/yolov5s-c1200/detect.yaml) | `./assets/yolov5s/yolov5s.onnx` | Yes | `./calibration_images/yolov5s` |
| A1000 | `yolov5m-a1000` | [configs/a1000/yolov5m-a1000/detect.yaml](configs/a1000/yolov5m-a1000/detect.yaml) | `./assets/yolov5m/yolov5m_bst.onnx` | Yes | `./calibration_images/yolov5m` |
| C1200 | `yolov5m-c1200` | [configs/c1200/yolov5m-c1200/detect.yaml](configs/c1200/yolov5m-c1200/detect.yaml) | `./assets/yolov5m/yolov5m_bst.onnx` | Yes | `./calibration_images/yolov5m` |
| A1000 | `yolov5l-a1000` | [configs/a1000/yolov5l-a1000/detect.yaml](configs/a1000/yolov5l-a1000/detect.yaml) | `./assets/yolov5l/yolov5l.onnx` | Yes | `./calibration_images/yolov5l` |
| C1200 | `yolov5l-c1200` | [configs/c1200/yolov5l-c1200/detect.yaml](configs/c1200/yolov5l-c1200/detect.yaml) | `./assets/yolov5l/yolov5l.onnx` | Yes | `./calibration_images/yolov5l` |
