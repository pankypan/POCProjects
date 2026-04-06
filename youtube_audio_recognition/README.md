# YouTube Audio Recognition

Download YouTube videos, extract audio, and generate subtitles using local ASR models (Whisper).

## Features

- 🎥 Download audio from YouTube videos
- 🎙️ Automatic speech recognition using local Whisper model
- 📝 Generate SRT subtitle files
- 🔌 Pluggable ASR model architecture (support for custom ASR implementations)
- 🚀 Command-line interface for easy usage

## Requirements

- Python ≥3.12
- FFmpeg (required by yt-dlp for audio extraction)

## Installation

### From source

This project uses `uv` to manage the virtual environment and dependencies.

```bash
# Clone or navigate to the project directory
cd youtube_audio_recognition

# Install dependencies and create/manage the .venv environment
uv sync
```

If the environment is already created, activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### FFmpeg Installation

#### Windows
```bash
# Using chocolatey
choco install ffmpeg

# Or manually download from https://ffmpeg.org/download.html
```

#### macOS
```bash
brew install ffmpeg
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get install ffmpeg
```

## GPU Setup (Optional)

By default, the tool will automatically detect and use NVIDIA GPU if available. To use GPU acceleration with Whisper:

### Prerequisites
- NVIDIA GPU (e.g., RTX 3060, 3070, etc.)
- NVIDIA CUDA Toolkit 12.1 or compatible version

### Install GPU-accelerated PyTorch

The base installation uses CPU-optimized PyTorch. To install CUDA-enabled PyTorch for GPU inference:

#### Option 1: Using uv (Recommended)
```powershell
# After activating the virtual environment
uv pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

#### Option 2: Using pip
```powershell
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

#### Option 3: Using conda
```bash
conda install pytorch torchvision torchaudio pytorch-cuda=12.1 -c pytorch -c nvidia
```

### Verify GPU is Available

**On Windows (PowerShell):**
```powershell
python -c "import torch; print('GPU Available:', torch.cuda.is_available()); print('Device:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU')"
```

**On macOS/Linux (Bash):**
```bash
python -c "import torch; print(f'GPU Available: {torch.cuda.is_available()}'); print(f'Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"CPU\"}')"
```

**Expected output (if GPU is available):**
```
GPU Available: True
Device: NVIDIA GeForce RTX 3060
```

## Usage

After installing the package, you can generate subtitles from a YouTube video with the command-line tool:

### Basic Usage (Auto-detects GPU if available)
```bash
youtube-audio-recognition --url "https://www.youtube.com/watch?v=dQw4w9WgXcQ" --language en --output ./output
```

### Advanced Usage with GPU
```bash
# Using GPU (recommended if available)
youtube-audio-recognition \
  --url "https://www.youtube.com/watch?v=dQw4w9WgXcQ" \
  --language en \
  --output ./output \
  --device auto \
  --model-size base

# Force CPU usage
youtube-audio-recognition \
  --url "https://www.youtube.com/watch?v=dQw4w9WgXcQ" \
  --device cpu

# Force GPU usage
youtube-audio-recognition \
  --url "https://www.youtube.com/watch?v=dQw4w9WgXcQ" \
  --device cuda
```

## 浏览器界面（直接运行）

项目已新增本地浏览器界面，可直接点击运行识别流程，不必手动在终端输入命令。

1. 启动本地界面：
   - 双击 `run_ui.bat`
   - 或者在项目目录下执行：
     ```powershell
     python -m src.webui
     ```
2. 浏览器会自动打开 `http://127.0.0.1:7860/`。
3. 填写 YouTube 视频 URL、语言、模型大小、设备和输出目录。
4. 点击“直接运行识别”，等待任务完成。

> 如果需要，也可以点击“生成终端命令”，将命令复制到终端中执行。

### Available Options

- `--url`: YouTube video URL (required)
- `--language`: Language code (en, zh, es, fr, etc.). Default: `en`
- `--output`: Output directory for subtitle files. Default: `./output`
- `--model-size`: Whisper model size

## 浏览器界面

项目根目录已提供一个静态 HTML 界面：`youtube_audio_recognition_ui.html`。

1. 在浏览器中打开该文件。
2. 填写 YouTube 视频 URL、语言、输出目录、模型大小和设备选项。
3. 点击“生成终端命令”，复制命令到已激活项目虚拟环境的终端中执行。

此界面适合快速在浏览器中构建命令行参数，保持界面简洁、直观。  - `tiny`: Fastest, least accurate (~39M parameters)
  - `base`: Good balance (74M parameters, default)
  - `small`: More accurate (244M parameters)
  - `medium`: High accuracy, slower (769M parameters)
  - `large`: Highest accuracy, slowest (1.5B parameters)
- `--device`: Device for inference. Default: `auto` (auto-detects GPU if available)
  - `auto`: Automatically use GPU if available, otherwise CPU
  - `cpu`: Force CPU inference
  - `cuda`: Force GPU inference (requires NVIDIA GPU)
- `--keep-audio`: Keep the downloaded audio file after subtitle generation. Default: disabled
- `--log-level`: Logging verbosity (DEBUG|INFO|WARNING|ERROR|CRITICAL). Default: `INFO`

### Performance Tips

**With GPU (RTX 3060+):**
- Use `--model-size large` or `--model-size medium` for best accuracy
- Processing speed: ~3-5x faster than CPU

**With CPU:**
- Use `--model-size tiny` or `--model-size base` for reasonable speed
- Processing time varies based on audio duration and CPU

## Testing

Run tests inside the `uv`-managed environment:

```bash
uv run pytest -q
```

If the `.venv` environment is already activated, use:

```bash
.venv\Scripts\python.exe -m pytest -q
```

If you need to install or refresh dependencies first, run:

```bash
uv sync
```

