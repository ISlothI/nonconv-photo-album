import os
from pathlib import Path

from nicegui import ui

from auth import get_current_user
from components.header import render_header
from components.photo_card import render_photo_card
from components.rating import render_rating
from config import settings
from models.rating import RatingCreate
from services import photo_service, rating_service


@ui.page("/photo/{photo_id}")
async def photo_detail_page(photo_id: int) -> None:
    render_header()
    user = get_current_user()

    detail = await photo_service.get_photo_detail(photo_id, user.user_id if not user.is_guest else None)

    if detail is None:
        with ui.column().classes("mx-auto mt-10"):
            ui.label("A kép nem található.").classes("text-red-500 text-xl")
        return

    with ui.column().classes("w-full max-w-5xl mx-auto px-4 py-6 gap-6"):
        ui.image(f"/uploads/{detail.storage_path}").classes("w-full max-w-5xl rounded-lg shadow object-contain")

        with ui.row().classes("gap-8 flex-wrap"):
            with ui.column().classes("gap-3 min-w-[250px]"):
                ui.label("Részletek").classes("text-2xl font-bold")

                ui.label(f"Feltöltötte: {detail.uploaded_by.username}").classes("text-sm")
                if detail.city:
                    ui.label(
                        f"Helyszín: {detail.city.city_name}, {detail.city.country.country_name}"
                    ).classes("text-sm")
                else:
                    ui.label("Helyszín: nincs megadva").classes("text-sm text-gray-400")
                ui.label(f"Feltöltve: {detail.upload_date.strftime('%Y-%m-%d %H:%M')}").classes("text-sm text-gray-500")

                if detail.avg_rating is not None:
                    ui.label(f"Átlagos értékelés: ★ {detail.avg_rating:.1f}").classes("text-amber-600 font-bold")
                else:
                    ui.label("Még nincs értékelés").classes("text-gray-400 text-sm")

                with ui.row().classes("flex-wrap gap-1 mt-2"):
                    for tag in detail.tags:
                        ui.badge(tag.tag_name).props("color=indigo outline")

                if not user.is_guest:
                    ui.separator()
                    ui.label("Értékelésed:").classes("text-sm font-semibold")
                    rating_container = ui.row()

                    async def on_rate(value: int) -> None:
                        await rating_service.rate_photo(user.user_id, RatingCreate(photo_id=photo_id, rating=value))
                        ui.navigate.reload()

                    with rating_container:
                        render_rating(detail.user_rating, on_rate)

                    # Delete button for photo owner
                    if user.user_id == detail.uploaded_by.user_id:
                        ui.separator()
                        async def delete_photo() -> None:
                            with ui.dialog() as dialog, ui.card():
                                ui.label("Kép törlése").classes("text-xl font-bold")
                                ui.label("Biztosan törölni szeretnéd ezt a képet?")
                                with ui.row():
                                    ui.button("Igen, törlöm", color="red", on_click=lambda: dialog.submit(True))
                                    ui.button("Mégsem", on_click=lambda: dialog.submit(False))

                            result = await dialog
                            if result:
                                success = await photo_service.delete_photo(photo_id)
                                if success:
                                    # Delete file from filesystem
                                    try:
                                        file_path = Path(settings.upload_dir) / detail.storage_path
                                        if file_path.exists():
                                            os.remove(file_path)
                                    except Exception:
                                        pass  # Ignore file deletion errors
                                    ui.notify("Kép törölve", color="positive")
                                    ui.navigate.to("/")
                                else:
                                    ui.notify("Hiba a törlés során", color="negative")

                        ui.button("Kép törlése", color="red", on_click=delete_photo).classes("mt-4")
                else:
                    ui.label("Jelentkezz be az értékeléshez!").classes("text-gray-400 text-sm italic mt-2")

        if detail.similar_photos:
            ui.separator()
            ui.label("Hasonló képek").classes("text-xl font-bold")
            with ui.row().classes("flex-wrap gap-4"):
                for sim in detail.similar_photos:
                    render_photo_card(sim)
