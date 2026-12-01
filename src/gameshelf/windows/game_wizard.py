import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gtk, Adw, Gdk, GLib
from pathlib import Path
from src.gameshelf.core.paths import uiPath, placeholderPath, DATA_DIR
from src.gameshelf.core.models import Game
from src.gameshelf.core.covers import fetchCoverBytes, searchSgdb, pickCoverFile
import shlex
from src.gameshelf.core.library import LibraryManager

builder = Gtk.Builder()
uiPathWizard = Path(uiPath) / "game-wizard.ui"
pendingCoverBytes = None
manager = LibraryManager()

def openGameWizard(window, existingById, refreshGamesList):
    builder.add_from_file(str(uiPathWizard))
    wizardWindow = builder.get_object("gameWizard")

    #Intial placeholder image
    newGameCover = builder.get_object("newGameCover")
    newGameCover.set_filename(str(placeholderPath))

    title = builder.get_object("title")
    command = builder.get_object("command")

    getCover = builder.get_object("getCover")
    getCover.connect("activated", lambda button: get_cover(title, newGameCover, wizardWindow))

    searchSgdbButton = builder.get_object("searchSgdb")
    searchSgdbButton.connect("activated", lambda button: searchSgdb(title.get_text(), wizardWindow))

    uploadCover = builder.get_object("uploadCover")
    uploadCover.connect("activated", lambda button: pick_cover(wizardWindow, newGameCover))

    addGame = builder.get_object("addGame")
    addGame.connect("activated", lambda button: create_game(title, command, pendingCoverBytes, existingById, refreshGamesList, wizardWindow))

    wizardWindow.set_transient_for(window)
    wizardWindow.present()

def get_cover(title, newGameCover, wizardWindow):
    global pendingCoverBytes
    defaultCoverBytes = fetchCoverBytes(title.get_text())
    if defaultCoverBytes is None:
        alert = Adw.AlertDialog.new(
            "No Cover Found",
            f"No cover for {title.get_text()} found."
            )
        alert.add_response("ok", "OK")
        alert.set_default_response("ok")
        alert.set_close_response("ok")
        alert.present(wizardWindow)
        return
    pendingCoverBytes = defaultCoverBytes
    defaultCover = Gdk.Texture.new_from_bytes(GLib.Bytes.new(defaultCoverBytes))
    newGameCover.set_paintable(defaultCover)

def pick_cover(window, newGameCover):
    def onFileChosen(path):
        global pendingCoverBytes
        pendingCoverBytes = Path(path).read_bytes()
        texture = Gdk.Texture.new_from_bytes(GLib.Bytes.new(pendingCoverBytes))
        newGameCover.set_paintable(texture)

    pickCoverFile(window, onFileChosen)

def create_game(
        title,
        command,
        pendingCoverBytes,
        existingById,
        refreshGamesList,
        wizardWindow
    ):
    manualIds = [
        int(game.id.split(":")[1])
        for game in existingById.values()
        if game.source == "manual"
    ]
    nextId = max(manualIds, default=0) + 1
    newId = f"manual:{nextId}"

    if pendingCoverBytes is not None:
        coverFile = DATA_DIR / f"covers/{newId}.png"
        coverFile.write_bytes(pendingCoverBytes)
        cover = str(coverFile)
    else:
        cover = None

    if title.get_text() is "" or command.get_text() is "":
        alert = Adw.AlertDialog.new(
            "Required Items Missing",
            "A title and launch command are required."
        )
        alert.add_response("ok", "OK")
        alert.set_default_response("ok")
        alert.set_close_response("ok")
        alert.present(wizardWindow)

    else: 
        newGame = Game(newId, title.get_text(), shlex.split(command.get_text()), "manual", cover, False)

        existingById[newId] = newGame
        manager.save("games.json", existingById.values())
        refreshGamesList()
        wizardWindow.close()



