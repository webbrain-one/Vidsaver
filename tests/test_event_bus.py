import asyncio
from dataclasses import dataclass

from vidsaver.core.event_bus import EventBus
from vidsaver.core.events import AppEvent, LibraryChanged


@dataclass(frozen=True)
class Done(AppEvent):
    reason: str


def test_subscribe_and_receive_on_ui_loop():
    async def scenario():
        bus = EventBus()
        bus.attach_loop(asyncio.get_running_loop())
        received: list[LibraryChanged] = []
        unsubscribe = bus.subscribe(LibraryChanged, received.append)

        bus.publish(LibraryChanged("test"))
        await bus.pump_once()
        assert len(received) == 1
        assert received[0].reason == "test"

        unsubscribe()
        bus.publish(LibraryChanged("after"))
        await bus.pump_once()
        assert len(received) == 1

    asyncio.run(scenario())


def test_publish_from_worker_thread_is_buffered():
    async def scenario():
        bus = EventBus()
        bus.attach_loop(asyncio.get_running_loop())

        import threading

        def worker():
            bus.publish(Done("from-thread"))

        thread = threading.Thread(target=worker)
        thread.start()
        thread.join()

        received: list[Done] = []
        bus.subscribe(Done, received.append)
        await bus.pump_once()
        assert len(received) == 1 and received[0].reason == "from-thread"

    asyncio.run(scenario())


def test_handler_exception_does_not_kill_pump():
    async def scenario():
        bus = EventBus()
        bus.attach_loop(asyncio.get_running_loop())
        received: list[LibraryChanged] = []

        def bad(_event):
            raise RuntimeError("boom")

        bus.subscribe(LibraryChanged, bad)
        bus.subscribe(LibraryChanged, received.append)
        bus.publish(LibraryChanged("x"))
        await bus.pump_once()
        assert len(received) == 1

    asyncio.run(scenario())
