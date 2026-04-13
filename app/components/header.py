from nicegui import ui

from auth import get_current_user, logout_user


def render_header() -> None:
    user = get_current_user()
    with ui.header().classes("bg-indigo-700 text-white items-center justify-between px-6"):
        with ui.row().classes("items-center gap-4"):
            ui.link("Photo Album", "/").classes("text-xl font-bold no-underline text-white")
            ui.link("Galéria", "/").classes("no-underline text-white hover:underline")
            ui.link("Címkék", "/tags").classes("no-underline text-white hover:underline")
            ui.link("Helyszínek", "/locations").classes("no-underline text-white hover:underline")
            ui.link("Statisztikák", "/stats").classes("no-underline text-white hover:underline")
            if not user.is_guest:
                ui.link("Feltöltés", "/upload").classes("no-underline text-white hover:underline")

        with ui.row().classes("items-center gap-2"):
            if user.is_guest:
                ui.link("Bejelentkezés", "/login").classes("no-underline text-white hover:underline")
            else:
                ui.label(f"{user.username}").classes("text-sm")
                ui.link("Profilom", f"/profile/{user.user_id}").classes("no-underline text-white text-sm hover:underline")
                ui.button("Kijelentkezés", on_click=lambda: _do_logout()).props("flat color=white size=sm")


def _do_logout() -> None:
    logout_user()
    ui.navigate.to("/login")
