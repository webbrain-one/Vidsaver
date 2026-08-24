from unittest.mock import AsyncMock

import pytest

from vidsaver.services.clipboard_service import ClipboardService


@pytest.mark.anyio
async def test_clipboard_service_filters_non_video_url():
    service = ClipboardService()
    service._clipboard = AsyncMock()
    service._clipboard.get = AsyncMock(return_value="https://example.com/not-supported")

    assert await service.get_text() == "https://example.com/not-supported"
    assert await service.get_video_url() == ""


@pytest.mark.anyio
async def test_clipboard_service_accepts_valid_video_url():
    service = ClipboardService()
    service._clipboard = AsyncMock()
    service._clipboard.get = AsyncMock(return_value=" https://www.tiktok.com/@user/video/12345 ")

    assert await service.get_text() == "https://www.tiktok.com/@user/video/12345"
    assert await service.get_video_url() == "https://www.tiktok.com/@user/video/12345"


@pytest.mark.anyio
async def test_clipboard_service_handles_errors_gracefully():
    service = ClipboardService()
    service._clipboard = AsyncMock()
    service._clipboard.get = AsyncMock(side_effect=RuntimeError("Clipboard unavailable"))

    assert await service.get_text() == ""
    assert await service.get_video_url() == ""
