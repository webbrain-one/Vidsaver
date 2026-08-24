class VidsaverError(Exception):
    user_message = "Something went wrong."

    def __init__(self, detail: str = "", user_message: str | None = None):
        super().__init__(detail or self.user_message)
        self.detail = detail
        if user_message:
            self.user_message = user_message


class InvalidUrlError(VidsaverError):
    user_message = "Please enter a valid video link."


class UnsupportedPlatformError(VidsaverError):
    user_message = "Not a recognized or supported video link."


class NetworkError(VidsaverError):
    user_message = "Network problem. Check your connection and try again."


class DownloadError(VidsaverError):
    user_message = "The video could not be downloaded."


class MediaStoreError(VidsaverError):
    user_message = "Saving to the Gallery failed."


class PermissionDeniedError(VidsaverError):
    user_message = "Media access is required. Allow it in Settings to manage downloads."


class StorageError(VidsaverError):
    user_message = "The file could not be stored on this device."


class MetadataError(VidsaverError):
    user_message = "Saved download details could not be read."


def map_ytdlp_error(exc: Exception) -> VidsaverError:
    detail = str(exc) or exc.__class__.__name__
    lowered = detail.lower()

    network_markers = (
        "timed out",
        "timeout",
        "temporary failure",
        "name or service not known",
        "getaddrinfo",
        "connection reset",
        "connection refused",
        "network",
        "no internet",
        "unreachable",
        "ssl",
        "certificate verify",
    )
    if isinstance(exc, __import__("yt_dlp").utils.DownloadError):
        for marker in network_markers:
            if marker in lowered:
                return NetworkError(detail)
        if "unsupported url" in lowered:
            return UnsupportedPlatformError(detail)
        if "sign in" in lowered or "login" in lowered or "cookies" in lowered:
            return DownloadError(
                detail,
                "This video requires login access. Fresh cookies may be needed.",
            )
        if "private" in lowered or "unavailable" in lowered or "removed" in lowered:
            return DownloadError(detail, "This video is unavailable or private.")
        return DownloadError(detail)
    if isinstance(exc, (ConnectionError, TimeoutError)):
        return NetworkError(detail)
    return DownloadError(detail)


INSTAGRAM_OUTPUT_HINT = (
    "No video file was saved. Instagram may require fresh cookies, "
    "login access, or the link may not contain a downloadable video."
)

COOKIES_MISSING_MESSAGE = "'cookies.txt' file missing!"
