from dataclasses import dataclass, field, replace


class DownloadStatus:
    QUEUED = "queued"
    FETCHING = "fetching"
    DOWNLOADING = "downloading"
    PUBLISHING = "publishing"
    COMPLETED = "completed"
    FAILED = "failed"

    ALL = (QUEUED, FETCHING, DOWNLOADING, PUBLISHING, COMPLETED, FAILED)

    @classmethod
    def is_terminal(cls, status: str) -> bool:
        return status in (cls.COMPLETED, cls.FAILED)


@dataclass(frozen=True)
class DownloadTask:
    id: str
    url: str
    platform: str = "Video"
    title: str = ""
    status: str = DownloadStatus.QUEUED

    progress: float = 0.0
    speed: str = ""
    eta: str = ""
    message: str = ""

    file_names: tuple[str, ...] = field(default_factory=tuple)
    total_size: int = 0

    content_uri: str = ""
    error: str = ""

    def with_status(self, status: str, **changes) -> "DownloadTask":
        return replace(self, status=status, **changes)

    def snapshot(self) -> "DownloadTask":
        return self
