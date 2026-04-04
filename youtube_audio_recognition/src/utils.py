"""Utility functions for YouTube Audio Recognition."""

import logging
import re
from pathlib import Path
from typing import Optional


def setup_logging(level: str = "INFO") -> logging.Logger:
    """Set up logging configuration.
    
    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        
    Returns:
        Configured logger instance
    """
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    return logging.getLogger("youtube_audio_recognition")


def validate_youtube_url(url: str) -> bool:
    """Validate if the provided URL is a valid YouTube URL.
    
    Args:
        url: URL to validate
        
    Returns:
        True if valid YouTube URL, False otherwise
    """
    # Common YouTube URL patterns
    patterns = [
        r"(?:https?:\/\/)?(?:www\.)?youtube\.com\/watch\?v=[\w-]+",
        r"(?:https?:\/\/)?(?:www\.)?youtu\.be\/[\w-]+",
        r"(?:https?:\/\/)?(?:www\.)?youtube\.com\/embed\/[\w-]+",
        r"(?:https?:\/\/)?(?:www\.)?youtube\.com\/v\/[\w-]+",
    ]
    
    for pattern in patterns:
        if re.match(pattern, url):
            return True
    return False


def format_timestamp(seconds: float) -> str:
    """Convert seconds to SRT timestamp format (HH:MM:SS,mmm).
    
    Args:
        seconds: Time in seconds
        
    Returns:
        Formatted timestamp string
    """
    total_millis = int(round(seconds * 1000))
    hours = total_millis // 3_600_000
    minutes = (total_millis % 3_600_000) // 60_000
    secs = (total_millis % 60_000) // 1000
    millis = total_millis % 1000
    
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def sanitize_filename(filename: str) -> str:
    """Remove or replace invalid filename characters.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    # Remove invalid characters
    invalid_chars = r'[<>:"/\\|?*\x00-\x1f]'
    sanitized = re.sub(invalid_chars, "_", filename)
    
    # Remove leading/trailing spaces and dots
    sanitized = sanitized.strip(". ")
    
    # Limit length
    max_length = 200
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length].rstrip()
    
    return sanitized


def get_unique_filepath(filepath: Path) -> Path:
    """Get a unique filepath by appending a number if file already exists.
    
    Args:
        filepath: Original filepath
        
    Returns:
        Unique filepath
    """
    if not filepath.exists():
        return filepath
    
    counter = 1
    stem = filepath.stem
    suffix = filepath.suffix
    parent = filepath.parent
    
    while True:
        new_path = parent / f"{stem}_{counter}{suffix}"
        if not new_path.exists():
            return new_path
        counter += 1


def clean_text(text: str) -> str:
    """Clean and normalize text from ASR output.
    
    Args:
        text: Raw text from ASR
        
    Returns:
        Cleaned text
    """
    # Remove extra whitespace
    text = " ".join(text.split())
    
    # Remove control characters
    text = "".join(ch for ch in text if ord(ch) >= 32 or ch in "\n\t")
    
    return text.strip()


def split_long_text(text: str, max_chars: int = 45) -> list[str]:
    """Split long text into multiple lines for subtitle display.
    
    Args:
        text: Text to split
        max_chars: Maximum characters per line
        
    Returns:
        List of text lines
    """
    if len(text) <= max_chars:
        return [text]
    
    words = text.split()
    lines = []
    current_line = []
    current_length = 0
    
    for word in words:
        word_length = len(word)
        
        if current_length + word_length + len(current_line) <= max_chars:
            current_line.append(word)
            current_length += word_length
        else:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]
            current_length = word_length
    
    if current_line:
        lines.append(" ".join(current_line))
    
    return lines
