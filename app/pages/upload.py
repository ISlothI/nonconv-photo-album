from nicegui import ui, events

from auth import get_current_user
from components.header import render_header
from services import location_service, photo_service


@ui.page("/upload")
async def upload_page() -> None:
    render_header()
    user = get_current_user()

    if user.is_guest:
        with ui.column().classes("mx-auto mt-10 items-center gap-4"):
            ui.label("Csak bejelentkezett felhasználók tölthetnek fel képet.").classes("text-red-500 text-lg")
            ui.link("Bejelentkezés", "/login").classes("text-indigo-600")
        return

    cities = await location_service.list_cities()

    uploaded_bytes: dict = {"data": None, "name": ""}

    with ui.column().classes("mx-auto mt-10 w-[500px] gap-4"):
        ui.label("Kép feltöltése").classes("text-2xl font-bold")

        city_options = {0: "— Nincs megadva —"} | {c.city_id: f"{c.city_name}, {c.country.country_name}" for c in cities}
        city_select = ui.select(city_options, value=0, with_input=True, label="Készítés helye (opcionális)").classes("w-full")

        upload_el = ui.upload(
            label="Válassz képet",
            auto_upload=True,
            max_files=1,
            on_upload=lambda e: on_file_upload(e),
        ).classes("w-full").props("accept=image/*")

        preview = ui.image("").classes("w-full max-h-64 object-contain hidden")
        status = ui.label("").classes("text-sm")
        error_label = ui.label("").classes("text-red-500 text-sm")
        error_label.set_visibility(False)

        def on_file_upload(e: events.UploadEventArguments) -> None:
            uploaded_bytes["data"] = e.content.read()
            uploaded_bytes["name"] = e.name
            status.text = f"Kiválasztva: {e.name}"

        async def do_upload() -> None:
            error_label.set_visibility(False)
            if not uploaded_bytes["data"]:
                error_label.text = "Válassz ki egy képet!"
                error_label.set_visibility(True)
                return
            status.text = "Feltöltés és elemzés folyamatban..."
            try:
                city_id = city_select.value if city_select.value != 0 else None
                photo = await photo_service.upload_photo(
                    image_bytes=uploaded_bytes["data"],
                    filename=uploaded_bytes["name"],
                    uploaded_by_user_id=user.user_id,
                    taken_in_city_id=city_id,
                )
                ui.navigate.to(f"/photo/{photo.photo_id}")
            except Exception as e:
                error_label.text = f"Hiba: {e}"
                error_label.set_visibility(True)
                status.text = ""

        ui.button("Feltöltés", on_click=do_upload).classes("w-full").props("color=indigo")
