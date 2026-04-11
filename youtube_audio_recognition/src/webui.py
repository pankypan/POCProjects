"""Local web interface for YouTube Audio Recognition."""

import json
import logging
import os
import socketserver
import threading
import urllib.parse
import uuid
import webbrowser
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any, Callable, Optional

import tempfile
import shutil
import subprocess

from src.asr.whisper_model import WhisperASR
from src.config import load_config
from src.downloader import YouTubeDownloader
from src.subtitle import SubtitleGenerator
from src.utils import (
    setup_logging,
    validate_youtube_url,
    sanitize_filename,
    get_unique_filepath,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
STATIC_UI = PROJECT_ROOT / "youtube_audio_recognition_ui.html"
DEFAULT_PORT = 7860

logger = logging.getLogger(__name__)


def check_ffmpeg() -> bool:
    """Check if FFmpeg is installed.
    
    Returns:
        bool: True if FFmpeg is installed, False otherwise
    """
    try:
        subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            text=True,
            check=True
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def extract_audio_from_video(video_path: Path, output_dir: Path, audio_format: str = "mp3") -> Path:
    """Extract audio from local video file using FFmpeg.
    
    Args:
        video_path: Path to the video file
        output_dir: Directory to save the extracted audio
        audio_format: Audio format (mp3, wav, m4a, etc.)
        
    Returns:
        Path to the extracted audio file
        
    Raises:
        Exception: If audio extraction fails
    """
    # Check if FFmpeg is installed
    if not check_ffmpeg():
        raise Exception("FFmpeg is not installed. Please install FFmpeg to extract audio from local video files.")
    
    output_dir.mkdir(parents=True, exist_ok=True)
    audio_filename = video_path.stem + f".{audio_format}"
    audio_path = output_dir / audio_filename
    
    # Use FFmpeg to extract audio
    try:
        subprocess.run(
            [
                "ffmpeg",
                "-i", str(video_path),
                "-vn",  # Disable video
                "-acodec", "libmp3lame" if audio_format == "mp3" else "aac",
                "-b:a", "192k",
                "-y",  # Overwrite existing file
                str(audio_path)
            ],
            check=True,
            capture_output=True,
            text=True
        )
        return audio_path
    except subprocess.CalledProcessError as e:
        logger.error(f"FFmpeg error: {e.stderr}")
        raise Exception(f"音频提取失败: {e.stderr}")


def run_pipeline(
    url: str,
    language: str,
    output: str,
    model_size: str,
    device: str,
    keep_audio: bool,
    log_level: str,
    progress_callback: Optional[Callable[[str], None]] = None,
) -> dict[str, Any]:
    """Execute the YouTube audio recognition pipeline."""
    setup_logging(log_level)

    def progress(message: str) -> None:
        if progress_callback:
            progress_callback(message)
        logger.info(message)

    progress("开始任务，正在检查 URL...")
    if not validate_youtube_url(url):
        raise ValueError("无效的 YouTube URL，请检查后重试。")

    progress("加载运行配置...")
    config = load_config(
        model_size=model_size,
        device=device,
        output_dir=output,
        keep_audio=keep_audio,
        log_level=log_level,
    )

    progress("开始下载音频...")
    downloader = YouTubeDownloader(download_dir=config.download_dir)
    audio_path = downloader.download_audio(url, audio_format=config.audio_format)
    progress(f"音频下载完成：{audio_path.name}")

    progress(f"初始化 Whisper 模型：{config.model_size}，设备：{config.device}...")
    asr_model = WhisperASR(model_size=config.model_size, device=config.device)

    progress(f"开始语音识别，语言：{language}...")
    asr_result = asr_model.recognize(str(audio_path), language=language)
    progress(f"识别完成：{len(asr_result.segments)} 个片段")

    progress("生成字幕文件...")
    output_dir = Path(config.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    audio_filename = Path(audio_path).stem
    base_filename = sanitize_filename(audio_filename + "_subtitle.srt")
    output_path = get_unique_filepath(output_dir / base_filename)

    SubtitleGenerator.generate_srt(asr_result, output_path)
    is_valid = SubtitleGenerator.validate_srt(output_path)
    progress(f"字幕文件生成完成：{output_path.name}")

    if not keep_audio:
        progress("清理下载音频文件...")
        downloader.cleanup_audio(audio_path)
        progress("已删除临时音频文件")
    else:
        progress(f"已保留音频文件：{audio_path.name}")

    return {
        "subtitle_path": str(output_path),
        "valid": is_valid,
        "video_title": audio_filename,
        "model_info": asr_model.get_model_info(),
    }


def run_local_pipeline(
    video_path: Path,
    language: str,
    output: str,
    model_size: str,
    device: str,
    keep_audio: bool,
    log_level: str,
    progress_callback: Optional[Callable[[str], None]] = None,
) -> dict[str, Any]:
    """Execute the audio recognition pipeline for local video files."""
    setup_logging(log_level)

    def progress(message: str) -> None:
        if progress_callback:
            progress_callback(message)
        logger.info(message)

    progress("开始任务，正在处理本地视频文件...")
    if not video_path.exists():
        raise ValueError("视频文件不存在，请检查后重试。")

    progress("加载运行配置...")
    config = load_config(
        model_size=model_size,
        device=device,
        output_dir=output,
        keep_audio=keep_audio,
        log_level=log_level,
    )
    print("load config:", config)

    progress("开始提取音频...")
    audio_path = extract_audio_from_video(video_path, config.download_dir, config.audio_format)
    progress(f"音频提取完成：{audio_path.name}")

    progress(f"初始化 Whisper 模型：{config.model_size}，设备：{config.device}...")
    asr_model = WhisperASR(model_size=config.model_size, device=config.device)

    progress(f"开始语音识别，语言：{language}...")
    asr_result = asr_model.recognize(str(audio_path), language=language)
    progress(f"识别完成：{len(asr_result.segments)} 个片段")

    progress("生成字幕文件...")
    output_dir = Path(config.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    audio_filename = Path(audio_path).stem
    base_filename = sanitize_filename(audio_filename + "_subtitle.srt")
    output_path = get_unique_filepath(output_dir / base_filename)

    SubtitleGenerator.generate_srt(asr_result, output_path)
    is_valid = SubtitleGenerator.validate_srt(output_path)
    progress(f"字幕文件生成完成：{output_path.name}")

    if not keep_audio:
        progress("清理临时音频文件...")
        try:
            if audio_path.exists():
                audio_path.unlink()
                progress("已删除临时音频文件")
        except Exception as e:
            logger.warning(f"清理音频文件失败：{e}")
    else:
        progress(f"已保留音频文件：{audio_path.name}")

    return {
        "subtitle_path": str(output_path),
        "valid": is_valid,
        "video_title": audio_filename,
        "model_info": asr_model.get_model_info(),
    }


class WebUIRequestHandler(SimpleHTTPRequestHandler):
    """Request handler for the local web UI."""

    tasks: dict[str, dict[str, Any]] = {}
    tasks_lock = threading.Lock()

    @classmethod
    def create_task(cls) -> str:
        task_id = uuid.uuid4().hex
        with cls.tasks_lock:
            cls.tasks[task_id] = {
                "status": "queued",
                "logs": [],
                "done": False,
                "success": None,
                "result": None,
                "error": None,
            }
        return task_id

    @classmethod
    def append_task_log(cls, task_id: str, message: str) -> None:
        with cls.tasks_lock:
            task = cls.tasks.get(task_id)
            if task is not None:
                task["logs"].append(message)

    @classmethod
    def update_task(cls, task_id: str, **kwargs: Any) -> None:
        with cls.tasks_lock:
            task = cls.tasks.get(task_id)
            if task is not None:
                task.update(kwargs)

    @classmethod
    def get_task(cls, task_id: str) -> dict[str, Any] | None:
        with cls.tasks_lock:
            task = cls.tasks.get(task_id)
            return dict(task) if task is not None else None

    def send_json(self, payload: dict[str, Any], status: int = HTTPStatus.OK):
        response = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def log_message(self, format: str, *args: Any) -> None:
        # Suppress high-frequency task-status polling logs to keep console output readable.
        if self.path.startswith("/api/task-status"):
            return
        logger.info(format % args)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/":
            self.path = str(STATIC_UI.name)
            return super().do_GET()

        if parsed.path == "/api/video-info":
            query = urllib.parse.parse_qs(parsed.query)
            url = query.get("url", [""])[0]
            try:
                if not url or not validate_youtube_url(url):
                    raise ValueError("无效的 YouTube URL")

                downloader = YouTubeDownloader(download_dir=PROJECT_ROOT / "data" / "downloads")
                info = downloader.get_video_info(url)
                self.send_json({"success": True, "video_info": info})
            except Exception as exc:
                self.send_json(
                    {"success": False, "error": str(exc)},
                    status=HTTPStatus.BAD_REQUEST,
                )
            return

        if parsed.path == "/api/task-status":
            query = urllib.parse.parse_qs(parsed.query)
            task_id = query.get("task_id", [""])[0]
            task = self.get_task(task_id)
            if task is None:
                self.send_json({"success": False, "error": "任务不存在。"}, status=HTTPStatus.NOT_FOUND)
                return
            self.send_json({"success": True, "task": task})
            return

        if parsed.path == "/api/list-subtitles":
            try:
                output_dir = Path(PROJECT_ROOT / "output")
                if not output_dir.exists():
                    self.send_json({"success": True, "subtitles": []})
                    return
                
                subtitle_files = sorted([
                    f.name for f in output_dir.glob("*_subtitle.srt")
                ])
                self.send_json({"success": True, "subtitles": subtitle_files})
            except Exception as exc:
                self.send_json(
                    {"success": False, "error": str(exc)},
                    status=HTTPStatus.BAD_REQUEST,
                )
            return

        if parsed.path == "/api/read-subtitle":
            query = urllib.parse.parse_qs(parsed.query)
            filename = query.get("file", [""])[0]
            
            if not filename or not filename.endswith("_subtitle.srt"):
                self.send_json(
                    {"success": False, "error": "无效的文件名"},
                    status=HTTPStatus.BAD_REQUEST,
                )
                return
            
            try:
                file_path = PROJECT_ROOT / "output" / filename
                # Ensure the path is within output directory (prevent path traversal)
                if not file_path.resolve().is_relative_to((PROJECT_ROOT / "output").resolve()):
                    raise ValueError("无效的文件路径")
                
                if not file_path.exists():
                    self.send_json(
                        {"success": False, "error": "文件不存在"},
                        status=HTTPStatus.NOT_FOUND,
                    )
                    return
                
                content = file_path.read_text(encoding="utf-8")
                self.send_json({
                    "success": True,
                    "filename": filename,
                    "content": content
                })
            except Exception as exc:
                self.send_json(
                    {"success": False, "error": str(exc)},
                    status=HTTPStatus.BAD_REQUEST,
                )
            return

        return super().do_GET()

    def do_POST(self):
        print("do_POST:", self.path)
        try:
            if self.path == "/api/run":
                content_length = int(self.headers.get("Content-Length", 0))
                body = self.rfile.read(content_length).decode("utf-8")

                try:
                    payload = json.loads(body)
                except json.JSONDecodeError:
                    self.send_json({"success": False, "error": "无效的请求体 JSON。"}, status=HTTPStatus.BAD_REQUEST)
                    return

                task_id = self.create_task()
                self.update_task(task_id, status="running")

                thread = threading.Thread(target=self.run_task, args=(task_id, payload), daemon=True)
                thread.start()

                self.send_json({"success": True, "task_id": task_id})
            elif self.path == "/api/run-local":
                logger.info("Processing /api/run-local request")
                import cgi
                import io

                content_type = self.headers.get("Content-Type", "")
                if not content_type.startswith("multipart/form-data"):
                    logger.error(f"Invalid Content-Type: {content_type}")
                    self.send_json({"success": False, "error": "无效的请求类型，需要 multipart/form-data。"}, status=HTTPStatus.BAD_REQUEST)
                    return

                logger.info(f"Content-Type: {content_type}")
                
                # Read the entire request body
                content_length = int(self.headers.get("Content-Length", 0))
                logger.info(f"Content-Length: {content_length}")
                body = self.rfile.read(content_length)
                logger.info(f"Read {len(body)} bytes")

                video_path = None
                form_data = {}

                try:
                    # Use cgi module to parse multipart/form-data
                    environ = {
                        'REQUEST_METHOD': 'POST',
                        'CONTENT_TYPE': content_type,
                        'CONTENT_LENGTH': str(content_length),
                    }
                    
                    # Create a file-like object from the body
                    fp = io.BytesIO(body)
                    
                    # Parse the form data
                    form = cgi.FieldStorage(
                        fp=fp,
                        environ=environ,
                        headers=self.headers,
                        keep_blank_values=True
                    )
                    
                    logger.info(f"Form keys: {list(form.keys())}")
                    
                    # Process form fields
                    video_path_str = None
                    for key in form.keys():
                        item = form[key]
                        if key == 'video_path' and not item.filename:
                            # It's a direct file path
                            video_path_str = item.value
                            logger.info(f"Received video path: {video_path_str}")
                        else:
                            # It's a regular field
                            field_value = item.value
                            form_data[key] = field_value
                            logger.info(f"Received field: {key} = {field_value}")
                    
                    # Validate video path
                    if not video_path_str:
                        logger.error("No video path found in request")
                        self.send_json({"success": False, "error": "未找到视频文件路径。"}, status=HTTPStatus.BAD_REQUEST)
                        return
                    
                    video_path = Path(video_path_str)
                    logger.info(f"Using direct video path: {video_path}")
                    
                    if not video_path.exists():
                        logger.error(f"Video file not found at path: {video_path}")
                        self.send_json({"success": False, "error": f"视频文件不存在：{video_path}"}, status=HTTPStatus.BAD_REQUEST)
                        return
                    
                    logger.info(f"Form data: {form_data}")
                    logger.info(f"Video path: {video_path}")
                    
                    # Create task
                    task_id = self.create_task()
                    logger.info(f"Created task: {task_id}")
                    self.update_task(task_id, status="running")

                    # Start processing thread - no temp_dir needed
                    thread = threading.Thread(
                        target=self.run_local_task, 
                        args=(task_id, video_path, form_data, None), 
                        daemon=True
                    )
                    thread.start()
                    logger.info(f"Started thread for task: {task_id}")

                    self.send_json({"success": True, "task_id": task_id})
                except Exception as exc:
                    logger.exception("Request processing failed")
                    self.send_json({"success": False, "error": f"处理失败：{exc}"}, status=HTTPStatus.BAD_REQUEST)
            else:
                self.send_error(HTTPStatus.NOT_FOUND, "Not Found")
                return
        except Exception as e:
            logger.exception(f"Error in do_POST: {e}")
            import traceback
            traceback.print_exc()
            self.send_json({"success": False, "error": f"服务器错误：{e}"}, status=HTTPStatus.INTERNAL_SERVER_ERROR)

    def run_task(self, task_id: str, payload: dict[str, Any]):
        def progress(message: str) -> None:
            self.append_task_log(task_id, message)
            self.update_task(task_id, status=message)

        try:
            self.append_task_log(task_id, "任务已启动")
            result = run_pipeline(
                url=payload.get("url", ""),
                language=payload.get("language", "en"),
                output=payload.get("output", "./output"),
                model_size=payload.get("model_size", "base"),
                device=payload.get("device", "auto"),
                keep_audio=bool(payload.get("keep_audio", False)),
                log_level=payload.get("log_level", "INFO"),
                progress_callback=progress,
            )
            self.update_task(
                task_id,
                done=True,
                success=True,
                result=result,
                status="completed",
            )
            self.append_task_log(task_id, "任务完成")
        except Exception as exc:
            logger.exception("Pipeline execution failed")
            self.update_task(
                task_id,
                done=True,
                success=False,
                error=str(exc),
                status="failed",
            )
            self.append_task_log(task_id, f"运行失败：{exc}")

    def run_local_task(self, task_id: str, video_path: Path, form_data: dict[str, str], temp_dir: str):
        def progress(message: str) -> None:
            self.append_task_log(task_id, message)
            self.update_task(task_id, status=message)

        try:
            logger.info(f"Starting run_local_task for task {task_id}")
            self.append_task_log(task_id, "任务已启动")
            result = run_local_pipeline(
                video_path=video_path,
                language=form_data.get("language", "en"),
                output=form_data.get("output", "./output"),
                model_size=form_data.get("model_size", "medium"),
                device=form_data.get("device", "auto"),
                keep_audio=form_data.get("keep_audio", "false").lower() == "true",
                log_level=form_data.get("log_level", "INFO"),
                progress_callback=progress,
            )
            self.update_task(
                task_id,
                done=True,
                success=True,
                result=result,
                status="completed",
            )
            self.append_task_log(task_id, "任务完成")
            logger.info(f"Task {task_id} completed successfully")
        except Exception as exc:
            logger.exception(f"Task {task_id} failed")
            self.update_task(
                task_id,
                done=True,
                success=False,
                error=str(exc),
                status="failed",
            )
            self.append_task_log(task_id, f"运行失败：{exc}")
        finally:
            # Clean up temporary directory only if we have one
            if temp_dir:
                try:
                    logger.info(f"Cleaning up temp dir: {temp_dir}")
                    if Path(temp_dir).exists():
                        shutil.rmtree(temp_dir)
                        logger.info(f"Cleaned up temp dir: {temp_dir}")
                except Exception as e:
                    logger.warning(f"Cleanup failed: {e}")


def start_server(port: int = DEFAULT_PORT):
    os.chdir(PROJECT_ROOT)
    handler = WebUIRequestHandler
    with socketserver.TCPServer(("127.0.0.1", port), handler) as httpd:
        url = f"http://127.0.0.1:{port}/"
        logger.info(f"Web UI available at {url}")
        webbrowser.open(url)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            logger.info("Shutting down Web UI server")
            httpd.shutdown()
        finally:
            httpd.server_close()


def main():
    setup_logging("INFO")
    print("启动本地浏览器界面，请稍候...")
    try:
        start_server()
    except KeyboardInterrupt:
        logger.info("已通过 Ctrl+C 停止 Web UI")
        print("已停止本地浏览器界面。")


if __name__ == "__main__":
    main()
