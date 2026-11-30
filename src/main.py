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

DB_PATH = os.getenv("SPA_DB_PATH", "data/books.db")
MODE = os.getenv("SPA_MODE", "gui") # gui or headless

def run_background_service(db_path: str):
    logger.info("background watcher started on %s", db_path)
    user = os.getenv("USER", "pi")

    kindle_paths = [
        f"/media/{user}/Kindle/documents/My Clippings.txt",
        f"/run/media/{user}/Kindle/documents/My Clippings",
        "dropzone/My Clippings.txt"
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
    resolved_db = db_helper.make_databaseFile(DB_PATH)
    Path("dropzone").mkdir(exist_ok=True)

    if MODE == "headless":
        print(f"running spa-reader in headless mode using {resolved_db}")
        run_background_service(resolved_db)
    else:
        bg_thread = threading.Thread(
            target=run_background_service, args=(resolved_db, ), daemon=True
        )
        bg_thread.start()

        from UI import GUI
        GUI.UI(db_path=resolved_db, fullscreen=os.getenv("SPA_FULLSCREEN", "0") == "1")