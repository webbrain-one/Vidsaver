import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest

from vidsaver.core.event_bus import EventBus
from vidsaver.core.events import (
    DownloadCompleted,
    DownloadQueued,
)
from vidsaver.models.download import DownloadStatus, DownloadTask
from vidsaver.repositories.metadata_repository import MetadataRepository
from vidsaver.services.download_service import (
    DownloadService,
    ProgressReporter,
    build_ydl_opts,
    clean_ansi,
    collect_downloaded_paths,
)
from vidsaver.services.platform_service import PlatformPaths


def test_build_ydl_opts_hd_and_clean_title():
    opts = build_ydl_opts("/tmp/downloads", "/tmp/cookies.txt", lambda d: None)
    assert "%(title)s.%(ext)s" in opts["outtmpl"]
    assert "[%(id)s]" not in opts["outtmpl"]
    assert "bestvideo" in opts["format"]
    assert opts["merge_output_format"] == "mp4"


def test_clean_ansi():
    assert clean_ansi("\x1b[31mHello\x1b[0m") == "Hello"
    assert clean_ansi("Plain text") == "Plain text"
    assert clean_ansi("") == ""


def test_collect_downloaded_paths():
    info = {
        "filepath": "/tmp/root.mp4",
        "requested_downloads": [{"filepath": "/tmp/req1.mp4"}, {"filename": "/tmp/req2.mp4"}],
        "entries": [{"_filename": "/tmp/entry1.mp4"}],
    }
    paths = collect_downloaded_paths(info)
    assert "/tmp/root.mp4" in paths
    assert "/tmp/req1.mp4" in paths
    assert "/tmp/req2.mp4" in paths
    assert "/tmp/entry1.mp4" in paths


def test_progress_reporter():
    emitted = []
    reporter = ProgressReporter(lambda payload: emitted.append(payload))

    # Downloading event
    reporter(
        {
            "status": "downloading",
            "_percent_str": " 45.5% ",
            "_speed_str": "1.2MiB/s",
            "_eta_str": "00:05",
            "total_bytes": 1048576,
        }
    )
    assert len(emitted) == 1
    assert emitted[0]["progress"] == 0.455
    assert emitted[0]["speed"] == "1.2MiB/s"
    assert emitted[0]["eta"] == "00:05"
    assert emitted[0]["total_size"] == 1048576

    # Finished event
    reporter({"status": "finished"})
    assert len(emitted) == 2
    assert emitted[1]["progress"] == 1.0


@pytest.mark.anyio
async def test_download_service_enqueue_validations(tmp_path):
    bus = EventBus()
    media_store = MagicMock()
    metadata_repo = MetadataRepository(str(tmp_path / "metadata.json"))
    paths = PlatformPaths(
        is_android_device=False,
        metadata_path=str(tmp_path / "metadata.json"),
        staging_dir=str(tmp_path / "staging"),
        download_dir=str(tmp_path / "downloads"),
        cookies_path=str(tmp_path / "cookies.txt"),
    )
    service = DownloadService(bus, media_store, metadata_repo, paths)

    # Empty URL
    ok, msg = service.enqueue("")
    assert not ok
    assert "Please enter" in msg

    # Invalid URL
    ok, msg = service.enqueue("https://example.com/not-video")
    assert not ok
    assert "Not a recognized" in msg

    # Valid enqueue
    events = []
    bus.subscribe(DownloadQueued, lambda e: events.append(e))
    ok, msg = service.enqueue("https://www.tiktok.com/@test/video/123")
    assert ok
    assert service.is_busy
    assert service.active_task.platform == "TikTok"


@pytest.mark.anyio
async def test_download_service_publish_desktop(tmp_path):
    bus = EventBus()
    bus.attach_loop(asyncio.get_running_loop())
    task_pump = asyncio.create_task(bus.pump())

    download_dir = tmp_path / "downloads"
    download_dir.mkdir(parents=True, exist_ok=True)

    media_store = MagicMock()
    media_store.available = False
    metadata_repo = MetadataRepository(str(tmp_path / "metadata.json"))
    paths = PlatformPaths(
        is_android_device=False,
        metadata_path=str(tmp_path / "metadata.json"),
        staging_dir=str(tmp_path / "staging"),
        download_dir=str(download_dir),
        cookies_path=str(tmp_path / "cookies.txt"),
    )
    service = DownloadService(bus, media_store, metadata_repo, paths)

    dummy_file = download_dir / "video.mp4"
    dummy_file.write_text("content")

    service.active_task = DownloadTask(id="1", url="https://youtu.be/abc")

    completed_events = []
    bus.subscribe(DownloadCompleted, lambda e: completed_events.append(e))

    staged = {
        "paths": [str(dummy_file)],
        "platform": "YouTube",
        "url": "https://youtu.be/abc",
        "date": "24 Aug 2026",
    }
    await service._publish_result(staged)

    # Wait briefly for event pump
    await asyncio.sleep(0.05)
    task_pump.cancel()

    assert len(completed_events) == 1
    assert completed_events[0].task.status == DownloadStatus.COMPLETED
    saved_items = metadata_repo.load()
    assert "video.mp4" in saved_items
    assert saved_items["video.mp4"]["platform"] == "YouTube"


@pytest.mark.anyio
async def test_download_service_publish_android(tmp_path):
    bus = EventBus()
    bus.attach_loop(asyncio.get_running_loop())
    task_pump = asyncio.create_task(bus.pump())

    staging_dir = tmp_path / "staging"
    staging_dir.mkdir(parents=True, exist_ok=True)

    media_store = MagicMock()
    media_store.available = True
    save_res = MagicMock()
    save_res.success = True
    save_res.display_name = "android_vid.mp4"
    save_res.content_uri = "content://media/external/video/1"
    save_res.mime_type = "video/mp4"
    save_res.relative_path = "Movies/Vidsaver"
    save_res.size = 5000
    media_store.save_video = AsyncMock(return_value=save_res)

    metadata_repo = MetadataRepository(str(tmp_path / "metadata.json"))
    paths = PlatformPaths(
        is_android_device=True,
        metadata_path=str(tmp_path / "metadata.json"),
        staging_dir=str(staging_dir),
        download_dir=str(tmp_path / "downloads"),
        cookies_path=str(tmp_path / "cookies.txt"),
    )
    service = DownloadService(bus, media_store, metadata_repo, paths)

    staging_file = staging_dir / "temp_video.mp4"
    staging_file.write_text("temp")

    service.active_task = DownloadTask(id="2", url="https://instagram.com/p/123")

    completed_events = []
    bus.subscribe(DownloadCompleted, lambda e: completed_events.append(e))

    staged = {
        "paths": [str(staging_file)],
        "platform": "Instagram",
        "url": "https://instagram.com/p/123",
        "date": "24 Aug 2026",
    }
    await service._publish_result(staged)

    await asyncio.sleep(0.05)
    task_pump.cancel()

    assert len(completed_events) == 1
    saved_items = metadata_repo.load()
    assert "android_vid.mp4" in saved_items
    assert saved_items["android_vid.mp4"]["content_uri"] == "content://media/external/video/1"
