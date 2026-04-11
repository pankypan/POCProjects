"""Configuration management for YouTube Audio Recognition."""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Literal

try:
    import torch
except ImportError:
    torch = None


def detect_device() -> str:
    """Auto-detect the best device for inference.
    
    Returns:
        "cuda" if NVIDIA GPU is available, otherwise "cpu"
    """
    if torch and torch.cuda.is_available():
        device = "cuda"
        gpu_name = torch.cuda.get_device_name(0)
        import logging
        logging.getLogger(__name__).info(f"GPU detected: {gpu_name}. Using CUDA.")
        return device
    return "cpu"


@dataclass
class Config:
    """Configuration for the YouTube Audio Recognition pipeline."""

    # ASR Model Configuration
    asr_model: Literal["whisper"] = "whisper"
    model_size: Literal["base", "small", "medium", "large-v3-turbo", "large-v3"] = "large-v3-turbo"
    device: Literal["cpu", "cuda"] = "cpu"
    
    # Path Configuration
    download_dir: Path = Path("./data/downloads")
    output_dir: Path = Path("./output")
    
    # Processing Configuration
    keep_audio: bool = False
    audio_format: str = "mp3"
    
    # Logging Configuration
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    
    def __post_init__(self):
        """Validate and normalize paths."""
        self.download_dir = Path(self.download_dir).resolve()
        self.output_dir = Path(self.output_dir).resolve()
        
        # Create directories if they don't exist
        self.download_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)


def load_config(
    asr_model: str = "whisper",
    model_size: str = "base",
    device: str = "auto",
    download_dir: Optional[str] = None,
    output_dir: Optional[str] = None,
    keep_audio: bool = False,
    log_level: str = "INFO",
) -> Config:
    """Load configuration from parameters.
    
    Args:
        asr_model: ASR model to use (currently only "whisper" supported)
        model_size: Model size (base, small, medium, large-v3-turbo, large-v3)
        device: Device for inference ("auto", "cpu", or "cuda"). "auto" will detect GPU if available.
        download_dir: Directory for temporary downloaded files
        output_dir: Directory for output subtitle files
        keep_audio: Whether to keep downloaded audio files
        log_level: Logging level
        
    Returns:
        Config object with specified parameters
    """
    # Auto-detect device if "auto" is specified
    if device == "auto":
        device = detect_device()
    
    return Config(
        asr_model=asr_model,
        model_size=model_size,
        device=device,
        download_dir=Path(download_dir) if download_dir else Path("./data/downloads"),
        output_dir=Path(output_dir) if output_dir else Path("./output"),
        keep_audio=keep_audio,
        log_level=log_level,
    )
