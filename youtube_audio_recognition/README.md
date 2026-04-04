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

## Usage

After installing the package, you can generate subtitles from a YouTube video with the command-line tool:

```bash
youtube-audio-recognition \
  --url "https://www.youtube.com/watch?v=dQw4w9WgXcQ" \
  --language en \
  --output ./output
```

Optional flags:

- `--keep-audio`: keep the downloaded audio file after subtitle generation
- `--model-size [tiny|base|small|medium|large]`: Whisper model size
- `--device [cpu|cuda]`: device for ASR inference
- `--log-level [DEBUG|INFO|WARNING|ERROR|CRITICAL]`: logging verbosity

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

