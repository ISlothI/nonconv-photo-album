from nicegui import ui

from components.header import render_header
from services import stats_service


@ui.page("/stats")
async def stats_page() -> None:
    render_header()

    top_users = await stats_service.top_uploaders()
    monthly = await stats_service.upload_stats_monthly()
    best = await stats_service.best_photos_per_tag()

    with ui.column().classes("w-full max-w-5xl mx-auto px-4 py-6 gap-8"):
        ui.label("Statisztikák").classes("text-3xl font-bold")

        # Top uploaders
        ui.label("Legtöbb képpel rendelkező felhasználók").classes("text-xl font-semibold")
        if top_users:
            columns = [
                {"name": "rank", "label": "#", "field": "rank", "align": "center"},
                {"name": "username", "label": "Felhasználó", "field": "username"},
                {"name": "photo_count", "label": "Képek száma", "field": "photo_count", "align": "center"},
            ]
            rows = [
                {"rank": i + 1, "username": u.username, "photo_count": u.photo_count}
                for i, u in enumerate(top_users)
            ]
            ui.table(columns=columns, rows=rows).classes("w-full max-w-lg")
        else:
            ui.label("Nincs adat.").classes("text-gray-500")

        ui.separator()

        # Monthly upload stats
        ui.label("Havi feltöltési statisztikák").classes("text-xl font-semibold")
        if monthly:
            columns = [
                {"name": "period", "label": "Hónap", "field": "period"},
                {"name": "count", "label": "Feltöltések", "field": "count", "align": "center"},
            ]
            rows = [{"period": s.period, "count": s.count} for s in monthly]
            ui.table(columns=columns, rows=rows).classes("w-full max-w-lg")
        else:
            ui.label("Nincs adat.").classes("text-gray-500")

        ui.separator()

        # Best photos per tag
        ui.label("Kategóriák legjobb képei").classes("text-xl font-semibold")
        if best:
            with ui.row().classes("flex-wrap gap-4"):
                for bp in best:
                    with ui.card().classes("w-64 cursor-pointer hover:shadow-md").on(
                        "click", lambda b=bp: ui.navigate.to(f"/photo/{b.photo_id}")
                    ):
                        ui.image(f"/uploads/{bp.storage_path}").classes("w-full h-40 object-cover rounded-t")
                        with ui.card_section().classes("p-2"):
                            ui.badge(bp.tag_name).props("color=indigo outline")
                            ui.label(f"★ {bp.avg_rating:.1f}").classes("text-amber-600 font-bold text-sm")
        else:
            ui.label("Nincs adat.").classes("text-gray-500")
