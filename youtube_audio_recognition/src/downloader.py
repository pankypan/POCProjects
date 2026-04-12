"""YouTube audio downloader module."""

import logging
import re
from pathlib import Path
from typing import Optional

try:
    from yt_dlp import YoutubeDL
except ImportError:
    raise ImportError(
        "yt_dlp is not installed. "
        "Please run: pip install yt-dlp"
    )

from src.utils import validate_youtube_url, sanitize_filename

logger = logging.getLogger(__name__)


class YouTubeDownloader:
    """Download audio from YouTube videos."""

    def __init__(self, download_dir: Path = Path("./data/downloads")):
        """Initialize YouTube downloader.
        
        Args:
            download_dir: Directory to save downloaded audio files
        """
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Initialized downloader with download dir: {self.download_dir}")

    def extract_video_id(self, url: str) -> str:
        """Extract video ID from YouTube URL.
        
        Args:
            url: YouTube URL
            
        Returns:
            Video ID
            
        Raises:
            ValueError: If URL is invalid or video ID cannot be extracted
        """
        patterns = [
            r"(?:https?:\/\/)?(?:www\.)?youtube\.com\/watch\?v=([\w-]+)",
            r"(?:https?:\/\/)?(?:www\.)?youtu\.be\/([\w-]+)",
            r"(?:https?:\/\/)?(?:www\.)?youtube\.com\/embed\/([\w-]+)",
            r"(?:https?:\/\/)?(?:www\.)?youtube\.com\/v\/([\w-]+)",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        raise ValueError(f"Could not extract video ID from URL: {url}")

    def _get_ydl_opts(self, audio_ext: Optional[str] = None, output_template: Optional[str] = None) -> dict:
        """Get yt-dlp options with cookie support.
        
        Args:
            audio_ext: Audio format extension
            output_template: Output file template
            
        Returns:
            Dictionary of yt-dlp options
        """
        ydl_opts = {
            "quiet": False,
            "no_warnings": False,
            "nocheckcertificate": True,
            "ignoreerrors": False,
            "no_color": True,
            "extractor_args": {
                "youtube": {
                    "player_client": ["web", "ios", "mweb"],
                }
            },
        }
        
        if audio_ext and output_template:
            ydl_opts.update({
                "format": "bestaudio/best",
                "postprocessors": [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": audio_ext,
                        "preferredquality": "192",
                    }
                ],
                "outtmpl": output_template,
            })
        
        cookies_file = Path("cookies.txt")
        if cookies_file.exists():
            logger.info(f"Found cookies file: {cookies_file.absolute()}")
            ydl_opts["cookiefile"] = str(cookies_file.absolute())
        else:
            logger.info("No cookies.txt file found, trying to load from Chrome browser...")
            try:
                ydl_opts["cookiesfrombrowser"] = ("chrome",)
            except Exception as e:
                logger.warning(f"Could not configure browser cookies: {e}")
        
        return ydl_opts

    def download_audio(
        self,
        url: str,
        audio_format: str = "mp3",
    ) -> Path:
        """Download audio from YouTube video.
        
        Args:
            url: YouTube video URL
            audio_format: Audio format (mp3, wav, m4a, etc.)
            
        Returns:
            Path to downloaded audio file
            
        Raises:
            ValueError: If URL is invalid
            Exception: If download fails
        """
        if not validate_youtube_url(url):
            raise ValueError(f"Invalid YouTube URL: {url}")
        
        try:
            video_id = self.extract_video_id(url)
            logger.info(f"Extracted video ID: {video_id}")
        except ValueError as e:
            logger.error(f"Failed to extract video ID: {str(e)}")
            raise
        
        audio_ext = audio_format.lower().lstrip(".")
        output_template = str(self.download_dir / "%(title)s.%(ext)s")
        
        ydl_opts = self._get_ydl_opts(audio_ext, output_template)
        
        logger.info(f"Starting download from URL: {url}")
        logger.info(f"Audio format: {audio_format}")
        
        try:
            with YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                if info is None:
                    raise Exception("Failed to extract video info")
                
                filename = ydl.prepare_filename(info)
                audio_file = Path(filename).with_suffix(f".{audio_ext}")
                
                if audio_file.exists():
                    logger.info(f"Successfully downloaded audio: {audio_file}")
                    logger.info(f"File size: {audio_file.stat().st_size / (1024*1024):.2f} MB")
                    return audio_file
                else:
                    raise FileNotFoundError(f"Downloaded file not found: {audio_file}")
                    
        except Exception as e:
            logger.error(f"Download failed: {str(e)}")
            raise

    def get_video_info(self, url: str) -> dict:
        """Get metadata about a YouTube video.
        
        Args:
            url: YouTube video URL
            
        Returns:
            Dictionary with video metadata (title, duration, etc.)
            
        Raises:
            ValueError: If URL is invalid
        """
        if not validate_youtube_url(url):
            raise ValueError(f"Invalid YouTube URL: {url}")
        
        try:
            ydl_opts = self._get_ydl_opts()
            
            with YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                if info is None:
                    raise Exception("Failed to extract video info")
                
                return {
                    "title": info.get("title", "Unknown"),
                    "duration": info.get("duration", 0),
                    "video_id": info.get("id", ""),
                    "uploader": info.get("uploader", "Unknown"),
                    "upload_date": info.get("upload_date", ""),
                }
        except Exception as e:
            logger.error(f"Failed to get video info: {str(e)}")
            raise

    def cleanup_audio(self, audio_path: Path):
        """Remove downloaded audio file.
        
        Args:
            audio_path: Path to audio file to remove
        """
        try:
            if audio_path.exists():
                audio_path.unlink()
                logger.info(f"Removed audio file: {audio_path}")
        except Exception as e:
            logger.warning(f"Failed to remove audio file {audio_path}: {str(e)}")
