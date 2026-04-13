from nicegui import ui

from components.header import render_header
from services import location_service


@ui.page("/locations")
async def locations_page() -> None:
    render_header()

    cities = await location_service.cities_with_photo_count()
    countries = await location_service.list_countries()

    with ui.column().classes("w-full max-w-5xl mx-auto px-4 py-6 gap-6"):
        ui.label("Helyszínek").classes("text-3xl font-bold")

        if not countries:
            ui.label("Nincsenek helyszínek.").classes("text-gray-500")
            return

        country_map: dict[str, list] = {}
        for c in cities:
            key = c.country.country_name
            country_map.setdefault(key, []).append(c)

        for country_name in sorted(country_map.keys()):
            city_list = country_map[country_name]
            with ui.expansion(f"{country_name}", icon="place").classes("w-full"):
                with ui.row().classes("flex-wrap gap-3 p-2"):
                    for city in city_list:
                        with ui.card().classes("cursor-pointer hover:shadow-md transition-shadow w-52").on(
                            "click", lambda cid=city.city_id: ui.navigate.to(f"/?city={cid}")
                        ):
                            with ui.card_section():
                                ui.label(city.city_name).classes("font-semibold")
                                ui.label(f"{city.postal_code}").classes("text-xs text-gray-400")
                                ui.label(f"{city.photo_count} kép").classes("text-sm text-gray-500")
