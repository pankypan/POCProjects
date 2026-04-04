"""Tests for configuration module."""

import pytest
from pathlib import Path

from youtube_audio_recognition.config import Config, load_config


class TestConfig:
    """Test configuration management."""

    def test_default_config(self):
        """Test default configuration values."""
        config = Config()
        
        assert config.asr_model == "whisper"
        assert config.model_size == "base"
        assert config.device == "cpu"
        assert config.keep_audio is False
        assert config.log_level == "INFO"

    def test_config_with_custom_values(self):
        """Test configuration with custom values."""
        config = Config(
            model_size="medium",
            device="cuda",
            keep_audio=True,
            log_level="DEBUG",
        )
        
        assert config.model_size == "medium"
        assert config.device == "cuda"
        assert config.keep_audio is True
        assert config.log_level == "DEBUG"

    def test_config_directories_created(self):
        """Test that configuration creates directories."""
        import tempfile
        with tempfile.TemporaryDirectory() as tmpdir:
            download_dir = Path(tmpdir) / "downloads"
            output_dir = Path(tmpdir) / "output"
            
            config = Config(
                download_dir=download_dir,
                output_dir=output_dir,
            )
            
            assert config.download_dir.exists()
            assert config.output_dir.exists()

    def test_config_path_resolution(self):
        """Test that paths are resolved to absolute paths."""
        config = Config(
            download_dir="./data/downloads",
            output_dir="./output",
        )
        
        assert config.download_dir.is_absolute()
        assert config.output_dir.is_absolute()

    def test_load_config_function(self):
        """Test load_config factory function."""
        config = load_config(
            model_size="small",
            device="cuda",
            keep_audio=True,
            log_level="WARNING",
        )
        
        assert isinstance(config, Config)
        assert config.model_size == "small"
        assert config.device == "cuda"
        assert config.keep_audio is True
        assert config.log_level == "WARNING"

    def test_valid_model_sizes(self):
        """Test all valid model sizes."""
        valid_sizes = ["tiny", "base", "small", "medium", "large"]
        
        for size in valid_sizes:
            config = Config(model_size=size)
            assert config.model_size == size

    def test_valid_devices(self):
        """Test valid device options."""
        for device in ["cpu", "cuda"]:
            config = Config(device=device)
            assert config.device == device

    def test_valid_log_levels(self):
        """Test valid logging levels."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        
        for level in valid_levels:
            config = Config(log_level=level)
            assert config.log_level == level

    def test_audio_format_default(self):
        """Test default audio format."""
        config = Config()
        assert config.audio_format == "mp3"

    def test_custom_paths_in_load_config(self):
        """Test custom paths in load_config."""
        import tempfile
        with tempfile.TemporaryDirectory() as tmpdir:
            config = load_config(
                download_dir=str(Path(tmpdir) / "downloads"),
                output_dir=str(Path(tmpdir) / "output"),
            )
            
            assert config.download_dir.exists()
            assert config.output_dir.exists()
