"""Whisper ASR model implementation."""

import logging
from pathlib import Path
from typing import Optional

try:
    import whisper
except ImportError:
    raise ImportError(
        "whisper is not installed. "
        "Please run: pip install openai-whisper"
    )

from youtube_audio_recognition.asr.base import BaseASRModel, ASRResult
from youtube_audio_recognition.utils import clean_text

logger = logging.getLogger(__name__)


class WhisperASR(BaseASRModel):
    """OpenAI Whisper ASR model implementation."""

    # Supported languages in Whisper
    SUPPORTED_LANGUAGES = {
        "af", "ar", "hy", "az", "be", "bs", "bg", "ca", "zh", "cv", "cy",
        "da", "de", "el", "en", "et", "fa", "fi", "fr", "gl", "ka", "de",
        "el", "gu", "ht", "haw", "he", "hi", "hu", "is", "id", "it", "ja",
        "jv", "kn", "kk", "km", "ko", "lo", "la", "lv", "lt", "lb", "mk",
        "mg", "ms", "ml", "mt", "mi", "mr", "mn", "my", "ne", "nl", "nn",
        "no", "oc", "or", "pa", "pl", "pt", "ro", "ru", "sa", "sr", "sk",
        "sl", "so", "es", "su", "sw", "sv", "tl", "ta", "tt", "te", "th",
        "bo", "tr", "tk", "uk", "ur", "ug", "uz", "vi", "cy", "xh", "yi",
        "yo", "zh", "zu",
    }

    def __init__(
        self,
        model_size: str = "base",
        device: str = "cpu",
        in_memory: bool = True,
    ):
        """Initialize Whisper ASR model.
        
        Args:
            model_size: Model size (tiny, base, small, medium, large)
            device: Device for inference (cpu or cuda)
            in_memory: Whether to keep model in memory
            
        Raises:
            ValueError: If model_size is invalid
        """
        super().__init__(model_size=model_size, device=device)
        
        valid_sizes = {"tiny", "base", "small", "medium", "large"}
        if model_size not in valid_sizes:
            raise ValueError(
                f"Invalid model size '{model_size}'. "
                f"Must be one of {valid_sizes}"
            )
        
        self.model_size = model_size
        self.device = device
        self.model = None
        self.in_memory = in_memory
        
        logger.info(
            f"Initializing Whisper ASR model: size={model_size}, device={device}"
        )
        self._load_model()

    def _load_model(self):
        """Load Whisper model."""
        try:
            self.model = whisper.load_model(self.model_size, device=self.device)
            logger.info(
                f"Successfully loaded Whisper model: {self.model_size} on {self.device}"
            )
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {str(e)}")
            raise

    def recognize(self, audio_path: str, language: str) -> ASRResult:
        """Recognize speech in audio file using Whisper.
        
        Args:
            audio_path: Path to audio file
            language: Language code (e.g., 'en', 'zh')
            
        Returns:
            ASRResult with recognized text and segments
            
        Raises:
            FileNotFoundError: If audio file doesn't exist
            ValueError: If language is not supported
        """
        audio_path = Path(audio_path)
        
        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        # Validate language code
        lang_code = language.lower()[:2]  # Get first 2 chars for language code
        if lang_code not in self.SUPPORTED_LANGUAGES:
            logger.warning(
                f"Language '{language}' may not be fully supported by Whisper. "
                f"Attempting anyway..."
            )
        
        logger.info(f"Recognizing speech in {audio_path} for language: {language}")
        
        try:
            # Run transcription
            result = self.model.transcribe(
                str(audio_path),
                language=lang_code if lang_code != "zh" else "zh",
                verbose=False,
            )
            
            # Parse segments with timing
            segments = []
            for segment in result.get("segments", []):
                start_time = float(segment["start"])
                end_time = float(segment["end"])
                text = clean_text(segment["text"])
                segments.append((start_time, end_time, text))
            
            full_text = clean_text(result.get("text", ""))
            detected_language = result.get("language", language)
            
            logger.info(
                f"Recognition complete. Text length: {len(full_text)} chars, "
                f"Segments: {len(segments)}, Detected language: {detected_language}"
            )
            
            return ASRResult(
                text=full_text,
                language=detected_language,
                segments=segments,
            )
            
        except Exception as e:
            logger.error(f"Error during recognition: {str(e)}")
            raise

    def get_model_info(self) -> dict:
        """Get information about the loaded Whisper model.
        
        Returns:
            Dictionary with model information
        """
        return {
            "name": "Whisper",
            "size": self.model_size,
            "device": self.device,
            "supported_languages": sorted(list(self.SUPPORTED_LANGUAGES)),
            "in_memory": self.in_memory,
        }

    def unload_model(self):
        """Unload model from memory to free resources."""
        if self.model is not None:
            self.model = None
            logger.info("Model unloaded from memory")
