import flet as ft


def show_toast(page: ft.Page, message: str, is_error: bool = False) -> None:
    page.overlay.append(
        ft.SnackBar(
            content=ft.Text(message, color=ft.Colors.WHITE),
            bgcolor=ft.Colors.RED_600 if is_error else None,
            open=True,
            duration=2500,
            behavior=ft.SnackBarBehavior.FLOATING,
            margin=ft.Margin(left=16, top=0, right=16, bottom=10),
        )
    )
    page.update()
