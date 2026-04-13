from nicegui import ui

from auth import login_user
from components.header import render_header
from models.user import UserCreate
from services import auth_service


@ui.page("/login")
async def login_page() -> None:
    render_header()

    with ui.column().classes("mx-auto mt-10 w-96 gap-4"):
        ui.label("Bejelentkezés").classes("text-2xl font-bold")
        username_input = ui.input("Felhasználónév").classes("w-full")
        password_input = ui.input("Jelszó", password=True, password_toggle_button=True).classes("w-full")
        error_label = ui.label("").classes("text-red-500 text-sm")
        error_label.set_visibility(False)

        async def do_login() -> None:
            user = await auth_service.login(username_input.value.strip(), password_input.value)
            if user is None:
                error_label.text = "Hibás felhasználónév vagy jelszó!"
                error_label.set_visibility(True)
                return
            login_user(user.user_id, user.username)
            ui.navigate.to("/")

        ui.button("Bejelentkezés", on_click=do_login).classes("w-full").props("color=indigo")

        ui.separator()
        ui.label("Regisztráció").classes("text-2xl font-bold mt-4")
        reg_username = ui.input("Felhasználónév").classes("w-full")
        reg_email = ui.input("E-mail").classes("w-full")
        reg_password = ui.input("Jelszó", password=True, password_toggle_button=True).classes("w-full")
        reg_error = ui.label("").classes("text-red-500 text-sm")
        reg_error.set_visibility(False)
        reg_success = ui.label("").classes("text-green-600 text-sm")
        reg_success.set_visibility(False)

        async def do_register() -> None:
            reg_error.set_visibility(False)
            reg_success.set_visibility(False)
            try:
                data = UserCreate(
                    username=reg_username.value.strip(),
                    email=reg_email.value.strip(),
                    password=reg_password.value,
                )
                user = await auth_service.register(data)
                login_user(user.user_id, user.username)
                reg_success.text = "Sikeres regisztráció! Átirányítás..."
                reg_success.set_visibility(True)
                ui.navigate.to("/")
            except Exception as e:
                reg_error.text = f"Hiba: {e}"
                reg_error.set_visibility(True)

        ui.button("Regisztráció", on_click=do_register).classes("w-full").props("color=green")
