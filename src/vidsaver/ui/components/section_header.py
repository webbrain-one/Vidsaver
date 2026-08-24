import flet as ft

from vidsaver.ui.theme import Palette, headline_md


def section_header(palette: Palette, title: str, trailing=None) -> ft.Row:
    controls: list = [
        ft.Text(title, style=headline_md(palette)),
        ft.Container(expand=True),
    ]
    if trailing is not None:
        controls.append(trailing)
    return ft.Row(controls=controls, spacing=8)
