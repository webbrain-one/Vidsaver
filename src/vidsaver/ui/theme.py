from dataclasses import dataclass

import flet as ft

FONT_HEADLINE = "Space Grotesk"
FONT_HEADLINE_BOLD = "Space Grotesk Bold"
FONT_BODY = "Inter"
FONT_BODY_MEDIUM = "Inter Medium"
FONT_BODY_SEMIBOLD = "Inter SemiBold"

FONT_REGISTRATION = {
    FONT_HEADLINE: "/fonts/SpaceGrotesk-SemiBold.ttf",
    FONT_HEADLINE_BOLD: "/fonts/SpaceGrotesk-Bold.ttf",
    FONT_BODY: "/fonts/Inter-Regular.ttf",
    FONT_BODY_MEDIUM: "/fonts/Inter-Medium.ttf",
    FONT_BODY_SEMIBOLD: "/fonts/Inter-SemiBold.ttf",
}


@dataclass(frozen=True)
class Palette:
    window_bg: str
    surface_base: str
    surface_elevated: str
    surface_inset: str
    border_subtle: str
    text: str
    text_muted: str
    accent: str
    on_accent: str
    success: str
    error: str
    warning: str
    nav_bar_bg: str


DARK = Palette(
    window_bg="#0F1115",
    surface_base="#161922",
    surface_elevated="#1D2130",
    surface_inset="#0C0E13",
    border_subtle="#272C3B",
    text="#ECEDF1",
    text_muted="#98A0B3",
    accent="#4C8DFF",
    on_accent="#FFFFFF",
    success="#34C77B",
    error="#FF5D5D",
    warning="#F5A623",
    nav_bar_bg="#141721",
)

LIGHT = Palette(
    window_bg="#F6F7FB",
    surface_base="#FFFFFF",
    surface_elevated="#FFFFFF",
    surface_inset="#EEF1F7",
    border_subtle="#E3E7EF",
    text="#171A20",
    text_muted="#5C6472",
    accent="#2563EB",
    on_accent="#FFFFFF",
    success="#188652",
    error="#DC3545",
    warning="#B26A00",
    nav_bar_bg="#FFFFFF",
)


def current_palette(page: ft.Page) -> Palette:
    mode = page.theme_mode
    if mode == ft.ThemeMode.DARK:
        return DARK
    if mode == ft.ThemeMode.LIGHT:
        return LIGHT
    brightness = getattr(page, "platform_brightness", None)
    if brightness == ft.Brightness.DARK:
        return DARK
    return LIGHT


def theme_mode_from_setting(mode: str) -> ft.ThemeMode:
    if mode == "light":
        return ft.ThemeMode.LIGHT
    if mode == "dark":
        return ft.ThemeMode.DARK
    return ft.ThemeMode.SYSTEM


def headline_lg(palette: Palette, color: str | None = None) -> ft.TextStyle:
    return ft.TextStyle(
        size=24,
        weight=ft.FontWeight.W_700,
        color=color or palette.text,
        letter_spacing=-0.4,
        font_family=FONT_HEADLINE_BOLD,
    )


def headline_md(palette: Palette, color: str | None = None) -> ft.TextStyle:
    return ft.TextStyle(
        size=18,
        weight=ft.FontWeight.W_700,
        color=color or palette.text,
        font_family=FONT_HEADLINE_BOLD,
    )


def headline_sm(palette: Palette, color: str | None = None) -> ft.TextStyle:
    return ft.TextStyle(
        size=15,
        weight=ft.FontWeight.W_600,
        color=color or palette.text,
        font_family=FONT_HEADLINE,
    )


def body_md(palette: Palette, color: str | None = None) -> ft.TextStyle:
    return ft.TextStyle(
        size=14, weight=ft.FontWeight.W_400, color=color or palette.text, font_family=FONT_BODY
    )


def body_sm(palette: Palette, color: str | None = None) -> ft.TextStyle:
    return ft.TextStyle(
        size=12, weight=ft.FontWeight.W_400, color=color or palette.text, font_family=FONT_BODY
    )


def label_sm(palette: Palette, color: str | None = None) -> ft.TextStyle:
    return ft.TextStyle(
        size=11,
        weight=ft.FontWeight.W_600,
        color=color or palette.text_muted,
        letter_spacing=0.4,
        font_family=FONT_BODY_SEMIBOLD,
    )


def build_theme(palette: Palette) -> ft.Theme:
    return ft.Theme(
        font_family=FONT_BODY,
        color_scheme=ft.ColorScheme(
            primary=palette.accent,
            on_primary=palette.on_accent,
            primary_container=ft.Colors.with_opacity(0.16, palette.accent),
            on_primary_container=palette.accent,
            secondary=palette.accent,
            surface=palette.surface_base,
            on_surface=palette.text,
            surface_container_lowest=palette.surface_inset,
            surface_container_low=palette.surface_base,
            surface_container=palette.surface_elevated,
            surface_container_high=palette.surface_elevated,
            surface_container_highest=palette.surface_elevated,
            on_surface_variant=palette.text_muted,
            outline=palette.border_subtle,
            outline_variant=palette.border_subtle,
            error=palette.error,
        ),
        scrollbar_theme=ft.ScrollbarTheme(
            thickness=0,
            radius=0,
            interactive=False,
            thumb_visibility=False,
            track_visibility=False,
        ),
        navigation_bar_theme=ft.NavigationBarTheme(
            bgcolor=palette.nav_bar_bg,
            indicator_color=ft.Colors.with_opacity(0.16, palette.accent),
        ),
    )


def apply_page_theme(page: ft.Page, theme_setting: str) -> None:
    page.fonts = dict(FONT_REGISTRATION)
    page.theme = build_theme(LIGHT)
    page.dark_theme = build_theme(DARK)
    page.theme_mode = theme_mode_from_setting(theme_setting)
