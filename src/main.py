import flet as ft

from vidsaver.app.shell import AppShell, RootView


def create_app(page: ft.Page):
    page.title = "Vidsaver"
    page.padding = 0
    page.spacing = 0

    shell = AppShell(page)

    # Synchronous: theme + first render (must happen before event loop)
    from vidsaver.ui.theme import apply_page_theme

    apply_page_theme(page, shell.ctx.settings.theme_mode)
    page.render(RootView, ctx=shell.ctx)
    page.update()

    # Async: initialization + event bus (safe to defer)
    page.run_task(shell.start_async)


ft.run(create_app)
