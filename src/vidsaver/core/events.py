from dataclasses import dataclass, field

from vidsaver.models.download import DownloadTask
from vidsaver.models.media import MediaItem


@dataclass(frozen=True)
class AppEvent:
    pass


@dataclass(frozen=True)
class DownloadQueued(AppEvent):
    task: DownloadTask


@dataclass(frozen=True)
class DownloadStarted(AppEvent):
    task: DownloadTask


@dataclass(frozen=True)
class DownloadProgress(AppEvent):
    task: DownloadTask


@dataclass(frozen=True)
class DownloadPublishing(AppEvent):
    task: DownloadTask


@dataclass(frozen=True)
class DownloadCompleted(AppEvent):
    task: DownloadTask
    items: tuple[MediaItem, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class DownloadFailed(AppEvent):
    task: DownloadTask


@dataclass(frozen=True)
class MediaSaved(AppEvent):
    item: MediaItem


@dataclass(frozen=True)
class MediaDeleted(AppEvent):
    key: str


@dataclass(frozen=True)
class LibraryChanged(AppEvent):
    reason: str = "update"


@dataclass(frozen=True)
class NavigationChanged(AppEvent):
    route: str


@dataclass(frozen=True)
class ThemeChanged(AppEvent):
    mode: str


@dataclass(frozen=True)
class NotifyUser(AppEvent):
    message: str
    is_error: bool = False
