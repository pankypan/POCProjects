"""SRT subtitle file generation module."""

import logging
from pathlib import Path
from typing import Optional

from src.asr.base import ASRResult
from src.utils import format_timestamp, split_long_text

logger = logging.getLogger(__name__)


class SubtitleGenerator:
    """Generate SRT subtitle files from ASR results."""

    @staticmethod
    def generate_srt(
        asr_result: ASRResult,
        output_path: Path,
        max_chars_per_line: int = 45,
    ) -> Path:
        """Generate SRT subtitle file from ASR result.
        
        Args:
            asr_result: ASR recognition result with segments
            output_path: Path to save SRT file
            max_chars_per_line: Maximum characters per subtitle line
            
        Returns:
            Path to generated SRT file
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Generating SRT subtitle file: {output_path}")
        
        try:
            with open(output_path, "w", encoding="utf-8") as f:
                for index, (start_time, end_time, text) in enumerate(
                    asr_result.segments, start=1
                ):
                    # Format timestamps
                    start_ts = format_timestamp(start_time)
                    end_ts = format_timestamp(end_time)
                    
                    # Split long text into multiple lines
                    lines = split_long_text(text, max_chars=max_chars_per_line)
                    subtitle_text = "\n".join(lines)
                    
                    # Write SRT format: index\nstart --> end\ntext\n
                    f.write(f"{index}\n")
                    f.write(f"{start_ts} --> {end_ts}\n")
                    f.write(f"{subtitle_text}\n")
                    f.write("\n")
            
            logger.info(
                f"Successfully generated SRT file with {len(asr_result.segments)} subtitles"
            )
            return output_path
            
        except Exception as e:
            logger.error(f"Failed to generate SRT file: {str(e)}")
            raise

    @staticmethod
    def validate_srt(srt_path: Path) -> bool:
        """Validate SRT file format.
        
        Args:
            srt_path: Path to SRT file
            
        Returns:
            True if SRT file is valid, False otherwise
        """
        try:
            with open(srt_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            # Basic validation: check for required SRT components
            if not content.strip():
                logger.warning("SRT file is empty")
                return False
            
            # Check for timestamp format (HH:MM:SS,mmm --> HH:MM:SS,mmm)
            import re
            pattern = r"\d{2}:\d{2}:\d{2},\d{3} --> \d{2}:\d{2}:\d{2},\d{3}"
            if not re.search(pattern, content):
                logger.warning("SRT file does not contain valid timestamps")
                return False
            
            logger.info(f"SRT file validation passed: {srt_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error validating SRT file: {str(e)}")
            return False

    @staticmethod
    def get_srt_duration(srt_path: Path) -> float:
        """Get total duration of subtitle from SRT file.
        
        Args:
            srt_path: Path to SRT file
            
        Returns:
            Total duration in seconds
        """
        try:
            max_time = 0.0
            
            with open(srt_path, "r", encoding="utf-8") as f:
                for line in f:
                    # Look for timestamp line format: start --> end
                    if " --> " in line:
                        end_time_str = line.split(" --> ")[-1].strip()
                        # Convert HH:MM:SS,mmm to seconds
                        parts = end_time_str.replace(",", ".").split(":")
                        if len(parts) == 3:
                            hours = int(parts[0])
                            minutes = int(parts[1])
                            seconds = float(parts[2])
                            total_seconds = hours * 3600 + minutes * 60 + seconds
                            max_time = max(max_time, total_seconds)
            
            return max_time
            
        except Exception as e:
            logger.error(f"Error calculating SRT duration: {str(e)}")
            return 0.0
