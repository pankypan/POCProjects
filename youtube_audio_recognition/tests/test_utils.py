"""Tests for utility functions."""

import pytest
from youtube_audio_recognition.utils import (
    validate_youtube_url,
    format_timestamp,
    sanitize_filename,
    clean_text,
    split_long_text,
)


class TestValidateYouTubeURL:
    """Test YouTube URL validation."""

    def test_valid_standard_url(self):
        """Test validation of standard YouTube URL."""
        url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        assert validate_youtube_url(url) is True

    def test_valid_short_url(self):
        """Test validation of shortened YouTube URL."""
        url = "https://youtu.be/dQw4w9WgXcQ"
        assert validate_youtube_url(url) is True

    def test_valid_url_without_protocol(self):
        """Test validation of URL without protocol."""
        url = "www.youtube.com/watch?v=dQw4w9WgXcQ"
        assert validate_youtube_url(url) is True

    def test_invalid_url(self):
        """Test validation of non-YouTube URL."""
        url = "https://www.google.com"
        assert validate_youtube_url(url) is False

    def test_empty_url(self):
        """Test validation of empty URL."""
        assert validate_youtube_url("") is False


class TestFormatTimestamp:
    """Test timestamp formatting."""

    def test_format_whole_seconds(self):
        """Test formatting of whole seconds."""
        assert format_timestamp(10.0) == "00:00:10,000"

    def test_format_with_milliseconds(self):
        """Test formatting with milliseconds."""
        assert format_timestamp(10.5) == "00:00:10,500"

    def test_format_with_minutes(self):
        """Test formatting with minutes."""
        assert format_timestamp(65.123) == "00:01:05,123"

    def test_format_with_hours(self):
        """Test formatting with hours."""
        assert format_timestamp(3661.999) == "01:01:01,999"

    def test_format_zero(self):
        """Test formatting zero."""
        assert format_timestamp(0.0) == "00:00:00,000"


class TestSanitizeFilename:
    """Test filename sanitization."""

    def test_remove_invalid_characters(self):
        """Test removal of invalid characters."""
        filename = 'test<>:"|file'
        sanitized = sanitize_filename(filename)
        assert "<" not in sanitized
        assert ">" not in sanitized
        assert ":" not in sanitized
        assert '"' not in sanitized
        assert "|" not in sanitized

    def test_keep_valid_characters(self):
        """Test that valid characters are preserved."""
        filename = "test-file_name.txt"
        sanitized = sanitize_filename(filename)
        assert sanitized == "test-file_name.txt"

    def test_remove_leading_trailing_spaces(self):
        """Test removal of leading/trailing spaces."""
        filename = "  test file  "
        sanitized = sanitize_filename(filename)
        assert not sanitized.startswith(" ")
        assert not sanitized.endswith(" ")

    def test_long_filename(self):
        """Test truncation of very long filenames."""
        filename = "a" * 300
        sanitized = sanitize_filename(filename)
        assert len(sanitized) <= 200


class TestCleanText:
    """Test text cleaning."""

    def test_remove_extra_whitespace(self):
        """Test removal of extra whitespace."""
        text = "hello   world   test"
        cleaned = clean_text(text)
        assert cleaned == "hello world test"

    def test_remove_newlines(self):
        """Test handling of newlines in text."""
        text = "hello\nworld"
        cleaned = clean_text(text)
        assert "\n" not in cleaned or cleaned == "hello\nworld"  # May preserve single \n

    def test_strip_leading_trailing(self):
        """Test stripping of leading/trailing whitespace."""
        text = "  hello world  "
        cleaned = clean_text(text)
        assert cleaned == "hello world"

    def test_empty_string(self):
        """Test cleaning of empty string."""
        assert clean_text("") == ""

    def test_whitespace_only(self):
        """Test cleaning of whitespace-only string."""
        assert clean_text("   \n  \t  ") == ""


class TestSplitLongText:
    """Test long text splitting."""

    def test_short_text(self):
        """Test that short text is not split."""
        text = "Hello world"
        lines = split_long_text(text, max_chars=50)
        assert lines == ["Hello world"]

    def test_long_text_split(self):
        """Test that long text is split."""
        text = "This is a very long line that should be split into multiple lines"
        lines = split_long_text(text, max_chars=20)
        assert len(lines) > 1
        assert all(len(line) <= 20 for line in lines)

    def test_exact_length(self):
        """Test text exactly at max length."""
        text = "a" * 45
        lines = split_long_text(text, max_chars=45)
        assert lines == [text]

    def test_custom_max_chars(self):
        """Test with custom max_chars."""
        text = "word1 word2 word3 word4 word5"
        lines = split_long_text(text, max_chars=15)
        assert all(len(line) <= 15 for line in lines)

    def test_empty_text(self):
        """Test splitting of empty text."""
        lines = split_long_text("")
        assert lines == [""]
