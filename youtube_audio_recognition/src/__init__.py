"""YouTube Audio Recognition - Extract audio from YouTube, generate subtitles using ASR."""

__version__ = "0.1.0"
__author__ = "POC Developer"

from config import Config
from downloader import YouTubeDownloader
from subtitle import SubtitleGenerator

__all__ = [
    "Config",
    "YouTubeDownloader",
    "SubtitleGenerator",
]
