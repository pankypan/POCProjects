# POC Projects Repository

概念验证（Proof of Concept）项目集合，涵盖计算机视觉、深度学习、时间序列预测等领域的研究与实验。

## 📁 项目结构

```
POCProjects/
├── CV-ObjectDetection/        # 计算机视觉 - 目标检测
│   ├── Object_Detection_101_Summary.md
│   ├── R-CNN_中文总结.md
│   └── 1311.2524v5.pdf       # 相关论文
├── DL-TimeSeriesPredict/       # 深度学习 - 时间序列预测
└── youtube_audio_recognition/  # YouTube 音频识别与字幕处理
```

## 🔬 项目说明

### CV-ObjectDetection
目标检测领域的研究笔记和总结，包括：
- 目标检测基础概念与方法论
- R-CNN系列算法研究
- 相关学术论文研究

### DL-TimeSeriesPredict
深度学习在时间序列预测中的应用研究（项目在规划中）

### youtube_audio_recognition
YouTube 音频识别与字幕处理项目，包含：
- 下载 YouTube 视频音频并转录
- ASR 模型集成与字幕生成
- 音频识别结果与字幕格式化

## 🛠️ 开始使用

### 环境要求
- Python 3.8+
- [uv](https://github.com/astral-sh/uv) 包管理工具
- 相关的深度学习框架（PyTorch 等）

### 快速开始

#### 克隆仓库
```bash
git clone <repository-url>
cd POCProjects
```

#### 安装依赖（以 CV-ObjectDetection 为例）
```bash
cd CV-ObjectDetection
uv venv                    # 创建虚拟环境
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate  # Windows
uv sync                    # 安装依赖
```

#### 安装开发依赖
```bash
uv sync --extra dev        # 包含 Jupyter、测试工具等
```

### 项目依赖说明

- **CV-ObjectDetection**: PyTorch、OpenCV、图像处理库
- **DL-TimeSeriesPredict**: PyTorch、Pandas、统计分析库

每个项目都有独立的依赖配置（`pyproject.toml`），可根据需求灵活管理。

## 📝 许可证

此项目用于学习和研究目的。

## 📧 联系方式

如有问题或建议，欢迎提交 Issue 或 Pull Request。
