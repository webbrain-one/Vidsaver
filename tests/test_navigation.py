from unittest.mock import MagicMock

from vidsaver.app.router import Route
from vidsaver.ui.navigation import _get_selected_route, navigation_bar_for, navigation_rail_for


def test_get_selected_route_from_event_data():
    class DummyEvent:
        def __init__(self, data):
            self.data = str(data)

    assert _get_selected_route(DummyEvent(0)) == Route.HOME
    assert _get_selected_route(DummyEvent(1)) == Route.DOWNLOADS
    assert _get_selected_route(DummyEvent(2)) == Route.SETTINGS
    assert _get_selected_route(DummyEvent(99)) == Route.HOME


def test_get_selected_route_fallback_to_control():
    class DummyEvent:
        data = None
        control = MagicMock()

    DummyEvent.control.selected_index = 1
    assert _get_selected_route(DummyEvent()) == Route.DOWNLOADS

    DummyEvent.control.selected_index = 2
    assert _get_selected_route(DummyEvent()) == Route.SETTINGS


def test_navigation_builders():
    selected = []
    bar = navigation_bar_for(Route.HOME, lambda r: selected.append(r))
    assert bar.selected_index == 0

    rail = navigation_rail_for(Route.DOWNLOADS, lambda r: selected.append(r))
    assert rail.selected_index == 1
