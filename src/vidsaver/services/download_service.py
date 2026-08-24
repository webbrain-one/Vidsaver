import asyncio
import os
import re
import time
import uuid
from datetime import datetime

from vidsaver.config.constants import PROGRESS_THROTTLE_SECONDS, VIDEO_EXTENSIONS
from vidsaver.core.errors import (
    COOKIES_MISSING_MESSAGE,
    INSTAGRAM_OUTPUT_HINT,
    DownloadError,
    map_ytdlp_error,
)
from vidsaver.core.event_bus import EventBus
from vidsaver.core.events import (
    DownloadCompleted,
    DownloadFailed,
    DownloadProgress,
    DownloadPublishing,
    DownloadQueued,
    DownloadStarted,
    LibraryChanged,
    MediaSaved,
    NotifyUser,
)
from vidsaver.models.download import DownloadStatus, DownloadTask
from vidsaver.models.media import MediaItem
from vidsaver.models.platform import detect_platform, is_video_url


def clean_ansi(text: str) -> str:
    return re.sub(r"\x1b\[[0-9;]*[mGKH]", "", text or "")


def mark_files_recent(paths: list[str]) -> None:
    now = time.time()
    for path in paths:
        if path and os.path.isfile(path):
            try:
                os.utime(path, (now, now))
            except OSError:
                pass


def collect_downloaded_paths(info) -> list[str]:
    paths: list[str] = []

    def add_from(item):
        if not isinstance(item, dict):
            return
        for download in item.get("requested_downloads") or []:
            path = download.get("filepath") or download.get("filename")
            if path:
                paths.append(path)
        for key in ("filepath", "_filename", "filename"):
            path = item.get(key)
            if path:
                paths.append(path)
        for entry in item.get("entries") or []:
            add_from(entry)

    add_from(info)
    return paths


def build_ydl_opts(target_dir: str, cookie_path: str, progress_hook) -> dict:
    return {
        "outtmpl": os.path.join(target_dir, "%(title)s.%(ext)s"),
        "progress_hooks": [progress_hook],
        "cookiefile": cookie_path,
        "updatetime": False,
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best[ext=mp4]/best",
        "merge_output_format": "mp4",
        "writesubtitles": False,
        "writeautomaticsub": False,
        "writethumbnail": False,
        "noplaylist": True,
        "sleep_interval": 0,
        "max_sleep_interval": 0,
        "socket_timeout": 15,
        "retries": 5,
        "fragment_retries": 5,
        "concurrent_fragment_downloads": 4,
        "quiet": True,
        "no_warnings": True,
        "http_headers": {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept": (
                "text/html,application/xhtml+xml,application/xml;"
                "q=0.9,image/avif,image/webp,*/*;q=0.8"
            ),
            "Accept-Language": "en-US,en;q=0.5",
        },
    }


class ProgressReporter:
    """Collects raw yt-dlp hook data and forwards throttled updates."""

    def __init__(self, on_update):
        self._on_update = on_update
        self._last_emit = 0.0

    def __call__(self, data: dict):
        status = data.get("status")
        if status == "downloading":
            pct_str = clean_ansi(data.get("_percent_str", "0%")).replace("%", "").strip()
            try:
                progress = float(pct_str) / 100.0
            except ValueError:
                progress = None
            speed = clean_ansi(data.get("_speed_str", "")).strip()
            eta = clean_ansi(data.get("_eta_str", "")).strip()
            total = data.get("total_bytes") or data.get("total_bytes_estimate") or 0
            self._emit(progress=progress, speed=speed, eta=eta, total=int(total or 0))
        elif status == "finished":
            self._emit(progress=1.0, speed="", eta="", total=None)

    def _emit(self, *, progress, speed, eta, total):
        now = time.monotonic()
        finished = progress == 1.0
        if not finished and now - self._last_emit < PROGRESS_THROTTLE_SECONDS:
            return
        self._last_emit = now
        self._on_update(
            {
                "progress": progress,
                "speed": speed,
                "eta": eta,
                "total_size": total if total is not None else 0,
            }
        )


def detect_saved_files(target_dir: str, downloaded_paths: list[str]) -> list[str]:
    def snapshot():
        return {
            f: os.path.getmtime(os.path.join(target_dir, f))
            for f in os.listdir(target_dir)
            if f.lower().endswith(VIDEO_EXTENSIONS)
        }

    before = snapshot()
    detected_files = {
        os.path.basename(path)
        for path in downloaded_paths
        if path and os.path.exists(path) and path.lower().endswith(VIDEO_EXTENSIONS)
    }
    after = snapshot()
    new_files = set(after) - set(before)
    updated_files = {f for f, mtime in after.items() if f in before and mtime > before[f]}
    return sorted(new_files | updated_files | detected_files)


def download_sync(
    url: str,
    target_dir: str,
    cookie_path: str,
    on_status,
    on_progress_data,
) -> dict:
    """Run a yt-dlp download synchronously. Raises VidsaverError subclasses on failure."""
    import sys

    if not os.path.exists(cookie_path):
        raise DownloadError(COOKIES_MISSING_MESSAGE)

    os.makedirs(target_dir, exist_ok=True)
    downloaded_paths: list[str] = []

    def hook(data: dict):
        on_progress_data(data)
        if data.get("status") == "finished" and data.get("filename"):
            downloaded_paths.append(data["filename"])

    ydl_opts = build_ydl_opts(target_dir, cookie_path, hook)

    try:
        if "yt_dlp" not in sys.modules:
            on_status("Preparing downloader (first run only)...")

        from yt_dlp import YoutubeDL

        on_status("Analyzing video...")
        with YoutubeDL(ydl_opts) as ydl:
            on_status("Downloading video...")
            info = ydl.extract_info(url, download=True)
            downloaded_paths.extend(collect_downloaded_paths(info))

        saved_files = detect_saved_files(target_dir, downloaded_paths)
        if not saved_files:
            if "instagram.com" in url.lower():
                raise DownloadError(INSTAGRAM_OUTPUT_HINT)
            raise DownloadError("No video file was saved.")

        staged_paths = [os.path.join(target_dir, name) for name in saved_files]
        mark_files_recent(staged_paths)
        return {
            "paths": staged_paths,
            "platform": detect_platform(url),
            "url": url,
            "date": datetime.now().strftime("%d %b %Y"),
        }
    except DownloadError:
        raise
    except Exception as exc:
        raise map_ytdlp_error(exc) from exc


