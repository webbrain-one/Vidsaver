import asyncio

import flet as ft

from vidsaver.models.download import DownloadStatus
from vidsaver.models.platform import PLATFORMS
from vidsaver.ui.components.media_card import download_progress_card, media_card
from vidsaver.ui.components.url_input import url_input
from vidsaver.ui.theme import Palette, body_sm, current_palette, headline_lg, label_sm


@ft.component
def HomeView(ctx, active_task, refresh_tick: int, palette_tick: int = 0, on_play=None):
    palette: Palette = current_palette(ctx.page)
    url, set_url = ft.use_state("")
    status_text, set_status_text = ft.use_state("")
    recent_items, set_recent_items = ft.use_state([])

    busy = active_task is not None and not DownloadStatus.is_terminal(active_task.status)
    auto_paste = ctx.settings.auto_paste

    async def try_paste_clipboard():
        clip = await ctx.clipboard.get_video_url()
        if clip and clip != url.strip():
            set_url(clip)

    old_lifecycle_handler = ft.use_ref(None)

    def setup_lifecycle():
        def on_lifecycle(e):
            if e.state == ft.AppLifecycleState.RESUME and auto_paste:
                asyncio.create_task(try_paste_clipboard())

        old_lifecycle_handler.current = ctx.page.on_app_lifecycle_state_change
        ctx.page.on_app_lifecycle_state_change = on_lifecycle

    def restore_lifecycle():
        if old_lifecycle_handler.current is not None:
            ctx.page.on_app_lifecycle_state_change = old_lifecycle_handler.current

    ft.use_effect(setup_lifecycle, dependencies=[], cleanup=restore_lifecycle)

    async def on_url_focus(e):
        if not url and auto_paste:
            await try_paste_clipboard()

    def submit():
        value = url.strip()
        if not value:
            set_status_text("Please enter a video link!")
            return
        ok, message = ctx.download_service.enqueue(value)
        if ok:
            set_status_text("")
            set_url("")
            set_status_text("Downloading video...")
        else:
            set_status_text(message)

    async def load_recent():
        try:
            items = ctx.metadata.get_items()
            set_recent_items(items[:3])
        except Exception as exc:
            print(f"[VidSaver] failed to load recent downloads: {exc}")

    ft.use_effect(load_recent, dependencies=[refresh_tick])

    platform_chips = ft.Row(
        controls=[
            ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Icon(platform.icon, size=14, color=palette.text_muted),
                        ft.Text(platform.name, size=12, color=palette.text_muted),
                    ],
                    spacing=5,
                ),
                bgcolor=palette.surface_inset,
                border_radius=999,
                padding=ft.Padding(left=10, right=10, top=6, bottom=6),
            )
            for platform in PLATFORMS
        ],
        spacing=8,
        wrap=True,
    )

    progress_section = (
        download_progress_card(palette, active_task) if busy else ft.Container(height=0)
    )

    recent_section_controls: list = []
    if recent_items:
        recent_section_controls.append(
            ft.Row(
                controls=[
                    ft.Text("Recent downloads", style=label_sm(palette)),
                    ft.Container(expand=True),
                ]
            )
        )
        recent_section_controls.extend(
            media_card(palette, item, on_play=on_play) for item in recent_items
        )

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text("Download videos", style=headline_lg(palette)),
                        ft.Text(
                            "Paste a link and save it to your gallery.",
                            style=body_sm(palette, palette.text_muted),
                        ),
                    ],
                    spacing=4,
                ),
                url_input(
                    palette=palette,
                    value=url,
                    on_change=set_url,
                    on_submit=submit,
                    on_paste=lambda: asyncio.create_task(try_paste_clipboard()),
                    on_focus=lambda e: asyncio.create_task(on_url_focus(e)),
                    disabled=busy,
                ),
                ft.Button(
                    content=ft.Text(
                        "Downloading..." if busy else "Download",
                        size=14,
                        weight=ft.FontWeight.W_600,
                        color=palette.on_accent,
                    ),
                    icon=ft.Icons.DOWNLOAD_ROUNDED,
                    icon_color=palette.on_accent,
                    bgcolor=palette.accent,
                    height=44,
                    on_click=lambda _: submit(),
                    disabled=busy,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=12),
                        padding=ft.Padding(left=20, right=20, top=0, bottom=0),
                    ),
                ),
                progress_section,
                ft.Text(status_text, size=12, color=palette.text_muted)
                if status_text
                else ft.Container(height=0),
                platform_chips,
                *recent_section_controls,
            ],
            spacing=12,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            scroll=ft.ScrollMode.HIDDEN,
            expand=True,
        ),
        padding=ft.Padding(left=20, right=20, top=16, bottom=12),
        expand=True,
    )
