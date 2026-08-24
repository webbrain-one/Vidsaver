import flet as ft

from vidsaver.app.router import Route
from vidsaver.ui.theme import Palette

NAV_ORDER = (Route.HOME, Route.DOWNLOADS, Route.SETTINGS)


def _destinations():
    return [
        ft.NavigationBarDestination(
            icon=ft.Icons.HOME_OUTLINED, selected_icon=ft.Icons.HOME_FILLED, label="Home"
        ),
        ft.NavigationBarDestination(
            icon=ft.Icons.FILE_DOWNLOAD_OUTLINED,
            selected_icon=ft.Icons.FILE_DOWNLOAD_ROUNDED,
            label="Downloads",
        ),
        ft.NavigationBarDestination(
            icon=ft.Icons.SETTINGS_OUTLINED, selected_icon=ft.Icons.SETTINGS, label="Settings"
        ),
    ]


_RAIL_ITEMS = (
    (Route.HOME, ft.Icons.HOME_OUTLINED, ft.Icons.HOME_FILLED, "Home"),
    (Route.DOWNLOADS, ft.Icons.FILE_DOWNLOAD_OUTLINED, ft.Icons.FILE_DOWNLOAD_ROUNDED, "Downloads"),
    (Route.SETTINGS, ft.Icons.SETTINGS_OUTLINED, ft.Icons.SETTINGS, "Settings"),
)


def _get_selected_route(e) -> Route:
    try:
        if hasattr(e, "data") and e.data is not None and str(e.data).strip() != "":
            idx = int(e.data)
            if 0 <= idx < len(NAV_ORDER):
                return NAV_ORDER[idx]
    except (ValueError, TypeError):
        pass
    if hasattr(e, "control") and getattr(e.control, "selected_index", None) is not None:
        idx = int(e.control.selected_index)
        if 0 <= idx < len(NAV_ORDER):
            return NAV_ORDER[idx]
    return Route.HOME


def navigation_bar_for(active: Route, on_select) -> ft.NavigationBar:
    return ft.NavigationBar(
        destinations=list(_destinations()),
        selected_index=list(NAV_ORDER).index(active),
        on_change=lambda e: on_select(_get_selected_route(e)),
        height=62,
    )


def navigation_rail_for(
    active: Route, on_select, palette: Palette | None = None
) -> ft.NavigationRail:
    return ft.NavigationRail(
        selected_index=NAV_ORDER.index(active),
        on_change=lambda e: on_select(_get_selected_route(e)),
        min_extended_width=180,
        extended=True,
        bgcolor=palette.surface_base if palette else None,
        destinations=[
            ft.NavigationRailDestination(
                icon=icon,
                selected_icon=selected_icon,
                label=label,
            )
            for _, icon, selected_icon, label in _RAIL_ITEMS
        ],
    )
