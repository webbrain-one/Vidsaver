import os

import flet as ft

from vidsaver.config.constants import (
    ANDROID_STAGING_DIRNAME,
    COOKIES_FILENAME,
    data_directory,
    default_download_directory,
    fallback_temp_directory,
)


def is_android(page: ft.Page) -> bool:
    platform = getattr(page, "platform", None)
    platform_value = getattr(platform, "value", platform)
    return platform == ft.PagePlatform.ANDROID or platform_value == "android"


class PlatformPaths:
    def __init__(
        self,
        *,
        is_android_device: bool,
        metadata_path: str,
        staging_dir: str,
        download_dir: str,
        cookies_path: str,
    ):
        self.is_android_device = is_android_device
        self.metadata_path = metadata_path
        self.staging_dir = staging_dir
        self.download_dir = download_dir
        self.cookies_path = cookies_path


def find_cookies_path(package_dir: str) -> str:
    candidates = [
        os.path.join(package_dir, COOKIES_FILENAME),
        os.path.join(os.path.dirname(package_dir), COOKIES_FILENAME),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", COOKIES_FILENAME),
        os.path.join(os.getcwd(), "src", COOKIES_FILENAME),
        os.path.join(os.getcwd(), COOKIES_FILENAME),
    ]
    for candidate in candidates:
        norm = os.path.abspath(candidate)
        if os.path.isfile(norm):
            return norm
    return os.path.join(package_dir, COOKIES_FILENAME)


async def resolve_paths(package_dir: str, page: ft.Page | None) -> PlatformPaths:
    android = bool(page and is_android(page))
    metadata_path = os.path.join(data_directory(), "metadata.json")

    if android:
        try:
            if hasattr(ft, "StoragePaths"):
                sp = ft.StoragePaths()
                temp_dir = await sp.get_temporary_directory()
            elif hasattr(page, "storage_paths"):
                temp_dir = await page.storage_paths.get_temporary_directory()
            else:
                temp_dir = fallback_temp_directory()
        except Exception:
            temp_dir = fallback_temp_directory()
        staging_dir = os.path.join(temp_dir, ANDROID_STAGING_DIRNAME)
        download_dir = staging_dir
    else:
        staging_dir = os.path.join(fallback_temp_directory(), ANDROID_STAGING_DIRNAME)
        download_dir = default_download_directory()

    os.makedirs(os.path.dirname(metadata_path) or ".", exist_ok=True)
    if not android:
        os.makedirs(download_dir, exist_ok=True)

    cookies_path = find_cookies_path(package_dir)
    return PlatformPaths(
        is_android_device=android,
        metadata_path=metadata_path,
        staging_dir=staging_dir,
        download_dir=download_dir,
        cookies_path=cookies_path,
    )
