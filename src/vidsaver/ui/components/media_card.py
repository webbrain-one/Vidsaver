import flet as ft

from vidsaver.models.media import MediaItem
from vidsaver.models.platform import platform_by_name
from vidsaver.ui.theme import Palette


def media_card(
    palette: Palette,
    item: MediaItem,
    on_play,
    on_delete=None,
) -> ft.Card:
    platform = platform_by_name(item.platform)

    thumb = ft.Container(
        width=64,
        height=64,
        bgcolor=platform.color,
        border_radius=10,
        content=ft.Icon(
            ft.Icons.PLAY_CIRCLE_FILL_ROUNDED,
            color=ft.Colors.with_opacity(0.9, ft.Colors.WHITE),
            size=30,
        ),
        alignment=ft.Alignment(0, 0),
    )

    chip = ft.Container(
        content=ft.Text(platform.name, size=10, weight=ft.FontWeight.W_600, color=platform.color),
        bgcolor=platform.chip_color,
        border_radius=999,
        padding=ft.Padding(left=8, right=8, top=3, bottom=3),
    )

    meta_row_controls = [chip]
    if item.size_label:
        meta_row_controls.append(ft.Text(item.size_label, size=11, color=palette.text_muted))
    if item.date_label:
        meta_row_controls.append(ft.Text(item.date_label, size=11, color=palette.text_muted))

    actions: list = []
    if on_delete is not None:
        actions.append(
            ft.IconButton(
                icon=ft.Icons.DELETE_OUTLINE,
                icon_color=palette.error,
                tooltip="Delete",
                on_click=lambda e: on_delete(item),
            )
        )

    return ft.Card(
        elevation=1.5,
        color=palette.surface_base,
        content=ft.Container(
            content=ft.Row(
                controls=[
                    thumb,
                    ft.Column(
                        controls=[
                            ft.Text(
                                item.title,
                                size=13,
                                weight=ft.FontWeight.W_600,
                                color=palette.text,
                                max_lines=2,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                            ft.Row(controls=meta_row_controls, spacing=6, wrap=True),
                        ],
                        spacing=4,
                        expand=True,
                    ),
                    *actions,
                ],
                spacing=12,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding(left=12, right=4, top=10, bottom=10),
            ink=True,
            on_click=lambda e: on_play(item) if on_play else None,
        ),
        margin=ft.Margin(left=8, right=8, top=0, bottom=0),
    )


def download_progress_card(palette: Palette, task) -> ft.Card:
    from vidsaver.models.download import DownloadStatus

    status_colors = {
        DownloadStatus.QUEUED: palette.text_muted,
        DownloadStatus.FETCHING: palette.accent,
        DownloadStatus.DOWNLOADING: palette.accent,
        DownloadStatus.PUBLISHING: palette.warning,
        DownloadStatus.FAILED: palette.error,
        DownloadStatus.COMPLETED: palette.success,
    }
    status_labels = {
        DownloadStatus.QUEUED: "Queued",
        DownloadStatus.FETCHING: "Fetching",
        DownloadStatus.DOWNLOADING: "Downloading",
        DownloadStatus.PUBLISHING: "Publishing",
        DownloadStatus.COMPLETED: "Completed",
        DownloadStatus.FAILED: "Failed",
    }
    color = status_colors.get(task.status, palette.accent)
    label = status_labels.get(task.status, task.status)
    indeterminate = task.progress <= 0 and task.status != DownloadStatus.COMPLETED

    detail_bits = [bit for bit in (task.speed, task.eta and f"ETA {task.eta}") if bit]

    return ft.Card(
        elevation=1.5,
        color=palette.surface_elevated,
        content=ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(
                                ft.Icons.DOWNLOADING_ROUNDED
                                if task.status == DownloadStatus.DOWNLOADING
                                else ft.Icons.DOWNLOAD_CIRCLE_OUTLINED,
                                color=color,
                                size=20,
                            ),
                            ft.Text(
                                task.message or "Working...",
                                size=13,
                                weight=ft.FontWeight.W_600,
                                color=palette.text,
                                expand=True,
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                            ft.Container(
                                content=ft.Text(
                                    label.upper(), size=10, weight=ft.FontWeight.W_600, color=color
                                ),
                                bgcolor=ft.Colors.with_opacity(0.15, color),
                                border_radius=999,
                                padding=ft.Padding(left=8, right=8, top=3, bottom=3),
                            ),
                        ],
                        spacing=8,
                    ),
                    ft.ProgressBar(
                        value=None if indeterminate else (task.progress or None),
                        bar_height=4,
                        color=color,
                        bgcolor=palette.surface_inset,
                        border_radius=4,
                    ),
                    ft.Row(
                        controls=[
                            ft.Text(
                                " ".join(detail_bits) if detail_bits else (task.error or ""),
                                size=11,
                                color=palette.error if task.error else palette.text_muted,
                            )
                        ]
                    )
                    if (detail_bits or task.error)
                    else ft.Container(height=0),
                ],
                spacing=8,
            ),
            padding=14,
        ),
        margin=ft.Margin(top=4, bottom=4),
    )
