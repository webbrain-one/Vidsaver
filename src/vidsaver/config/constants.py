import os
import tempfile

ALBUM = "Vidsaver"
METADATA_FILENAME = "metadata.json"
SETTINGS_FILENAME = "settings.json"
COOKIES_FILENAME = "cookies.txt"

ANDROID_STAGING_DIRNAME = "vidsaver-staging"

VIDEO_EXTENSIONS = (".mp4", ".mkv", ".mov", ".avi", ".webm", ".m4v", ".3gp")

SCHEMA_KEY = "_schema"
SCHEMA_VERSION = 2

PROGRESS_THROTTLE_SECONDS = 0.2
LIBRARY_REFRESH_DEBOUNCE_SECONDS = 1.0

WIDE_LAYOUT_BREAKPOINT = 800
RECENT_DOWNLOADS_COUNT = 3

APP_TITLE = "Vidsaver"


def data_directory() -> str:
    return os.environ.get("FLET_APP_STORAGE_DATA") or os.getcwd()


def default_download_directory() -> str:
    userprofile = os.environ.get("USERPROFILE")
    if userprofile:
        return os.path.join(userprofile, "Downloads", "VidSaver")
    return "./downloads"


def fallback_temp_directory() -> str:
    return tempfile.gettempdir()
