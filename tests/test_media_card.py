from vidsaver.models.download import DownloadStatus, DownloadTask
from vidsaver.models.media import MediaItem
from vidsaver.ui.components.media_card import download_progress_card, media_card
from vidsaver.ui.theme import DARK, LIGHT


def test_media_card_creation():
    item = MediaItem(
        key="clip.mp4",
        platform="TikTok",
        url="https://tiktok.com/@test/1",
        date_label="24 Aug 2026",
        size=1048576,
    )
    card = media_card(DARK, item, on_play=lambda i: None, on_delete=lambda i: None)
    assert card.bgcolor == DARK.surface_base

    card_light = media_card(LIGHT, item, on_play=lambda i: None)
    assert card_light.bgcolor == LIGHT.surface_base


def test_download_progress_card_creation():
    for status in DownloadStatus.ALL:
        task = DownloadTask(
            id="1",
            url="https://youtu.be/123",
            platform="YouTube",
            status=status,
            progress=0.5,
            speed="1 MB/s",
            eta="00:05",
            message="Processing...",
        )
        card = download_progress_card(DARK, task)
        assert card.bgcolor == DARK.surface_elevated
