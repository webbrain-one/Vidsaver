import flet as ft

from vidsaver.app.context import AppContext, run_bus
from vidsaver.app.router import Route, RouteState
from vidsaver.config.constants import WIDE_LAYOUT_BREAKPOINT
from vidsaver.core.events import (
    DownloadCompleted,
    DownloadFailed,
    DownloadProgress,
    LibraryChanged,
    NavigationChanged,
    NotifyUser,
    ThemeChanged,
)
from vidsaver.ui.navigation import navigation_bar_for, navigation_rail_for
from vidsaver.ui.theme import current_palette


class AppShell:
    """Composition root: initializes context/theme and renders the root view."""

    def __init__(self, page: ft.Page):
        self.page = page
        self.ctx = AppContext(page)

    async def start_async(self) -> None:
        """Async initialization only — render is done synchronously in create_app."""
        page = self.page
        if not self.ctx_is_android():
            page.window.width = 1100
            page.window.height = 760
            page.window.min_width = 420
            page.window.min_height = 640
            page.update()

        await self.ctx.initialize()
        run_bus(self.ctx)

    def ctx_is_android(self) -> bool:
        import sys

        return sys.platform == "android"


@ft.component
def RootView(ctx: AppContext):
    route_state, set_route_state = ft.use_state(RouteState())
    active_task, set_active_task = ft.use_state(None)
    library_tick, set_library_tick = ft.use_state(0)
    theme_tick, set_theme_tick = ft.use_state(0)
    scroll_offset, set_scroll_offset = ft.use_state(0.0)
    viewport_width, set_viewport_width = ft.use_state(0)

    event_subs_ref = ft.use_ref(list)
    toast_subs_ref = ft.use_ref(list)
    old_resized_ref = ft.use_ref(None)

    def navigate(route: Route, data=None):
        set_route_state(RouteState(route=route, data=data))
        ctx.bus.publish(NavigationChanged(route.value))

    def play_item(item):
        navigate(Route.PLAYER, data=item)

    def go_back():
        navigate(Route.HOME)

    def on_resize_event(e):
        width = getattr(e, "width", None) or getattr(ctx.page, "width", 0)
        if width:
            set_viewport_width(int(width))

    def setup_subscriptions():
        event_subs_ref.current = [
            ctx.bus.subscribe(DownloadProgress, lambda e: set_active_task(e.task)),
            ctx.bus.subscribe(
                DownloadCompleted,
                lambda e: (
                    set_active_task(e.task),
                    set_library_tick(lambda p: p + 1),
                ),
            ),
            ctx.bus.subscribe(DownloadFailed, lambda e: set_active_task(e.task)),
            ctx.bus.subscribe(LibraryChanged, lambda e: set_library_tick(lambda p: p + 1)),
            ctx.bus.subscribe(ThemeChanged, lambda e: set_theme_tick(lambda p: p + 1)),
        ]
        toast_subs_ref.current = [
            ctx.bus.subscribe(NotifyUser, lambda e: _toast(ctx.page, e.message, e.is_error)),
        ]
        if hasattr(ctx.page, "on_resize"):
            old_resized_ref.current = ctx.page.on_resize
            ctx.page.on_resize = on_resize_event

    def teardown_subscriptions():
        for unsubscribe in event_subs_ref.current or []:
            unsubscribe()
        for unsubscribe in toast_subs_ref.current or []:
            unsubscribe()
        if old_resized_ref.current is not None:
            ctx.page.on_resize = old_resized_ref.current

    ft.use_effect(setup_subscriptions, dependencies=[], cleanup=teardown_subscriptions)

    effective_width = viewport_width or int(getattr(ctx.page, "width", 0) or 0)
    wide = effective_width >= WIDE_LAYOUT_BREAKPOINT
    route = route_state.route

    from vidsaver.ui.views.downloads_view import DownloadsView
    from vidsaver.ui.views.home_view import HomeView
    from vidsaver.ui.views.player_view import PlayerView
    from vidsaver.ui.views.settings_view import SettingsView

    if route == Route.PLAYER:
        content = ft.SafeArea(
            content=PlayerView(ctx, route_state.data, on_close=go_back), expand=True
        )
        return content

    if route == Route.DOWNLOADS:
        content_view = DownloadsView(
            ctx,
            refresh_tick=library_tick,
            palette_tick=theme_tick,
            wide=wide,
            on_play=play_item,
            initial_scroll=scroll_offset,
            on_scroll_change=set_scroll_offset,
        )
    elif route == Route.SETTINGS:
        content_view = SettingsView(ctx, palette_tick=theme_tick)
    else:
        content_view = HomeView(
            ctx,
            active_task=active_task,
            refresh_tick=library_tick,
            palette_tick=theme_tick,
            on_play=play_item,
        )

    palette = current_palette(ctx.page)

    import os

    if os.environ.get("VIDSAVER_DEBUG_BISECT"):
        red_direct = ft.Container(
            content=ft.Text("A: direct in Row", size=16, color="#FFFFFF"),
            bgcolor="#CC0000",
            padding=16,
            width=220,
        )
        green_in_safe = ft.Container(
            content=ft.Text("B: inside SafeArea", size=16, color="#FFFFFF"),
            bgcolor="#00AA00",
            padding=16,
            width=220,
        )
        body = ft.Row(
            controls=[
                navigation_rail_for(route, navigate, palette),
                red_direct,
                ft.Container(content=ft.SafeArea(content=green_in_safe, bottom=False), expand=True),
            ],
            spacing=0,
            expand=True,
        )
        return ft.Container(content=body, expand=True, bgcolor=palette.window_bg)

    if wide:
        body = ft.Row(
            controls=[
                navigation_rail_for(route, navigate, palette),
                ft.VerticalDivider(width=1, color=palette.border_subtle),
                ft.Container(
                    content=ft.SafeArea(content=content_view, bottom=False),
                    expand=True,
                ),
            ],
            spacing=0,
            expand=True,
        )
    else:
        body = ft.Column(
            controls=[
                ft.Container(
                    content=ft.SafeArea(content=content_view, bottom=False),
                    expand=True,
                ),
                navigation_bar_for(route, navigate),
            ],
            spacing=0,
            expand=True,
        )

    return ft.Container(content=body, expand=True, bgcolor=palette.window_bg)


def _toast(page: ft.Page, message: str, is_error: bool) -> None:
    from vidsaver.ui.components.toast import show_toast

    show_toast(page, message, is_error)
