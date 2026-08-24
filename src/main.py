import flet as ft

from vidsaver.app.shell import AppShell


async def main(page: ft.Page):
    shell = AppShell(page)
    await shell.start()


ft.run(main)
