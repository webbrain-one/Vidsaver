import flet as ft

from vidsaver.models.platform import is_video_url


class ClipboardService:
    """Thin wrapper around the Flet clipboard with URL sniffing."""

    def __init__(self):
        self._clipboard = ft.Clipboard()

    async def get_text(self) -> str:
        try:
            clip = await self._clipboard.get()
            return (clip or "").strip()
        except Exception:
            return ""

    async def get_video_url(self) -> str:
        text = await self.get_text()
        return text if is_video_url(text) else ""
