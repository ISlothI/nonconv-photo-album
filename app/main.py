from nicegui import app, ui

import db
import clip_client
from config import settings

# Import pages so they register their routes
import pages.home
import pages.photo_detail
import pages.upload
import pages.tags
import pages.locations
import pages.stats
import pages.login
import pages.profile


async def startup() -> None:
    await db.init_pool()
    from seed_init import run_seed
    try:
        await run_seed()
    except Exception as e:
        print(f"[startup] Seed init failed (non-fatal): {e}")


app.on_startup(startup)
app.on_shutdown(db.close_pool)
app.on_shutdown(clip_client.close_client)

# Serve uploaded images
app.add_static_files("/uploads", settings.upload_dir)

ui.run(
    title="Photo Album",
    port=8080,
    host="0.0.0.0",
    storage_secret=settings.secret_key,
    show=False,
)
