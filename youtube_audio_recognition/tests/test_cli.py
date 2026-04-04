import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

from click.testing import CliRunner
from src.asr.base import ASRResult
from src.cli import main


@patch("src.cli.YouTubeDownloader")
@patch("src.cli.WhisperASR")
@patch("src.cli.SubtitleGenerator")
def test_cli_success_cleans_up_audio(mock_subtitle, mock_asr, mock_downloader, tmp_path):
    runner = CliRunner()
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    audio_path = tmp_path / "audio.mp3"
    output_path = tmp_path / "test_subtitle.srt"

    mock_downloader.return_value.download_audio.return_value = audio_path
    mock_downloader.return_value.cleanup_audio.return_value = None

    mock_asr.return_value.recognize.return_value = ASRResult(
        text="Hello world",
        language="en",
        segments=[(0.0, 1.0, "Hello world")],
    )
    mock_asr.return_value.get_model_info.return_value = {
        "name": "Whisper",
        "size": "base",
        "device": "cpu",
        "supported_languages": ["en"],
        "in_memory": True,
    }

    mock_subtitle.generate_srt.return_value = output_path
    mock_subtitle.validate_srt.return_value = True

    result = runner.invoke(
        main,
        [
            "--url",
            url,
            "--language",
            "en",
            "--output",
            str(tmp_path),
            "--model-size",
            "base",
            "--device",
            "cpu",
        ],
    )

    assert result.exit_code == 0
    assert "Pipeline completed successfully" in result.output
    mock_downloader.return_value.download_audio.assert_called_once_with(url, audio_format="mp3")
    mock_downloader.return_value.cleanup_audio.assert_called_once_with(audio_path)
    mock_subtitle.generate_srt.assert_called_once()
    mock_subtitle.validate_srt.assert_called_once()


@patch("src.cli.YouTubeDownloader")
@patch("src.cli.WhisperASR")
@patch("src.cli.SubtitleGenerator")
def test_cli_keep_audio_option(mock_subtitle, mock_asr, mock_downloader, tmp_path):
    runner = CliRunner()
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    audio_path = tmp_path / "audio.mp3"
    output_path = tmp_path / "test_subtitle.srt"

    mock_downloader.return_value.download_audio.return_value = audio_path
    mock_downloader.return_value.cleanup_audio.return_value = None

    mock_asr.return_value.recognize.return_value = ASRResult(
        text="Hello world",
        language="en",
        segments=[(0.0, 1.0, "Hello world")],
    )
    mock_asr.return_value.get_model_info.return_value = {
        "name": "Whisper",
        "size": "base",
        "device": "cpu",
        "supported_languages": ["en"],
        "in_memory": True,
    }

    mock_subtitle.generate_srt.return_value = output_path
    mock_subtitle.validate_srt.return_value = True

    result = runner.invoke(
        main,
        [
            "--url",
            url,
            "--language",
            "en",
            "--output",
            str(tmp_path),
            "--keep-audio",
            "--model-size",
            "base",
            "--device",
            "cpu",
        ],
    )

    assert result.exit_code == 0
    assert "Audio file kept" in result.output
    mock_downloader.return_value.cleanup_audio.assert_not_called()
    mock_subtitle.generate_srt.assert_called_once()
    mock_subtitle.validate_srt.assert_called_once()


def test_cli_invalid_url_returns_error():
    runner = CliRunner()
    result = runner.invoke(
        main,
        ["--url", "https://www.google.com", "--language", "en", "--output", "./output"],
    )

    assert result.exit_code == 1
    assert "Invalid YouTube URL" in result.output
