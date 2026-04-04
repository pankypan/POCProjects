"""Tests for YouTube downloader."""

import pytest
from unittest.mock import patch, MagicMock
from pathlib import Path

from youtube_audio_recognition.downloader import YouTubeDownloader


class TestYouTubeDownloader:
    """Test YouTube downloader functionality."""

    @pytest.fixture
    def downloader(self):
        """Create a downloader instance."""
        import tempfile
        tmpdir = tempfile.mkdtemp()
        return YouTubeDownloader(download_dir=Path(tmpdir))

    def test_initialization(self, downloader):
        """Test downloader initialization."""
        assert downloader.download_dir.exists()

    def test_extract_video_id_standard_url(self, downloader):
        """Test extraction of video ID from standard YouTube URL."""
        url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        video_id = downloader.extract_video_id(url)
        assert video_id == "dQw4w9WgXcQ"

    def test_extract_video_id_short_url(self, downloader):
        """Test extraction of video ID from short YouTube URL."""
        url = "https://youtu.be/dQw4w9WgXcQ"
        video_id = downloader.extract_video_id(url)
        assert video_id == "dQw4w9WgXcQ"

    def test_extract_video_id_with_query_params(self, downloader):
        """Test extraction of video ID with query parameters."""
        url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=10s"
        video_id = downloader.extract_video_id(url)
        assert video_id == "dQw4w9WgXcQ"

    def test_extract_video_id_invalid_url(self, downloader):
        """Test extraction from invalid URL."""
        url = "https://www.google.com"
        with pytest.raises(ValueError):
            downloader.extract_video_id(url)

    def test_extract_video_id_empty_url(self, downloader):
        """Test extraction from empty URL."""
        with pytest.raises(ValueError):
            downloader.extract_video_id("")

    @patch("youtube_audio_recognition.downloader.YoutubeDL")
    def test_download_audio_success(self, mock_ydl_class, downloader):
        """Test successful audio download."""
        # Setup mock
        mock_ydl = MagicMock()
        mock_ydl_class.return_value.__enter__.return_value = mock_ydl
        
        # Mock the download result
        mock_ydl.extract_info.return_value = {
            "title": "Test Video",
            "ext": "mp3",
        }
        mock_ydl.prepare_filename.return_value = str(downloader.download_dir / "Test Video.mp3")
        
        # Create the mock file
        test_file = downloader.download_dir / "Test Video.mp3"
        test_file.touch()
        
        try:
            url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
            result = downloader.download_audio(url, audio_format="mp3")
            
            assert result.exists()
            assert result.suffix == ".mp3"
        finally:
            if test_file.exists():
                test_file.unlink()

    def test_download_audio_invalid_url(self, downloader):
        """Test download with invalid URL."""
        url = "https://www.google.com"
        
        with pytest.raises(ValueError) as exc_info:
            downloader.download_audio(url)
        assert "Invalid YouTube URL" in str(exc_info.value)

    def test_cleanup_audio_existing_file(self, downloader):
        """Test cleanup of existing audio file."""
        # Create a test file
        test_file = downloader.download_dir / "test_audio.mp3"
        test_file.touch()
        
        assert test_file.exists()
        downloader.cleanup_audio(test_file)
        assert not test_file.exists()

    def test_cleanup_audio_nonexistent_file(self, downloader):
        """Test cleanup of non-existent file (should not raise)."""
        test_file = downloader.download_dir / "nonexistent.mp3"
        
        # Should not raise an exception
        downloader.cleanup_audio(test_file)

    @patch("youtube_audio_recognition.downloader.YoutubeDL")
    def test_get_video_info_success(self, mock_ydl_class, downloader):
        """Test successful video info retrieval."""
        # Setup mock
        mock_ydl = MagicMock()
        mock_ydl_class.return_value.__enter__.return_value = mock_ydl
        
        mock_ydl.extract_info.return_value = {
            "title": "Test Video Title",
            "duration": 300,
            "id": "dQw4w9WgXcQ",
            "uploader": "Test Uploader",
            "upload_date": "20230101",
        }
        
        url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        info = downloader.get_video_info(url)
        
        assert info["title"] == "Test Video Title"
        assert info["duration"] == 300
        assert info["video_id"] == "dQw4w9WgXcQ"
        assert info["uploader"] == "Test Uploader"

    def test_get_video_info_invalid_url(self, downloader):
        """Test video info with invalid URL."""
        url = "https://www.google.com"
        
        with pytest.raises(ValueError) as exc_info:
            downloader.get_video_info(url)
        assert "Invalid YouTube URL" in str(exc_info.value)

    def test_download_dir_creation(self):
        """Test that download directory is created on initialization."""
        import tempfile
        tmpdir = tempfile.mkdtemp()
        download_path = Path(tmpdir) / "new_download_dir"
        
        assert not download_path.exists()
        downloader = YouTubeDownloader(download_dir=download_path)
        assert download_path.exists()
