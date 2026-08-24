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

    async def load_data():
        try:
            await sync_with_store()
        except Exception as exc:
            print(f"[VidSaver] library sync failed: {exc}")
        try:
            set_items(ctx.metadata.get_items())
        except Exception as exc:
            print(f"[VidSaver] library load failed: {exc}")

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
            deleted = await ctx.metadata.delete_item(item, ctx.media_store)
        except Exception as exc:
            print(f"[VidSaver] delete failed: {exc}")
            deleted = False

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

    if not items:
        content = empty_state(
            palette,
            ft.Icons.VIDEO_LIBRARY_OUTLINED,
            "No downloads yet",
            "Download your first video and it will appear here.",
        )
    elif wide and len(items) > 2:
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
                        for item in items
                    ],
                    spacing=8,
                    run_spacing=8,
                )
            ],
            scroll=ft.ScrollMode.ADAPTIVE,
            expand=True,
        )
    else:
        content = ft.ListView(
            ref=list_ref,
            controls=[
                media_card(palette, item, on_play=on_play, on_delete=set_deleting_item)
                for item in items
            ],
            expand=True,
            spacing=6,
            padding=ft.Padding(top=4, bottom=16),
            on_scroll=lambda e: on_scroll_change(e.pixels) if on_scroll_change else None,
        )

    return ft.Column(
        controls=[header, content],
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        spacing=10,
        expand=True,
        padding=ft.Padding(left=16, right=16, top=20, bottom=12),
    )
