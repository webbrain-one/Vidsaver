import json

import pytest

from vidsaver.core.errors import MetadataError
from vidsaver.models.media import MediaItem
from vidsaver.repositories.metadata_repository import MetadataRepository, normalize_record


def make_item(key="clip.mp4", **overrides):
    fields = dict(
        key=key,
        platform="TikTok",
        url=f"https://tiktok.com/{key}",
        date_label="01 Jan 2026",
        created_at=100.0,
        source_path=f"/tmp/{key}",
    )
    fields.update(overrides)
    return MediaItem(**fields)


def test_upsert_and_load_roundtrip(tmp_path):
    repo = MetadataRepository(tmp_path / "meta.json")
    repo.upsert_item(make_item())
    records = repo.load()
    assert list(records) == ["clip.mp4"]
    record = records["clip.mp4"]
    assert record["platform"] == "TikTok"
    assert record["source_path"] == "/tmp/clip.mp4"
    item = repo.get("clip.mp4")
    assert item.title == "clip"
    assert item.playable_uri == "/tmp/clip.mp4"


def test_schema_marker_written_and_ignored_as_item(tmp_path):
    path = tmp_path / "meta.json"
    repo = MetadataRepository(path)
    repo.upsert_item(make_item("a.mp4"))
    raw = json.loads(path.read_text(encoding="utf-8"))
    assert raw["_schema"] == 2
    keys = list(repo.load())
    assert "_schema" not in keys and keys == ["a.mp4"]


def test_legacy_file_path_field_migrates(tmp_path):
    path = tmp_path / "meta.json"
    path.write_text(
        json.dumps({"old.mp4": {"file_path": "/data/old.mp4", "date": "yesterday"}}),
        encoding="utf-8",
    )
    repo = MetadataRepository(path)
    item = repo.get("old.mp4")
    assert item.source_path == "/data/old.mp4"
    assert item.date_label == "yesterday"


def test_normalize_preserves_unknown_fields():
    normalized = normalize_record({"custom_future_field": 42})
    assert normalized["custom_future_field"] == 42
    assert "file_path" not in normalized


def test_corrupt_json_raises_metadata_error(tmp_path):
    path = tmp_path / "meta.json"
    path.write_text("{not valid json", encoding="utf-8")
    with pytest.raises(MetadataError):
        MetadataRepository(path).load()


def test_remove_key(tmp_path):
    repo = MetadataRepository(tmp_path / "meta.json")
    repo.upsert_item(make_item("a.mp4"))
    repo.remove_key("a.mp4")
    assert repo.load() == {}
