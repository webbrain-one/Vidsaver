import flet as ft

from vidsaver.config.settings import THEME_MODES
from vidsaver.ui.theme import Palette, body_sm, current_palette, headline_md, label_sm

THEME_LABELS = {"system": "System", "light": "Light", "dark": "Dark"}


@ft.component
def SettingsView(ctx, palette_tick: int = 0):
    palette: Palette = current_palette(ctx.page)
    selected_mode, set_mode = ft.use_state(ctx.settings.theme_mode)
    auto_paste, set_auto_paste = ft.use_state(ctx.settings.auto_paste)

    def apply_theme_mode(mode: str):
        set_mode(mode)
        ctx.apply_theme_mode(mode)

    def on_auto_paste_changed(e):
        value = bool(e.control.value)
        set_auto_paste(value)
        ctx.settings.auto_paste = value
        ctx.save_settings()

    theme_selector = ft.Row(
        controls=[
            ft.Container(
                content=ft.Text(
                    THEME_LABELS[mode],
                    size=13,
                    weight=ft.FontWeight.W_600 if selected_mode == mode else ft.FontWeight.W_400,
                    color=palette.on_accent if selected_mode == mode else palette.text_muted,
                ),
                bgcolor=palette.accent if selected_mode == mode else palette.surface_inset,
                border_radius=10,
                padding=ft.Padding(left=16, right=16, top=9, bottom=9),
                ink=True,
                on_click=lambda e, m=mode: apply_theme_mode(m),
            )
            for mode in THEME_MODES
        ],
        spacing=8,
    )

    def section(title: str, child) -> ft.Column:
        return ft.Column(
            controls=[
                ft.Text(title.upper(), style=label_sm(palette)),
                child,
            ],
            spacing=8,
        )

    about_card = ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.DOWNLOAD_OUTLINED, color=palette.accent, size=28),
                        ft.Text("Vidsaver", style=headline_md(palette)),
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

    return ft.Column(
        controls=[
            ft.Text("Settings", style=headline_md(palette)),
            section("Appearance", theme_selector),
            section(
                "Behavior",
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Column(
                                controls=[
                                    ft.Text("Auto-paste links", size=14, color=palette.text),
                                    ft.Text(
                                        "Detect copied video links automatically",
                                        style=body_sm(palette, palette.text_muted),
                                    ),
                                ],
                                spacing=2,
                                expand=True,
                            ),
                            ft.Switch(value=auto_paste, on_change=on_auto_paste_changed),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    bgcolor=palette.surface_elevated,
                    border_radius=16,
                    padding=ft.Padding(left=16, right=12, top=12, bottom=12),
                ),
            ),
            section("About", about_card),
        ],
        spacing=18,
        scroll=ft.ScrollMode.ADAPTIVE,
        expand=True,
        padding=ft.Padding(left=24, right=24, top=20, bottom=24),
    )
