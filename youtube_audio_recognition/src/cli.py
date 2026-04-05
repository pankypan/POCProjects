"""Command-line interface for YouTube Audio Recognition."""

import logging
import sys
from pathlib import Path
from typing import Optional

try:
    import click
except ImportError:
    raise ImportError(
        "click is not installed. "
        "Please run: pip install click"
    )

from src.config import load_config
from src.downloader import YouTubeDownloader
from src.asr.whisper_model import WhisperASR
from src.subtitle import SubtitleGenerator
from src.utils import (
    setup_logging,
    validate_youtube_url,
    sanitize_filename,
    get_unique_filepath,
)

logger = logging.getLogger(__name__)


@click.command()
@click.option(
    "--url",
    required=True,
    help="YouTube video URL",
    type=str,
)
@click.option(
    "--language",
    default="en",
    help='Language code (e.g., en, zh, es, fr). Default: "en"',
    type=str,
)
@click.option(
    "--output",
    default="./output",
    help='Output directory for subtitle file. Default: "./output"',
    type=click.Path(),
)
@click.option(
    "--model-size",
    default="medium",
    type=click.Choice(["tiny", "base", "small", "medium", "large"]),
    help='Whisper model size. Default: "base"',
)
@click.option(
    "--device",
    default="auto",
    type=click.Choice(["auto", "cpu", "cuda"]),
    help='Device for inference (auto/cpu/cuda). "auto" will detect GPU if available. Default: "auto"',
)
@click.option(
    "--keep-audio",
    is_flag=True,
    default=True,
    help="Keep downloaded audio file after processing",
)
@click.option(
    "--log-level",
    default="INFO",
    type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]),
    help="Logging level. Default: INFO",
)
def main(
    url: str,
    language: str,
    output: str,
    model_size: str,
    device: str,
    keep_audio: bool,
    log_level: str,
):
    """
    Extract audio from YouTube videos and generate subtitles using ASR.
    
    Example:
        youtube-audio-recognition --url "https://www.youtube.com/watch?v=..." --language en --output ./subtitles
    """
    # Setup logging
    setup_logging(log_level)
    logger.info("Starting YouTube Audio Recognition pipeline")
    logger.info(f"Parameters: url={url}, language={language}, model_size={model_size}, device={device}")
    
    try:
        # Validate URL
        if not validate_youtube_url(url):
            click.echo(f"❌ Error: Invalid YouTube URL: {url}", err=True)
            logger.error(f"Invalid YouTube URL: {url}")
            sys.exit(1)
        
        # Load configuration
        config = load_config(
            model_size=model_size,
            device=device,
            output_dir=output,
            keep_audio=keep_audio,
            log_level=log_level,
        )
        logger.info(f"Loaded configuration: {config}")
        
        # Step 1: Download audio from YouTube
        click.echo("📥 Downloading audio from YouTube...")
        downloader = YouTubeDownloader(download_dir=config.download_dir)
        
        try:
            audio_path = downloader.download_audio(url, audio_format=config.audio_format)
            click.echo(f"✓ Audio downloaded: {audio_path}")
        except Exception as e:
            click.echo(f"❌ Download failed: {str(e)}", err=True)
            logger.error(f"Download failed: {str(e)}")
            sys.exit(1)
        
        # Step 2: Initialize ASR model and recognize speech
        click.echo(f"🎙️  Initializing {config.model_size} Whisper model on {config.device}...")
        try:
            asr_model = WhisperASR(model_size=config.model_size, device=config.device)
            logger.info(f"ASR model info: {asr_model.get_model_info()}")
        except Exception as e:
            click.echo(f"❌ Failed to initialize ASR model: {str(e)}", err=True)
            logger.error(f"ASR model initialization failed: {str(e)}")
            sys.exit(1)
        
        click.echo(f"🔄 Recognizing speech (language: {language})...")
        try:
            asr_result = asr_model.recognize(str(audio_path), language=language)
            click.echo(f"✓ Speech recognized: {len(asr_result.segments)} segments")
            logger.info(f"Recognized {len(asr_result.segments)} segments, total text: {len(asr_result.text)} chars")
        except Exception as e:
            click.echo(f"❌ Recognition failed: {str(e)}", err=True)
            logger.error(f"Speech recognition failed: {str(e)}")
            sys.exit(1)
        
        # Step 3: Generate SRT subtitle file
        click.echo("📝 Generating SRT subtitle file...")
        try:
            output_dir = Path(config.output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # Create output filename based on audio filename
            audio_filename = Path(audio_path).stem
            base_filename = sanitize_filename(audio_filename + "_subtitle.srt")
            output_path = output_dir / base_filename
            output_path = get_unique_filepath(output_path)
            
            SubtitleGenerator.generate_srt(asr_result, output_path)
            
            # Validate SRT file
            is_valid = SubtitleGenerator.validate_srt(output_path)
            if is_valid:
                click.echo(f"✓ Subtitle generated: {output_path}")
            else:
                click.echo(f"⚠️  Subtitle generated but validation failed: {output_path}", err=True)
                
            logger.info(f"Subtitle file created: {output_path}")
        except Exception as e:
            click.echo(f"❌ Subtitle generation failed: {str(e)}", err=True)
            logger.error(f"Subtitle generation failed: {str(e)}")
            sys.exit(1)
        
        # Step 4: Cleanup
        if not keep_audio:
            click.echo("🧹 Cleaning up audio file...")
            downloader.cleanup_audio(audio_path)
            click.echo("✓ Audio file removed")
        else:
            click.echo(f"ℹ️  Audio file kept: {audio_path}")
        
        # Success
        click.echo("\n✅ Pipeline completed successfully!")
        click.echo(f"📄 Subtitle file saved to: {output_path}")
        logger.info("Pipeline completed successfully")
        
    except KeyboardInterrupt:
        click.echo("\n⚠️  Interrupted by user", err=True)
        logger.info("Pipeline interrupted by user")
        sys.exit(1)
    except Exception as e:
        click.echo(f"\n❌ Unexpected error: {str(e)}", err=True)
        logger.exception("Unexpected error occurred")
        sys.exit(1)


if __name__ == "__main__":
    main()
