import dataclasses

import pytest

from vidsaver.models.platform import (
    ALL_PLATFORMS,
    GENERIC_PLATFORM,
    PLATFORMS,
    detect_platform,
    is_video_url,
)


def test_is_video_url_requires_known_domain():
    assert is_video_url("https://www.tiktok.com/@user/video/1")
    assert is_video_url("https://youtu.be/abc123")
    assert not is_video_url("https://example.com/video.mp4")
    assert not is_video_url("hello world")
    assert not is_video_url("")


def test_detect_platform_matches_domains():
    assert detect_platform("https://www.instagram.com/reel/abc123/") == "Instagram"
    assert detect_platform("https://x.com/user/status/1") == "Twitter/X"


def test_detect_platform_falls_back_to_generic():
    assert detect_platform("https://some-unknown-site.com/watch?v=1") == GENERIC_PLATFORM.name
    assert GENERIC_PLATFORM.show_in_supported_list is False


def test_platform_registry_has_unique_names():
    names = [p.name for p in PLATFORMS]
    assert len(names) == len(set(names))
    assert all(p.domains for p in PLATFORMS)


def test_all_platforms_contains_registry_and_generic():
    assert len(ALL_PLATFORMS) == len(PLATFORMS) + 1


def test_platform_is_frozen():
    platform = PLATFORMS[0]
    with pytest.raises(dataclasses.FrozenInstanceError):
        platform.name = "x"
