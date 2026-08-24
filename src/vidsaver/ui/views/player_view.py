import flet as ft
import flet_video as ftv

from vidsaver.models.media import MediaItem
from vidsaver.ui.theme import current_palette


@ft.component
def PlayerView(ctx, item: MediaItem, on_close):
    palette = current_palette(ctx.page)
    playable_uri = item.playable_uri

    video_control = ftv.Video(
        expand=True,
        autoplay=True,
        playlist=[ftv.VideoMedia(playable_uri)],
    )

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text(
                            value=item.title,
                            weight=ft.FontWeight.BOLD,
                            size=16,
                            expand=True,
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                        ft.IconButton(
                            icon=ft.Icons.CLOSE,
                            icon_color=palette.error,
                            tooltip="Close player",
                            on_click=on_close,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Container(
                    content=video_control,
                    expand=True,
                    bgcolor=ft.Colors.BLACK,
                    border_radius=12,
                    clip_behavior=ft.ClipBehavior.HARD_EDGE,
                ),
            ],
            expand=True,
        ),
        padding=ft.Padding(left=10, right=10, top=8, bottom=24),
        expand=True,
    )
