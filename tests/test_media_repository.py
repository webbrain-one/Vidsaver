from vidsaver.models.media import MediaItem, normalize_store_video
from vidsaver.repositories.media_repository import (
    is_video_file,
    load_items_from_records,
    merge_store_inventory,
    sort_items,
)


def make_record(key, **extra):
    base = {
        "platform": "YouTube",
        "url": f"https://yt.test/{key}",
        "date": "01 Jan 2026",
        "created_at": 10.0,
        "content_uri": "",
        "source_path": f"/tmp/{key}",
        "display_name": key,
    }
    base.update(extra)
    return {key: base}


def make_store_video(name, uri="content://x", **extra):
    return {
        "content_uri": uri,
        "display_name": name,
        "mime_type": "video/mp4",
        "relative_path": "Movies/Vidsaver",
        "size": 1024,
        "date_added": 50.0,
        **extra,
    }


def test_normalize_store_video_maps_fields():
    video = {
        "content_uri": "content://x",
        "display_name": "v.mp4",
        "mime_type": "video/mp4",
        "relative_path": "Movies/Vidsaver",
        "size": "2048",
        "date_added": 5,
        "date_modified": None,
    }
    normalized = normalize_store_video(video)
    assert normalized["display_name"] == "v.mp4"
    assert normalized["relative_path"] == "Movies/Vidsaver"
    assert normalized["size"] == 2048
    assert normalized["date_added"] == 5.0
    assert normalized["date_modified"] == 0.0


def test_merge_keeps_enrichment_and_store_wins_uri():
    records = make_record("keep.mp4", content_uri="content://old", custom="enriched")
    store_videos = [make_store_video("keep.mp4", uri="content://new")]
    merged, changed = merge_store_inventory(records, store_videos)
    record = merged["keep.mp4"]
    assert record["content_uri"] == "content://new"
    assert record["custom"] == "enriched"
    assert record["url"] == "https://yt.test/keep.mp4"
    assert changed is True


def test_merge_prunes_missing_android_records():
    records = make_record("gone.mp4", content_uri="content://deleted")
    merged, changed = merge_store_inventory(records, [], prune_missing=True)
    assert "gone.mp4" not in merged
    assert changed is True


def test_merge_desktop_records_survive_empty_inventory():
    records = make_record("local.mp4")  # no content_uri
    merged, _changed = merge_store_inventory(records, [])
    assert "local.mp4" in merged


def test_merge_synthesizes_missing_records_from_inventory():
    merged, changed = merge_store_inventory({}, [make_store_video("fresh.mp4")])
    assert "fresh.mp4" in merged
    assert merged["fresh.mp4"]["content_uri"] == "content://x"
    assert changed is True


def test_sort_items_newest_first(tmp_path):
    old_file = tmp_path / "old.mp4"
    new_file = tmp_path / "new.mp4"
    old_file.write_text("x")
    new_file.write_text("x")
    import os

    os.utime(old_file, (1, 1))
    items = [
        MediaItem(key=old_file.name, source_path=str(old_file)),
        MediaItem(key=new_file.name, source_path=str(new_file)),
    ]
    ordered = sort_items(items)
    assert ordered[0].key == new_file.name


def test_load_items_filters_non_video_and_sorts():
    records = {
        "song.mp3": {"source_path": "/m/song.mp3"},
        "vid.mp4": {"source_path": "/m/vid.mp4", "created_at": 7.0},
        "old.avi": {"source_path": "/m/old.avi", "created_at": 99.0},
    }
    keys = [i.key for i in load_items_from_records(records)]
    assert "song.mp3" not in keys
    assert keys[0] == "old.avi"


def test_is_video_file_case_insensitive():
    assert is_video_file("Movie.MP4")
    assert is_video_file("clip.webm")
    assert not is_video_file("notes.txt")
