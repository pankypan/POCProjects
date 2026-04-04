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

```bash
# Clone or navigate to the project directory
cd youtube-audio-recognition

# Install in development mode
pip install -e .

# (Optional) Install development dependencies
pip install -e ".[dev]"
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

