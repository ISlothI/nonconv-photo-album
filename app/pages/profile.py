from nicegui import ui

from auth import get_current_user
from components.header import render_header
from components.photo_card import render_photo_card
from services import auth_service, photo_service


@ui.page("/profile/{user_id}")
async def profile_page(user_id: int) -> None:
    render_header()

    profile_user = await auth_service.get_user_by_id(user_id)
    if profile_user is None:
        with ui.column().classes("mx-auto mt-10"):
            ui.label("Felhasználó nem található.").classes("text-red-500 text-xl")
        return

    photos, total = await photo_service.list_photos(limit=50, offset=0, user_id=user_id)

    with ui.column().classes("w-full max-w-5xl mx-auto px-4 py-6 gap-4"):
        ui.label(f"{profile_user.username} profilja").classes("text-3xl font-bold")
        ui.label(f"E-mail: {profile_user.email}").classes("text-sm text-gray-500")
        ui.label(f"Feltöltött képek: {total}").classes("text-sm")

        ui.separator()

        if photos:
            with ui.row().classes("flex-wrap gap-4"):
                for photo in photos:
                    render_photo_card(photo)
        else:
            ui.label("Még nincs feltöltött kép.").classes("text-gray-500")
