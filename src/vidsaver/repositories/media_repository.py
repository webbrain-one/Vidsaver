import os
import time
from datetime import datetime

from vidsaver.config.constants import VIDEO_EXTENSIONS
from vidsaver.models.media import MediaItem, normalize_store_video


def is_video_file(name: str) -> bool:
    return bool(name) and name.lower().endswith(VIDEO_EXTENSIONS)


def merge_store_inventory(
    records: dict[str, dict],
    store_videos: list[dict],
    *,
    prune_missing: bool = True,
) -> tuple[dict[str, dict], bool]:
    """Merge MediaStore inventory into metadata records (MediaStore wins).

    Returns ``(records, changed)``. Enrichment fields (platform, url, date)
    are preserved; missing records are synthesized from the inventory and
    records that point at MediaStore items no longer present are pruned.
    """
    normalized = [normalize_store_video(video) for video in store_videos or []]
    by_name = {v["display_name"]: v for v in normalized if v["display_name"]}

    merged: dict[str, dict] = {}
    changed = False

    for name, video in by_name.items():
        existing = records.get(name, {})
        created_at = video.get("date_added") or video.get("date_modified") or time.time()
        restored = {
            **existing,
            "platform": existing.get("platform") or "Video",
            "url": existing.get("url") or "",
            "date": existing.get("date")
            or datetime.fromtimestamp(created_at).strftime("%d %b %Y"),
            "created_at": existing.get("created_at") or created_at,
            "content_uri": video["content_uri"],
            "display_name": name,
            "mime_type": video["mime_type"],
            "relative_path": video["relative_path"],
            "size": video["size"] or existing.get("size") or 0,
        }
        if records.get(name) != restored:
            changed = True
        merged[name] = restored

    for key, record in records.items():
        if key in by_name:
            continue
        if record.get("content_uri") and prune_missing:
            changed = True
            continue
        merged[key] = record

    return merged, changed


def sort_items(items: list[MediaItem]) -> list[MediaItem]:
    def sort_key(item: MediaItem):
        if item.created_at:
            return item.created_at
        if item.source_path and os.path.exists(item.source_path):
            try:
                return os.path.getmtime(item.source_path)
            except OSError:
                return 0.0
        return 0.0

    return sorted(items, key=sort_key, reverse=True)


def load_items_from_records(records: dict[str, dict]) -> list[MediaItem]:
    items = [
        MediaItem.from_record(key, record)
        for key, record in records.items()
        if is_video_file(key)
    ]
    return sort_items(items)
