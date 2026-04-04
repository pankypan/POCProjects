"""ASR (Automatic Speech Recognition) model interfaces and implementations."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class ASRResult:
    """Result from ASR recognition."""
    
    text: str  # Full recognized text
    language: str  # Detected or specified language
    segments: list[tuple[float, float, str]]  # [(start_time, end_time, text), ...]
    confidence: Optional[float] = None  # Overall confidence score


class BaseASRModel(ABC):
    """Abstract base class for ASR (Automatic Speech Recognition) models.
    
    This class defines the interface that all ASR implementations must follow,
    enabling a pluggable architecture where different ASR models can be swapped.
    """

    def __init__(self, **kwargs):
        """Initialize the ASR model.
        
        Args:
            **kwargs: Model-specific configuration parameters
        """
        self.config = kwargs

    @abstractmethod
    def recognize(self, audio_path: str, language: str) -> ASRResult:
        """Recognize speech in audio file.
        
        Args:
            audio_path: Path to audio file
            language: Language code (e.g., 'en', 'zh', 'fr')
            
        Returns:
            ASRResult containing recognized text and segments with timing
            
        Raises:
            FileNotFoundError: If audio file doesn't exist
            ValueError: If language code is invalid
        """
        pass

    @abstractmethod
    def get_model_info(self) -> dict:
        """Get information about the loaded model.
        
        Returns:
            Dictionary with model information (name, size, languages, etc.)
        """
        pass
