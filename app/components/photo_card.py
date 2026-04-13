from nicegui import ui

from models.photo import PhotoRead


def render_photo_card(photo: PhotoRead) -> None:
    with ui.card().classes("w-64 cursor-pointer hover:shadow-lg transition-shadow").on(
        "click", lambda p=photo: ui.navigate.to(f"/photo/{p.photo_id}")
    ):
        ui.image(f"/uploads/{photo.storage_path}").classes("w-full h-48 object-cover rounded-t")
        with ui.card_section().classes("p-2"):
            with ui.row().classes("items-center gap-1 flex-wrap"):
                for tag in photo.tags[:3]:
                    ui.badge(tag.tag_name).props("color=indigo outline")
            with ui.row().classes("items-center justify-between mt-1"):
                ui.label(photo.uploaded_by.username).classes("text-xs text-gray-500")
                if photo.avg_rating is not None:
                    ui.label(f"★ {photo.avg_rating:.1f}").classes("text-xs text-amber-600 font-bold")
