"""YouTube Audio Recognition - Extract audio from YouTube, generate subtitles using ASR."""

__version__ = "0.1.0"
__author__ = "POC Developer"

from src.config import Config
from src.downloader import YouTubeDownloader
from src.subtitle import SubtitleGenerator

__all__ = [
    "Config",
    "YouTubeDownloader",
    "SubtitleGenerator",
]
