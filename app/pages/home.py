from nicegui import ui
from starlette.requests import Request

from components.header import render_header
from components.photo_card import render_photo_card
from services import photo_service, tag_service, location_service


PAGE_SIZE = 24


@ui.page("/")
async def home_page(request: Request) -> None:
    render_header()

    qp = dict(request.query_params)
    init_tag = int(qp["tag"]) if "tag" in qp else 0
    init_city = int(qp["city"]) if "city" in qp else 0
    current_page = {"value": 0}

    tags = await tag_service.tags_with_count()
    cities = await location_service.list_cities()

    with ui.column().classes("w-full max-w-7xl mx-auto px-4 py-6 gap-4"):
        ui.label("Galéria").classes("text-3xl font-bold")

        with ui.row().classes("items-end gap-4 flex-wrap"):
            tag_options = {0: "Összes címke"} | {t.tag_id: f"{t.tag_name} ({t.photo_count})" for t in tags}
            tag_select = ui.select(tag_options, value=init_tag, label="Címke").classes("w-48")

            city_options = {0: "Összes város"} | {c.city_id: f"{c.city_name} ({c.country.country_code})" for c in cities}
            city_select = ui.select(city_options, value=init_city, label="Város").classes("w-48")

            ui.button("Szűrés", on_click=lambda: apply_filter()).props("color=indigo")

        grid_container = ui.row().classes("flex-wrap gap-4 justify-start")
        pagination_row = ui.row().classes("justify-center items-center gap-2 mt-4")

    async def load_photos() -> None:
        grid_container.clear()
        t = tag_select.value if tag_select.value != 0 else None
        c = city_select.value if city_select.value != 0 else None
        photos, total = await photo_service.list_photos(
            limit=PAGE_SIZE,
            offset=current_page["value"] * PAGE_SIZE,
            tag_id=t,
            city_id=c,
        )

        with grid_container:
            if not photos:
                ui.label("Nincs találat.").classes("text-gray-500")
            for photo in photos:
                render_photo_card(photo)

        total_pages = max(1, -(-total // PAGE_SIZE))
        pagination_row.clear()
        with pagination_row:
            ui.button("◀", on_click=lambda: go_page(current_page["value"] - 1)).props(
                f"flat {'disable' if current_page['value'] == 0 else ''}"
            )
            ui.label(f"{current_page['value'] + 1} / {total_pages}")
            ui.button("▶", on_click=lambda: go_page(current_page["value"] + 1)).props(
                f"flat {'disable' if current_page['value'] >= total_pages - 1 else ''}"
            )

    async def apply_filter() -> None:
        current_page["value"] = 0
        await load_photos()

    async def go_page(p: int) -> None:
        current_page["value"] = p
        await load_photos()

    await load_photos()
