"""Tests for subtitle generation."""

import tempfile
from pathlib import Path

import pytest
from youtube_audio_recognition.asr.base import ASRResult
from youtube_audio_recognition.subtitle import SubtitleGenerator


class TestSubtitleGenerator:
    """Test subtitle generation functionality."""

    @pytest.fixture
    def sample_asr_result(self):
        """Create a sample ASR result for testing."""
        segments = [
            (0.0, 2.5, "Hello, this is a test."),
            (2.5, 5.0, "This is the second subtitle."),
            (5.0, 7.5, "And this is the third one."),
        ]
        return ASRResult(
            text="Hello, this is a test. This is the second subtitle. And this is the third one.",
            language="en",
            segments=segments,
        )

    def test_generate_srt_creates_file(self, sample_asr_result):
        """Test that SRT file is created."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test.srt"
            result = SubtitleGenerator.generate_srt(sample_asr_result, output_path)
            
            assert output_path.exists()
            assert result == output_path

    def test_srt_content_format(self, sample_asr_result):
        """Test that SRT file has correct format."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test.srt"
            SubtitleGenerator.generate_srt(sample_asr_result, output_path)
            
            content = output_path.read_text(encoding="utf-8")
            
            # Check for index numbers
            assert "1\n" in content
            assert "2\n" in content
            assert "3\n" in content
            
            # Check for timestamp format
            assert "00:00:00,000 --> 00:00:02,500" in content
            assert "00:00:02,500 --> 00:00:05,000" in content
            assert "00:00:05,000 --> 00:00:07,500" in content
            
            # Check for text content
            assert "Hello, this is a test." in content

    def test_validate_srt_valid_file(self, sample_asr_result):
        """Test validation of valid SRT file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test.srt"
            SubtitleGenerator.generate_srt(sample_asr_result, output_path)
            
            assert SubtitleGenerator.validate_srt(output_path) is True

    def test_validate_srt_invalid_file(self):
        """Test validation of invalid SRT file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test.srt"
            output_path.write_text("This is not a valid SRT file", encoding="utf-8")
            
            assert SubtitleGenerator.validate_srt(output_path) is False

    def test_validate_srt_empty_file(self):
        """Test validation of empty SRT file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test.srt"
            output_path.write_text("", encoding="utf-8")
            
            assert SubtitleGenerator.validate_srt(output_path) is False

    def test_validate_srt_nonexistent_file(self):
        """Test validation of non-existent file."""
        path = Path("/nonexistent/path/test.srt")
        assert SubtitleGenerator.validate_srt(path) is False

    def test_get_srt_duration(self, sample_asr_result):
        """Test calculation of SRT duration."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test.srt"
            SubtitleGenerator.generate_srt(sample_asr_result, output_path)
            
            duration = SubtitleGenerator.get_srt_duration(output_path)
            
            # Duration should be close to the last segment's end time
            assert 7.0 < duration < 8.0

    def test_long_text_splitting(self):
        """Test that long subtitle lines are split."""
        segments = [
            (0.0, 5.0, "This is a very long subtitle text that should be split into multiple lines for better readability on screen"),
        ]
        asr_result = ASRResult(
            text="Long text",
            language="en",
            segments=segments,
        )
        
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test.srt"
            SubtitleGenerator.generate_srt(asr_result, output_path, max_chars_per_line=30)
            
            content = output_path.read_text(encoding="utf-8")
            
            # Should contain multiple lines of text in one subtitle
            lines = content.split("\n")
            assert len(lines) > 4  # Index, time, at least 2 text lines, blank line

    def test_empty_segments(self):
        """Test handling of empty segments."""
        asr_result = ASRResult(
            text="",
            language="en",
            segments=[],
        )
        
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test.srt"
            SubtitleGenerator.generate_srt(asr_result, output_path)
            
            assert output_path.exists()
            content = output_path.read_text(encoding="utf-8")
            assert content.strip() == ""
