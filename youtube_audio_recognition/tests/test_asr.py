"""Tests for ASR module."""

import pytest
from unittest.mock import Mock, patch, MagicMock

from src.asr.base import BaseASRModel, ASRResult
from src.asr.whisper_model import WhisperASR


class TestBaseASRModel:
    """Test base ASR model class."""

    def test_base_asr_is_abstract(self):
        """Test that BaseASRModel cannot be instantiated."""
        with pytest.raises(TypeError):
            BaseASRModel()

    def test_base_asr_subclass_requires_methods(self):
        """Test that subclass must implement abstract methods."""
        class IncompleteASR(BaseASRModel):
            pass

        with pytest.raises(TypeError):
            IncompleteASR()


class TestWhisperASR:
    """Test Whisper ASR implementation."""

    @pytest.fixture
    def mock_whisper(self):
        """Mock the whisper module."""
        with patch("youtube_audio_recognition.asr.whisper_model.whisper") as mock:
            mock_model = MagicMock()
            mock.load_model.return_value = mock_model
            yield mock

    def test_initialization_valid_size(self, mock_whisper):
        """Test initialization with valid model size."""
        asr = WhisperASR(model_size="base", device="cpu")
        assert asr.model_size == "base"
        assert asr.device == "cpu"

    def test_initialization_invalid_size(self, mock_whisper):
        """Test initialization with invalid model size."""
        with pytest.raises(ValueError) as exc_info:
            WhisperASR(model_size="invalid", device="cpu")
        assert "Invalid model size" in str(exc_info.value)

    def test_valid_model_sizes(self, mock_whisper):
        """Test all valid model sizes."""
        valid_sizes = ["tiny", "base", "small", "medium", "large"]
        for size in valid_sizes:
            asr = WhisperASR(model_size=size, device="cpu")
            assert asr.model_size == size

    def test_device_options(self, mock_whisper):
        """Test device options."""
        asr_cpu = WhisperASR(model_size="base", device="cpu")
        assert asr_cpu.device == "cpu"
        
        asr_cuda = WhisperASR(model_size="base", device="cuda")
        assert asr_cuda.device == "cuda"

    def test_get_model_info(self, mock_whisper):
        """Test getting model information."""
        asr = WhisperASR(model_size="base", device="cpu")
        info = asr.get_model_info()
        
        assert info["name"] == "Whisper"
        assert info["size"] == "base"
        assert info["device"] == "cpu"
        assert "supported_languages" in info
        assert len(info["supported_languages"]) > 0

    @patch("youtube_audio_recognition.asr.whisper_model.whisper")
    def test_recognize_success(self, mock_whisper):
        """Test successful speech recognition."""
        # Setup mock model
        mock_model = MagicMock()
        mock_whisper.load_model.return_value = mock_model
        
        # Mock transcription result
        mock_model.transcribe.return_value = {
            "text": "Hello world",
            "language": "en",
            "segments": [
                {"start": 0.0, "end": 1.0, "text": "Hello"},
                {"start": 1.0, "end": 2.0, "text": "world"},
            ],
        }
        
        asr = WhisperASR(model_size="base", device="cpu")
        
        # Create a temporary test file
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
            temp_path = f.name
        
        try:
            result = asr.recognize(temp_path, language="en")
            
            assert isinstance(result, ASRResult)
            assert result.text == "Hello world"
            assert result.language == "en"
            assert len(result.segments) == 2
            assert result.segments[0] == (0.0, 1.0, "Hello")
        finally:
            import os
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_recognize_file_not_found(self, mock_whisper):
        """Test recognition with non-existent file."""
        asr = WhisperASR(model_size="base", device="cpu")
        
        with pytest.raises(FileNotFoundError):
            asr.recognize("/nonexistent/file.mp3", language="en")

    def test_supported_languages(self, mock_whisper):
        """Test that common languages are supported."""
        asr = WhisperASR(model_size="base", device="cpu")
        info = asr.get_model_info()
        languages = info["supported_languages"]
        
        # Check some common languages
        assert "en" in languages
        assert "zh" in languages
        assert "fr" in languages
        assert "es" in languages

    def test_unload_model(self, mock_whisper):
        """Test model unloading."""
        asr = WhisperASR(model_size="base", device="cpu")
        assert asr.model is not None
        
        asr.unload_model()
        assert asr.model is None
