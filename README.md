# Ore Vision: 基于深度学习的矿石图像检测方法研究与应用

本仓库是毕业设计软件实现的 GitHub 整理版，重点保留可展示和可运行的部分：PyQt5/YOLO 检测软件源码、训练后的模型文件、演示素材、数据集索引和大文件清单。

## 项目成果

- 实现矿石图像检测软件，支持图像/视频输入、工业相机接入和检测结果展示。
- 基于 YOLO 系列模型完成矿石图像目标检测，并保留可用于推理展示的 PyTorch/ONNX 模型文件。
- 整理原始数据集和大文件索引，便于后续通过 Release、网盘或 Git LFS 单独管理。

## 目录结构

```text
.
├── src/AI矿石分选pyqt5/      # 软件源码：PyQt5 界面、YOLO 检测、相机 SDK 接入、Web 展示资源
├── models/                  # 精简保留的模型文件和模型清单
├── assets/demo/             # 演示图片与短视频素材
├── data/                    # 原始数据集索引，不直接提交多 GB 数据集
└── archive/                 # 原始大文件清单
```

## 软件运行

建议使用 Python 3.10，并创建独立虚拟环境。

```bash
cd src/AI矿石分选pyqt5
pip install -r requirements.txt
python main.py
```

如果需要运行基于 `ultralytics` 的 YOLOv8 推理界面，可能还需要安装：

```bash
pip install ultralytics PyQt5 flask gevent pyserial
```

## 模型文件

整理版保留了较小且能体现软件实现的模型文件：

- `models/best.pt`
- `models/best.onnx`
- `models/best.transd.onnx`

原目录中其他模型、数据集和 SDK 安装包见：

- `models/model-files.csv`
- `data/dataset-source-index.csv`
- `archive/large-files.csv`

## 上传策略

不建议把多 GB 数据集、SDK 安装包、构建产物和压缩包直接提交到普通 GitHub 仓库。普通仓库更适合保存源码、配置、说明文档、小型演示素材和必要的小模型文件。

建议处理方式：

- 数据集：放网盘、对象存储、Kaggle/Hugging Face Dataset 或 GitHub Release，并在 README 中提供下载说明。
- SDK 安装包：不要上传；在 README 中写官网下载地址和安装版本。
- 构建产物：不要上传；保留源码和构建说明，必要时用 GitHub Release 发布可执行文件。
- 压缩包：不要上传重复归档；解压后只保留有效源码/文档/素材。
