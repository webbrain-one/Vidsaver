from dataclasses import dataclass, field


@dataclass(frozen=True)
class MediaItem:
    key: str
    platform: str = "Video"
    url: str = ""
    date_label: str = ""
    created_at: float = 0.0

    source_path: str = ""
    content_uri: str = ""
    display_name: str = ""
    mime_type: str = ""
    relative_path: str = ""
    size: int = 0

    def __post_init__(self):
        if not self.display_name:
            object.__setattr__(self, "display_name", self.key)

    @property
    def title(self) -> str:
        name = self.display_name or self.key
        stem = name.rsplit(".", 1)[0] if "." in name else name
        return stem or name

    @property
    def playable_uri(self) -> str:
        return self.content_uri or self.source_path

    @property
    def size_label(self) -> str:
        if not self.size:
            return ""
        return f"{self.size / (1024 * 1024):.1f} MB"

    def to_record(self) -> dict:
        return {
            "platform": self.platform,
            "url": self.url,
            "date": self.date_label,
            "created_at": self.created_at,
            "source_path": self.source_path,
            "content_uri": self.content_uri,
            "display_name": self.display_name,
            "mime_type": self.mime_type,
            "relative_path": self.relative_path,
            "size": self.size,
        }

    @classmethod
    def from_record(cls, key: str, record: dict) -> "MediaItem":
        record = record or {}
        return cls(
            key=key,
            platform=str(record.get("platform") or "Video"),
            url=str(record.get("url") or ""),
            date_label=str(record.get("date") or ""),
            created_at=_as_float(record.get("created_at")),
            source_path=str(record.get("source_path") or record.get("file_path") or ""),
            content_uri=str(record.get("content_uri") or ""),
            display_name=str(record.get("display_name") or key),
            mime_type=str(record.get("mime_type") or ""),
            relative_path=str(record.get("relative_path") or ""),
            size=_as_int(record.get("size")),
        )


def _as_float(value) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _as_int(value) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def normalize_store_video(video: dict) -> dict:
    """Normalize a MediaStore list/get_assets payload into a plain dict."""
    video = video or {}
    return {
        "content_uri": str(video.get("content_uri") or ""),
        "display_name": str(video.get("display_name") or ""),
        "mime_type": str(video.get("mime_type") or "video/mp4"),
        "relative_path": str(video.get("relative_path") or ""),
        "size": _as_int(video.get("size")),
        "date_added": _as_float(video.get("date_added")),
        "date_modified": _as_float(video.get("date_modified")),
    }
