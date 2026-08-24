from collections.abc import Callable

import flet as ft

from vidsaver.models.platform import detect_platform, is_video_url, platform_by_name
from vidsaver.ui.theme import Palette


def url_input(
    palette: Palette,
    value: str,
    on_change: Callable[[str], None],
    on_submit: Callable[[], None],
    on_paste: Callable[[], None] | None = None,
    on_focus: Callable[[ft.ControlEvent], None] | None = None,
    disabled: bool = False,
    hint_text: str = "Paste video link",
) -> ft.Container:
    """Reusable URL input component with platform indicator and quick paste/clear actions."""
    platform_name = detect_platform(value) if value else ""
    platform = (
        platform_by_name(platform_name) if platform_name and platform_name != "Video" else None
    )
    has_valid_url = is_video_url(value)

    suffix_controls = []
    if value and not disabled:
        suffix_controls.append(
            ft.IconButton(
                icon=ft.Icons.CLEAR_ROUNDED,
                icon_color=palette.text_muted,
                icon_size=18,
                tooltip="Clear",
                on_click=lambda _: on_change(""),
            )
        )
    if on_paste and not disabled and not value:
        suffix_controls.append(
            ft.IconButton(
                icon=ft.Icons.CONTENT_PASTE_ROUNDED,
                icon_color=palette.accent,
                icon_size=20,
                tooltip="Paste from clipboard",
                on_click=lambda _: on_paste(),
            )
        )

    prefix_icon = platform.icon if platform else ft.Icons.LINK_ROUNDED
    prefix_color = (
        platform.color if platform else (palette.accent if has_valid_url else palette.text_muted)
    )

    text_field = ft.TextField(
        value=value,
        on_change=lambda e: on_change(e.control.value),
        on_focus=on_focus,
        on_submit=lambda _: on_submit(),
        hint_text=hint_text,
        prefix_icon=prefix_icon,
        prefix_style=ft.TextStyle(color=prefix_color),
        suffix=ft.Row(controls=suffix_controls, spacing=0, tight=True) if suffix_controls else None,
        disabled=disabled,
        border_color=palette.border_subtle,
        focused_border_color=palette.accent,
        bgcolor=palette.surface_inset,
        border_radius=12,
        dense=True,
        content_padding=ft.Padding(left=14, right=10, top=10, bottom=10),
        text_size=14,
        expand=True,
    )

    return ft.Container(content=text_field)
