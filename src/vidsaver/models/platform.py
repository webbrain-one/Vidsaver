from dataclasses import dataclass

import flet as ft


@dataclass(frozen=True)
class Platform:
    name: str
    domains: tuple[str, ...]
    icon: str
    color: str
    chip_color: str
    show_in_supported_list: bool = True


PLATFORMS: tuple[Platform, ...] = (
    Platform(
        "TikTok",
        ("tiktok.com", "vm.tiktok.com", "vt.tiktok.com"),
        ft.Icons.MUSIC_NOTE,
        "#880E4F",
        "#F8BBD0",
    ),
    Platform("Instagram", ("instagram.com",), ft.Icons.CAMERA_ALT_OUTLINED, "#6A1B9A", "#E1BEE7"),
    Platform(
        "YouTube", ("youtube.com", "youtu.be"), ft.Icons.PLAY_CIRCLE_OUTLINE, "#C62828", "#FFCDD2"
    ),
    Platform("Twitter/X", ("twitter.com", "x.com"), ft.Icons.ALTERNATE_EMAIL, "#37474F", "#CFD8DC"),
    Platform(
        "Facebook", ("facebook.com", "fb.com"), ft.Icons.THUMB_UP_OFF_ALT, "#1565C0", "#BBDEFB"
    ),
)

GENERIC_PLATFORM = Platform("Video", (), ft.Icons.VIDEO_FILE_OUTLINED, "#1565C0", "#BBDEFB", False)

PLATFORMS_BY_NAME = {platform.name: platform for platform in PLATFORMS}

ALL_PLATFORMS: tuple[Platform, ...] = (*PLATFORMS, GENERIC_PLATFORM)


def platform_by_name(name: str) -> Platform:
    return PLATFORMS_BY_NAME.get(name, GENERIC_PLATFORM)


def is_video_url(text: str) -> bool:
    if not text:
        return False
    value = text.strip()
    if not value.startswith(("http://", "https://")):
        return False
    lowered = value.lower()
    return any(domain in lowered for platform in ALL_PLATFORMS for domain in platform.domains)


def detect_platform(url: str) -> str:
    lowered = (url or "").lower()
    for platform in PLATFORMS:
        if any(domain in lowered for domain in platform.domains):
            return platform.name
    return GENERIC_PLATFORM.name
