import os

from vidsaver.core.errors import MediaStoreError
from vidsaver.core.event_bus import EventBus
from vidsaver.core.events import LibraryChanged, MediaDeleted
from vidsaver.models.media import MediaItem
from vidsaver.repositories.media_repository import load_items_from_records
from vidsaver.repositories.metadata_repository import MetadataRepository


class MetadataService:
    """UI-facing facade over metadata persistence and library queries."""

    def __init__(self, repository: MetadataRepository, bus: EventBus):
        self.repository = repository
        self.bus = bus

    def get_items(self) -> list[MediaItem]:
        return load_items_from_records(self.repository.load())

    def get_item(self, key: str) -> MediaItem | None:
        return self.repository.get(key)

    def upsert_item(self, item: MediaItem) -> None:
        self.repository.upsert_item(item)

    async def delete_item(self, item: MediaItem, media_store) -> bool:
        deleted = False
        if item.content_uri and getattr(media_store, "available", False):
            try:
                deleted = await media_store.delete_video(item.content_uri)
            except Exception as exc:
                raise MediaStoreError(str(exc)) from exc
        elif item.source_path:
            try:
                if os.path.exists(item.source_path):
                    os.remove(item.source_path)
                    deleted = True
            except OSError as exc:
                raise MediaStoreError(str(exc)) from exc
        else:
            deleted = not item.content_uri and not item.source_path

        if deleted:
            self.repository.remove_key(item.key)
            self.bus.publish(MediaDeleted(item.key))
            self.bus.publish(LibraryChanged("deleted"))
        return deleted
