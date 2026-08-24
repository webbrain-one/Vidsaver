from yt_dlp.utils import DownloadError as YtdlpDownloadError

from vidsaver.core.errors import (
    COOKIES_MISSING_MESSAGE,
    DownloadError,
    NetworkError,
    UnsupportedPlatformError,
    map_ytdlp_error,
)


def test_cookies_missing_message_is_exact():
    assert COOKIES_MISSING_MESSAGE == "'cookies.txt' file missing!"


def test_map_unsupported_url():
    err = map_ytdlp_error(YtdlpDownloadError("Unsupported URL: https://x.test/v"))
    assert isinstance(err, UnsupportedPlatformError)
    assert "supported" in err.user_message.lower()


def test_map_network_failure():
    err = map_ytdlp_error(YtdlpDownloadError("Connection reset by peer"))
    assert isinstance(err, NetworkError)


def test_map_private_video():
    err = map_ytdlp_error(YtdlpDownloadError("[youtube] abc: Private video"))
    assert isinstance(err, DownloadError)
    assert "private" in err.user_message.lower()


def test_map_login_required_mentions_cookies():
    err = map_ytdlp_error(YtdlpDownloadError("Sign in to confirm you're not a bot"))
    assert "cookie" in err.user_message.lower() or "login" in err.user_message.lower()


def test_map_http_403_keeps_detail():
    err = map_ytdlp_error(YtdlpDownloadError("HTTP Error 403: Forbidden"))
    assert "403" in str(err)


def test_map_generic_exception_falls_back_to_download_error():
    assert isinstance(map_ytdlp_error(ValueError("weird")), DownloadError)


def test_user_message_overridable():
    err = DownloadError("detail", "custom words")
    assert err.user_message == "custom words"
