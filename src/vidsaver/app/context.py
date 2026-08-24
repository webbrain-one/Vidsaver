import asyncio
import os

from vidsaver.config.constants import SETTINGS_FILENAME, data_directory
from vidsaver.config.settings import AppSettings, SettingsRepository
from vidsaver.core.event_bus import EventBus
from vidsaver.repositories.metadata_repository import MetadataRepository
from vidsaver.services.clipboard_service import ClipboardService
from vidsaver.services.download_service import DownloadService
from vidsaver.services.media_store_service import create_media_store_service
from vidsaver.services.metadata_service import MetadataService
from vidsaver.services.platform_service import PlatformPaths, resolve_paths

APP_ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class AppContext:
    """Owns shared application state and services. Created once per app start."""

    def __init__(self, page):
        self.page = page
        self.bus = EventBus()
        self.settings_repo = SettingsRepository(os.path.join(data_directory(), SETTINGS_FILENAME))
        self.settings: AppSettings = self.settings_repo.load()

        self.paths: PlatformPaths | None = None
        self.media_store = None
        self.metadata: MetadataService | None = None
        self.clipboard = ClipboardService()
        self.download_service: DownloadService | None = None

    async def initialize(self) -> None:
        self.paths = await resolve_paths(APP_ROOT_DIR, self.page)

        media_store = create_media_store_service(self.paths.is_android_device)
        if not media_store.initialize(self.page):
            print(f"[VidSaver] MediaStore unavailable: {media_store.init_error}")
        elif self.paths.is_android_device:
            try:
                status = await asyncio.wait_for(media_store.check_permissions(), timeout=2.0)
                if status is not None and not getattr(status, "all_granted", True):
                    status = await asyncio.wait_for(media_store.request_permissions(), timeout=2.0)
                    if status is not None and not getattr(status, "all_granted", False):
                        media_store.available = False
                        print("[VidSaver] Media permissions were not granted.")
            except TimeoutError:
                pass
            except Exception as exc:
                print(f"[VidSaver] Permissions check error: {exc}")
        self.media_store = media_store

        repository = MetadataRepository(self.paths.metadata_path)
        self.metadata = MetadataService(repository, self.bus)
        self.download_service = DownloadService(self.bus, media_store, repository, self.paths)

    def apply_theme_mode(self, mode: str, persist: bool = True) -> None:
        from vidsaver.core.events import ThemeChanged
        from vidsaver.ui.theme import theme_mode_from_setting

        self.settings.theme_mode = mode if mode in ("system", "light", "dark") else "system"
        if persist:
            self.settings_repo.save(self.settings)
        self.page.theme_mode = theme_mode_from_setting(self.settings.theme_mode)
        self.bus.publish(ThemeChanged(self.settings.theme_mode))

    def save_settings(self) -> None:
        self.settings_repo.save(self.settings)


def run_bus(context: AppContext) -> None:
    loop = asyncio.get_running_loop()
    context.bus.attach_loop(loop)
    loop.create_task(context.bus.pump())


__all__ = ["AppContext", "run_bus"]
