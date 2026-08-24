import flet as ft

from vidsaver.ui.theme import Palette


def empty_state(palette: Palette, icon: str, title: str, subtitle: str = "") -> ft.Container:
    column_controls = [
        ft.Icon(icon, size=48, color=palette.text_muted),
        ft.Text(title, size=14, weight=ft.FontWeight.W_600, color=palette.text_muted),
    ]
    if subtitle:
        column_controls.append(
            ft.Text(subtitle, size=12, color=palette.text_muted, text_align=ft.TextAlign.CENTER)
        )
    return ft.Container(
        content=ft.Column(
            controls=column_controls,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=8,
        ),
        alignment=ft.Alignment(0, 0),
        expand=True,
        padding=40,
    )


def error_state(palette: Palette, message: str) -> ft.Container:
    return empty_state(palette, ft.Icons.ERROR_OUTLINE_ROUNDED, "Something went wrong", message)
