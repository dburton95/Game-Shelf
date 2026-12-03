import gi
from gi.repository import GLib
from pathlib import Path
from gameshelf.config import pkgDataDir

DATA_DIR = Path(GLib.get_user_data_dir()) / "io.github.dburton95.Game-Shelf"

COVER_DIR = DATA_DIR / "covers"

COVER_DIR.mkdir(parents=True, exist_ok=True)

GAMES_FILE = DATA_DIR / "games.json"

uiPath = Path(pkgDataDir) / "ui"

placeholderPath = f"{uiPath}/placeholder.png"

