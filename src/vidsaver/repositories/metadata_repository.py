import json
import os
import threading

from vidsaver.config.constants import SCHEMA_KEY, SCHEMA_VERSION
from vidsaver.core.errors import MetadataError
from vidsaver.models.media import MediaItem


def normalize_record(record: dict) -> dict:
    """Coerce known fields to proper types while preserving unknown keys."""
    normalized = dict(record or {})
    normalized["platform"] = str(normalized.get("platform") or "Video")
    normalized["url"] = str(normalized.get("url") or "")
    normalized["date"] = str(normalized.get("date") or "")
    try:
        normalized["created_at"] = float(normalized.get("created_at") or 0.0)
    except (TypeError, ValueError):
        normalized["created_at"] = 0.0
    normalized["source_path"] = str(
        normalized.get("source_path") or normalized.get("file_path") or ""
    )
    normalized.pop("file_path", None)
    normalized["content_uri"] = str(normalized.get("content_uri") or "")
    normalized["display_name"] = str(normalized.get("display_name") or "")
    normalized["mime_type"] = str(normalized.get("mime_type") or "")
    normalized["relative_path"] = str(normalized.get("relative_path") or "")
    try:
        normalized["size"] = int(normalized.get("size") or 0)
    except (TypeError, ValueError):
        normalized["size"] = 0
    return normalized


class MetadataRepository:
    """JSON persistence for download metadata enrichment records.

    Schema v1 was a flat ``{name: record}`` mapping. Schema v2 keeps the same
    flat mapping with normalized records plus a reserved ``_schema`` marker so
    old entries keep working and nothing is ever dropped during migration.
    """

    def __init__(self, path: str):
        self.path = path

    def load(self) -> dict[str, dict]:
        raw = self._read_raw()
        records: dict[str, dict] = {}
        for key, value in raw.items():
            if key == SCHEMA_KEY or not isinstance(value, dict):
                continue
            records[str(key)] = normalize_record(value)
        return records

    def save(self, records: dict[str, dict]) -> None:
        payload = {SCHEMA_KEY: SCHEMA_VERSION}
        for key, record in records.items():
            if key == SCHEMA_KEY:
                continue
            payload[key] = normalize_record(record)
        directory = os.path.dirname(self.path)
        if directory:
            os.makedirs(directory, exist_ok=True)
        tmp_path = f"{self.path}.tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, self.path)

    def get(self, key: str) -> MediaItem | None:
        record = self.load().get(key)
        return MediaItem.from_record(key, record) if record else None

    def upsert_item(self, item: MediaItem) -> None:
        records = self.load()
        records[item.key] = {**records.get(item.key, {}), **item.to_record()}
        self.save(records)

    def remove_key(self, key: str) -> None:
        records = self.load()
        if key in records:
            del records[key]
            self.save(records)

    def _read_raw(self) -> dict:
        if not os.path.exists(self.path):
            return {}
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except (json.JSONDecodeError, OSError) as exc:
            print(f"[Vidsaver] metadata read failed ({exc}); starting from empty library")
            raise MetadataError(str(exc)) from exc


class _ThreadSafeMetadataRepository(MetadataRepository):
    def __init__(self, path: str):
        super().__init__(path)
        self._io_lock = threading.Lock()

    def load(self):
        with self._io_lock:
            return super().load()

    def save(self, records):
        with self._io_lock:
            super().save(records)