class DownloadService:
    """Orchestrates downloads and publishes lifecycle events."""

    def __init__(self, bus: EventBus, media_store, metadata_repository, paths):
        self.bus = bus
        self.media_store = media_store
        self.metadata = metadata_repository
        self.paths = paths
        self.active_task: DownloadTask | None = None

    @property
    def is_busy(self) -> bool:
        return self.active_task is not None and not DownloadStatus.is_terminal(
            self.active_task.status
        )

    def enqueue(self, url: str) -> tuple[bool, str]:
        url = (url or "").strip()
        if not url:
            return False, "Please enter a video link."
        if not is_video_url(url):
            return False, "Not a recognized or supported video link."
        if self.is_busy:
            return False, "A download is already in progress."

        task = DownloadTask(id=uuid.uuid4().hex, url=url, platform=detect_platform(url))
        self.active_task = task
        self.bus.publish(DownloadQueued(task))
        asyncio.get_running_loop().create_task(self._run(task))
        return True, ""

    async def _run(self, task: DownloadTask) -> None:
        def make_updater(status: str):
            def apply(**changes) -> None:
                current = self.active_task
                if current is None:
                    return
                self.active_task = current.with_status(status, **changes)

            return apply

        def on_status(message: str) -> None:
            make_updater(DownloadStatus.FETCHING)(message=message)
            self.bus.publish(DownloadProgress(self.active_task))

        def on_progress_payload(payload: dict) -> None:
            make_updater(DownloadStatus.DOWNLOADING)(**payload)
            self.bus.publish(DownloadProgress(self.active_task))

        reporter = ProgressReporter(on_progress_payload)

        try:
            self.active_task = task.with_status(DownloadStatus.FETCHING)
            self.bus.publish(DownloadStarted(self.active_task))

            staged = await asyncio.to_thread(
                download_sync,
                task.url,
                self.paths.staging_dir if self.paths.is_android_device else self.paths.download_dir,
                self.paths.cookies_path,
                on_status,
                reporter,
            )
            await self._publish_result(staged)
        except Exception as exc:
            error = exc if isinstance(exc, DownloadError) else map_ytdlp_error(exc)
            print(f"[VidSaver] download failed: {error.detail}")
            if self.active_task is not None:
                self.active_task = self.active_task.with_status(
                    DownloadStatus.FAILED, error=error.user_message
                )
                self.bus.publish(DownloadFailed(self.active_task))
                self.bus.publish(NotifyUser(error.user_message, is_error=True))

    async def _publish_result(self, staged: dict) -> None:
        self.active_task = self.active_task.with_status(
            DownloadStatus.PUBLISHING, message="Publishing video..."
        )
        self.bus.publish(DownloadPublishing(self.active_task))

        items: list[MediaItem] = []
        failures: list[str] = []

        for path in staged["paths"]:
            item = await self._publish_one(path, staged)
            if item is None:
                failures.append(os.path.basename(path))
            else:
                items.append(item)

        if items:
            for item in items:
                self.metadata.upsert_item(item)
                self.bus.publish(MediaSaved(item))

        if not items:
            message = "; ".join(failures) or "Unable to save the video."
            self.active_task = self.active_task.with_status(DownloadStatus.FAILED, error=message)
            self.bus.publish(DownloadFailed(self.active_task))
            self.bus.publish(NotifyUser(message, is_error=True))
            return

        self.active_task = self.active_task.with_status(
            DownloadStatus.COMPLETED,
            progress=1.0,
            file_names=tuple(item.key for item in items),
        )
        self.bus.publish(DownloadCompleted(self.active_task, tuple(items)))
        self.bus.publish(LibraryChanged("download-completed"))
        self.bus.publish(NotifyUser("Video download complete"))

    async def _publish_one(self, path: str, staged: dict) -> MediaItem | None:
        file_name = os.path.basename(path)
        size = os.path.getsize(path) if os.path.exists(path) else 0
        record = {k: v for k, v in staged.items() if k != "paths"}

        if self.paths.is_android_device and self.media_store.available:
            result = await self.media_store.save_video(path, file_name=file_name)
            if not getattr(result, "success", False):
                print(f"[VidSaver] MediaStore save failed: {getattr(result, 'error', '')}")
                return None
            try:
                os.remove(path)
            except OSError:
                pass
            item = MediaItem.from_record(
                result.display_name or file_name,
                {
                    **record,
                    "content_uri": result.content_uri,
                    "display_name": result.display_name or file_name,
                    "mime_type": result.mime_type,
                    "relative_path": result.relative_path,
                    "size": result.size or size,
                },
            )
        else:
            item = MediaItem.from_record(
                file_name,
                {
                    **record,
                    "source_path": path,
                    "display_name": file_name,
                    "size": size,
                },
            )
        return item
