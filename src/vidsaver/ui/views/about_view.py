import flet as ft

from vidsaver.config.constants import APP_TITLE
from vidsaver.ui.theme import Palette, body_sm, current_palette, headline_lg, headline_md


def about_card(palette: Palette) -> ft.Container:
    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.DOWNLOAD_OUTLINED, color=palette.accent, size=28),
                        ft.Text(APP_TITLE, style=headline_md(palette)),
                    ],
                    spacing=10,
                ),
                ft.Text("Version 2.0.0", size=12, color=palette.text_muted),
                ft.Text(
                    "Save videos from your favorite platforms straight to your gallery. "
                    "Made with love by Fazi Gondal.",
                    style=body_sm(palette, palette.text_muted),
                ),
            ],
            spacing=6,
        ),
        bgcolor=palette.surface_elevated,
        border_radius=16,
        padding=18,
    )


@ft.component
def AboutView(ctx, palette_tick: int = 0):
    palette: Palette = current_palette(ctx.page)
    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Text("About", style=headline_lg(palette)),
                about_card(palette),
            ],
            spacing=18,
            scroll=ft.ScrollMode.ADAPTIVE,
            expand=True,
        ),
        padding=ft.Padding(left=24, right=24, top=20, bottom=24),
        expand=True,
    )
