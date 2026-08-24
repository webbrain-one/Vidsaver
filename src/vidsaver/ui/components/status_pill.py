import flet as ft

from vidsaver.ui.theme import Palette


def status_pill(palette: Palette, text: str, color: str | None = None) -> ft.Container:
    pill_color = color or palette.accent
    return ft.Container(
        content=ft.Text(
            text.upper(),
            size=10,
            weight=ft.FontWeight.W_600,
            color=pill_color,
        ),
        bgcolor=ft.Colors.with_opacity(0.15, pill_color),
        border_radius=999,
        padding=ft.Padding(left=8, right=8, top=3, bottom=3),
    )
