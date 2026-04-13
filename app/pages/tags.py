from nicegui import ui

from components.header import render_header
from services import tag_service


@ui.page("/tags")
async def tags_page() -> None:
    render_header()

    tags = await tag_service.tags_with_count()

    with ui.column().classes("w-full max-w-5xl mx-auto px-4 py-6 gap-4"):
        ui.label("Címkék").classes("text-3xl font-bold")

        if not tags:
            ui.label("Nincsenek címkék.").classes("text-gray-500")
            return

        with ui.row().classes("flex-wrap gap-3"):
            for tag in tags:
                with ui.card().classes("cursor-pointer hover:shadow-md transition-shadow w-44").on(
                    "click", lambda t=tag: ui.navigate.to(f"/?tag={t.tag_id}")
                ):
                    with ui.card_section().classes("text-center"):
                        ui.label(tag.tag_name).classes("text-lg font-semibold")
                        ui.label(f"{tag.photo_count} kép").classes("text-sm text-gray-500")
