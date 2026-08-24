import flet as ft

from vidsaver.config.constants import ALBUM


class _BaseMediaStoreService:
    available: bool = False
    init_error: str = ""

    def initialize(self, page: ft.Page) -> bool:
        return True

    async def save_video(self, file_path: str, file_name: str):
        raise NotImplementedError

    async def list_videos(self, album: str = ALBUM) -> list[dict]:
        return []

    async def delete_video(self, content_uri: str) -> bool:
        return False

    async def check_permissions(self):
        return None

    async def request_permissions(self):
        return None


class NullMediaStoreService(_BaseMediaStoreService):
    """No-op implementation used on desktop platforms."""


class AndroidMediaStoreService(_BaseMediaStoreService):
    """The only layer that talks to flet-media-scanner directly."""

    def __init__(self):
        self._scanner = None

    def initialize(self, page: ft.Page) -> bool:
        try:
            from flet_media_scanner import MediaScanner

            self._scanner = MediaScanner()
            page.services.append(self._scanner)
            self.available = True
            self.init_error = ""
            print("[VidSaver] MediaStore service initialized")
        except Exception as exc:
            self._scanner = None
            self.available = False
            self.init_error = str(exc)
            print(f"[VidSaver] MediaStore service init failed: {exc}")
        return self.available

    @property
    def scanner(self):
        return self._scanner

    async def check_permissions(self):
        if self._scanner is None:
            return None
        try:
            return await self._scanner.check_permissions()
        except Exception as exc:
            print(f"[VidSaver] check_permissions failed: {exc}")
            return None

    async def request_permissions(self):
        if self._scanner is None:
            return None
        try:
            return await self._scanner.request_permissions()
        except Exception as exc:
            print(f"[VidSaver] request_permissions failed: {exc}")
            return None

    async def save_video(self, file_path: str, file_name: str):
        if self._scanner is None:
            from flet_media_scanner.media_scanner import SaveResult

            return SaveResult(
                error=self.init_error or "MediaStore service is not available."
            )
        return await self._scanner.save_video(file_path, file_name=file_name, album=ALBUM)

    async def list_videos(self, album: str = ALBUM) -> list[dict]:
        if self._scanner is None:
            return []
        try:
            return await self._scanner.list_videos(album=album)
        except Exception as exc:
            print(f"[VidSaver] list_videos failed: {exc}")
            return []

    async def delete_video(self, content_uri: str) -> bool:
        if self._scanner is None or not content_uri:
            return False
        try:
            return await self._scanner.delete_video(content_uri)
        except Exception as exc:
            print(f"[VidSaver] delete_video failed: {exc}")
            return False


def create_media_store_service(is_android_device: bool) -> _BaseMediaStoreService:
    return AndroidMediaStoreService() if is_android_device else NullMediaStoreService()
