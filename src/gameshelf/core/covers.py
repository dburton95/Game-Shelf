import json
import requests
import gi
gi.require_version("Gtk", "4.0")
from gameshelf.core.models import Game
from gameshelf.core.library import LibraryManager
from pathlib import Path
from gameshelf.core.paths import COVER_DIR
from gi.repository import Gio, Gtk, GLib
from urllib.parse import quote

settings = Gio.Settings.new("io.github.dburton95.Game-Shelf")

class InvalidApiKeyError(Exception):
    pass

def fetchCoverBytes(title):
    apiKey = settings.get_string("steamgriddb-api-key")
    headers = {"authorization": f"Bearer {apiKey}"}

    try:
        formattedTitle = quote(title, safe="")
        searchResponse = requests.get(
            f"https://www.steamgriddb.com/api/v2/search/autocomplete/{formattedTitle}",
             headers=headers,
             timeout=5,
            )
        if searchResponse.status_code == 401:
            raise InvalidApiKeyError()
        results = searchResponse.json()
        if not results.get("data"):
            return None
        steamGridGameId = results["data"][0]["id"]

        gridsResponse = requests.get(
            f"https://www.steamgriddb.com/api/v2/grids/game/{steamGridGameId}",
            headers=headers,
            params={"dimensions": "600x900"},
            timeout=5,
        )
        if gridsResponse.status_code == 401:
            raise InvalidApiKeyError()
        grids = gridsResponse.json()
        if not grids.get("data"):
            return None
        gridResponse = requests.get(grids["data"][0]["url"], timeout=5,)
        return gridResponse.content
    except requests.exceptions.RequestException:
        return None


def downloadCover(game):
    imageBytes = fetchCoverBytes(game.title)
    if imageBytes is None:
        return False
    coverFile = COVER_DIR / f"{game.id}.png"
    coverFile.write_bytes(imageBytes)
    game.cover = str(coverFile)
    return True

def pickCoverFile(window, onFileChosen):
    fileWindow = Gtk.FileDialog()
    fileWindow.set_title("Select Cover Image")

    imageFilter = Gtk.FileFilter()
    imageFilter.set_name("Images")
    imageFilter.add_pixbuf_formats()
    fileWindow.set_default_filter(imageFilter)

    def onChosen(dialog, result):
        try:
            file = dialog.open_finish(result)
        except GLib.Error:
            return
        onFileChosen(file.get_path())

    fileWindow.open(window, None, onChosen)

def searchSgdb(title, window):
    def onSearchLaunched(launcher, result):
        try: 
            launcher.launch_finish(result)
            print(result)
        except GLib.Error as e:
            print(e)
            pass

    searchUrl = f"https://www.steamgriddb.com/search/grids?term={quote(title)}"
    launcher = Gtk.UriLauncher.new(searchUrl)
    launcher.launch(window, None, onSearchLaunched)