import asyncio

import flet as ft

from vidsaver.models.media import MediaItem
from vidsaver.repositories.media_repository import merge_store_inventory
from vidsaver.ui.components.empty_state import empty_state
from vidsaver.ui.components.media_card import media_card
from vidsaver.ui.theme import Palette, current_palette, headline_md


@ft.component
def DownloadsView(
    ctx,
    refresh_tick: int,
    palette_tick: int = 0,
    wide: bool = False,
    on_play=None,
    initial_scroll: float = 0,
    on_scroll_change=None,
):
    palette: Palette = current_palette(ctx.page)
    items, set_items = ft.use_state([])
    deleting_item, set_deleting_item = ft.use_state(None)
    platform_filter, set_platform_filter = ft.use_state(None)

    available_platforms: list[str] = []
    for item in items:
        if item.platform and item.platform not in available_platforms:
            available_platforms.append(item.platform)

    filtered_items = [
        item for item in items if platform_filter is None or item.platform == platform_filter
    ]

    async def load_data():
        try:
            set_items(ctx.metadata.get_items())
        except Exception as exc:
            print(f"[VidSaver] library load failed: {exc}")
        try:
            await asyncio.wait_for(sync_with_store(), timeout=1.5)
            set_items(ctx.metadata.get_items())
        except TimeoutError:
            pass
        except Exception as exc:
            print(f"[VidSaver] library sync failed: {exc}")

    async def sync_with_store():
        if ctx.paths is None or not ctx.paths.is_android_device:
            return
        if not getattr(ctx.media_store, "available", False):
            return
        videos = await ctx.media_store.list_videos()
        records = ctx.metadata.repository.load()
        merged, changed = merge_store_inventory(records, videos)
        if changed:
            ctx.metadata.repository.save(merged)

    ft.use_effect(load_data, dependencies=[refresh_tick])

    list_ref = ft.use_ref()

    async def restore_scroll():
        if initial_scroll > 0 and list_ref.current:
            await asyncio.sleep(0.05)
            try:
                await list_ref.current.scroll_to(offset=initial_scroll, duration=0)
                list_ref.current.update()
            except Exception:
                pass

    ft.use_effect(restore_scroll, dependencies=[items])

    async def confirm_delete():
        item: MediaItem | None = deleting_item
        set_deleting_item(None)
        if item is None:
            return
        try:
            await ctx.metadata.delete_item(item, ctx.media_store)
        except Exception as exc:
            print(f"[VidSaver] delete failed: {exc}")

    ft.use_dialog(
        ft.AlertDialog(
            modal=True,
            title=ft.Text("Delete video?"),
            content=ft.Text(f'Are you sure you want to delete "{deleting_item.key}"?')
            if deleting_item
            else None,
            actions=[
                ft.TextButton("No", on_click=lambda _: set_deleting_item(None)),
                ft.TextButton("OK", on_click=lambda _: asyncio.create_task(confirm_delete())),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        if deleting_item
        else None
    )

    header = ft.Row(
        controls=[
            ft.Text("Downloads", style=headline_md(palette)),
            ft.Container(expand=True),
            ft.Text(f"{len(items)} saved", size=12, color=palette.text_muted),
        ]
    )

    filter_row = None
    if available_platforms:
        chip_values = [None] + available_platforms
        filter_row = ft.Row(
            controls=[
                ft.Container(
                    content=ft.Text(
                        value if value else "All",
                        size=12,
                        weight=ft.FontWeight.W_600
                        if platform_filter == value
                        else ft.FontWeight.W_400,
                        color=(
                            palette.on_accent if platform_filter == value else palette.text_muted
                        ),
                    ),
                    bgcolor=palette.accent if platform_filter == value else palette.surface_inset,
                    border_radius=999,
                    padding=ft.Padding(left=14, right=14, top=6, bottom=6),
                    ink=True,
                    on_click=lambda e, v=value: set_platform_filter(v),
                )
                for value in chip_values
            ],
            spacing=8,
            wrap=True,
        )

    if not items:
        content = empty_state(
            palette,
            ft.Icons.VIDEO_LIBRARY_OUTLINED,
            "No downloads yet",
            "Download your first video and it will appear here.",
        )
    elif not filtered_items:
        content = empty_state(
            palette,
            ft.Icons.FILTER_ALT_OFF,
            "Nothing here",
            f'No downloads from "{platform_filter}" yet.',
        )
    elif wide and len(filtered_items) > 2:
        content = ft.Column(
            controls=[
                ft.ResponsiveRow(
                    controls=[
                        ft.Container(
                            content=media_card(
                                palette, item, on_play=on_play, on_delete=set_deleting_item
                            ),
                            col={"xs": 12, "sm": 6, "md": 4},
                        )
                        for item in filtered_items
                    ],
                    spacing=8,
                    run_spacing=8,
                )
            ],
            scroll=ft.ScrollMode.HIDDEN,
            expand=True,
        )
    else:
        content = ft.ListView(
            ref=list_ref,
            controls=[
                media_card(palette, item, on_play=on_play, on_delete=set_deleting_item)
                for item in filtered_items
            ],
            expand=True,
            spacing=6,
            padding=ft.Padding(top=4, bottom=16),
            on_scroll=lambda e: on_scroll_change(e.pixels) if on_scroll_change else None,
        )

    body_controls = [header]
    if filter_row is not None:
        body_controls.append(filter_row)
    body_controls.append(content)

    return ft.Container(
        content=ft.Column(
            controls=body_controls,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            spacing=10,
            expand=True,
        ),
        padding=ft.Padding(left=16, right=16, top=20, bottom=12),
        expand=True,
    )
