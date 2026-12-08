import logging
import os
import threading
import time
from pathlib import Path
from kindle import kindle
from sqlite import db_helper

logging.basicConfig(
    level=logging.DEBUG if os.getenv("SPA_DEBUG") == "1" else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

MODE = os.getenv("SPA_MODE", "gui") # gui or headless


def run_background_service(db_path: str, dropzone_path: Path):
    logger.info("background watcher started on %s", db_path)
    user = os.getenv("USER", "pi")

    kindle_paths = [
        f"/media/{user}/Kindle/documents/My Clippings.txt",
        f"/run/media/{user}/Kindle/documents/My Clippings",
        str(dropzone_path / "My Clippings.txt"),
    ]

    last_mtimes: dict[str, float] = {}

    while True:
        for raw_path in kindle_paths:
            p = Path(raw_path)
            if p.is_file() and last_mtimes.get(str(p)) != p.stat().st_mtime:
                clippings = kindle.parse_kindle_clippings(str(p))
                added = db_helper.import_kindle_batch(db_path, clippings)
                logger.info("auto imported %d kindle highlights from %s", added, p)
                last_mtimes[str(p)] = p.stat().st_mtime

        time.sleep(5)


if __name__ == "__main__":
    configured_db_path = os.getenv("SPA_DB_PATH")
    database_path = configured_db_path or db_helper.get_database_path()
    resolved_db = db_helper.make_databaseFile(database_path)

    data_dir = db_helper.get_data_dir()
    dropzone_path = Path(
        os.getenv("SPA_DROPZONE_DIR", str(data_dir / "dropzone"))
    ).expanduser()
    dropzone_path.mkdir(parents=True, exist_ok=True)

    if MODE == "headless":
        print(f"running spa-reader in headless mode using {resolved_db}")
        run_background_service(resolved_db, dropzone_path)
    else:
        bg_thread = threading.Thread(
            target=run_background_service,
            args=(resolved_db, dropzone_path),
            daemon=True,
        )
        bg_thread.start()

        from UI import GUI
        GUI.UI(db_path=resolved_db, fullscreen=os.getenv("SPA_FULLSCREEN", "0") == "1")