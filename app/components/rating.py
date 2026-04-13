from nicegui import ui


def render_rating(current: int | None, on_rate) -> None:
    """Render a 1-5 star rating widget. on_rate(value: int) is called on click."""
    with ui.row().classes("items-center gap-0"):
        for i in range(1, 6):
            filled = current is not None and i <= current
            icon = "star" if filled else "star_border"
            ui.icon(icon, color="amber" if filled else "grey").classes(
                "cursor-pointer text-2xl"
            ).on("click", lambda _, val=i: on_rate(val))
