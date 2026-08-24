import asyncio
import queue
import threading
from collections import defaultdict
from collections.abc import Callable
from typing import Any


class EventBus:
    """Thread-safe publish / single-consumer dispatch event bus.

    Publishers may be worker threads; every subscriber handler runs on the UI
    event loop once :meth:`attach_loop` has been called with that loop.
    """

    def __init__(self):
        self._handlers: dict[type, list[Callable[[Any], None]]] = defaultdict(list)
        self._lock = threading.Lock()
        self._loop: asyncio.AbstractEventLoop | None = None
        self._pending: queue.SimpleQueue = queue.SimpleQueue()

    def attach_loop(self, loop: asyncio.AbstractEventLoop) -> None:
        self._loop = loop
        self._async_queue: asyncio.Queue = asyncio.Queue()
        while True:
            try:
                event = self._pending.get_nowait()
            except queue.Empty:
                break
            self._async_queue.put_nowait(event)

    def publish(self, event) -> None:
        if self._loop is None or not hasattr(self, "_async_queue"):
            self._pending.put(event)
            return
        try:
            running = asyncio.get_running_loop()
        except RuntimeError:
            running = None
        if running is self._loop:
            self._async_queue.put_nowait(event)
        else:
            self._loop.call_soon_threadsafe(self._async_queue.put_nowait, event)

    def subscribe(self, event_type: type, handler: Callable[[Any], None]) -> Callable[[], None]:
        with self._lock:
            self._handlers[event_type].append(handler)

        def unsubscribe():
            with self._lock:
                handlers = self._handlers.get(event_type)
                if handlers and handler in handlers:
                    handlers.remove(handler)

        return unsubscribe

    def listener_count(self, event_type: type) -> int:
        return len(self._handlers.get(event_type, ()))

    async def pump(self) -> None:
        while True:
            await self.pump_once()

    async def pump_once(self) -> None:
        event = await self._async_queue.get()
        for handler in tuple(self._handlers.get(type(event), ())):
            try:
                handler(event)
            except Exception as exc:
                print(f"[Vidsaver] event handler error ({type(event).__name__}): {exc}")
