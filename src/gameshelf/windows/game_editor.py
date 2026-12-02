import gi
import string
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gtk, Adw, GLib
from pathlib import Path
from src.gameshelf.core.paths import uiPath, placeholderPath, DATA_DIR
from gameshelf.core.library import LibraryManager
import shutil
from gameshelf.core.library_builder import refreshSingleCover
from gameshelf.core.covers import downloadCover, searchSgdb, pickCoverFile
from urllib.parse import quote


editBuilder = Gtk.Builder()
uiPathEdit = Path(uiPath) / "game-edit.ui"
manager = LibraryManager()

def openEditWindow(
        game,
        window,
        gameCards,
        gamesList,
        showGames,
        getFilteredGames,
        currentSource,
        existingGames,
        refreshGamesList
    ):
    editBuilder.add_from_file(str(uiPathEdit))
    editWindow = editBuilder.get_object("gameEdit")

    header = editBuilder.get_object("header")
    title = Gtk.Label(label=f"{game.title} Settings")
    header.set_title_widget(title)

    coverPath = game.cover if game.cover else placeholderPath
    gameCover = editBuilder.get_object("gameCover")
    gameCover.set_filename(str(coverPath))

    coverButton = editBuilder.get_object("changeCover")
    coverButton.connect("activated", lambda button: changeCover(game, editWindow, gameCover, gameCards, existingGames))

    resetCoverButton = editBuilder.get_object("resetCover")
    resetCoverButton.connect("activated", lambda button: resetCover(game, gameCards, gameCover, existingGames, editWindow))

    hideSwitch = editBuilder.get_object("hideSwitch")
    favSwitch = editBuilder.get_object("favSwitch")

    hideManagerId = hideSwitch.connect("notify::active", lambda switch, pspec: onHideToggled(switch, switch.get_active(), game, existingGames, refreshGamesList, favSwitch, favManagerId))
    favManagerId = favSwitch.connect("notify::active", lambda switch, pspec: onFavToggled(switch, switch.get_active(), game, existingGames, refreshGamesList, hideSwitch, hideManagerId))
    
    favSwitch.set_active(game.favorite)
    hideSwitch.set_active(game.hidden)

    searchSgdbButton = editBuilder.get_object("searchSgdb")
    searchSgdbButton.connect("activated", lambda button: searchSgdb(game.title, editWindow))

    aboutGroup = editBuilder.get_object("aboutGroup")
    if game.source == "manual":
        currentTitle = Adw.EntryRow(title="Title", text=game.title, show_apply_button=True)
        currentCommand = Adw.EntryRow(title="Launch Command", text=" ".join(game.command), show_apply_button=True)
        aboutGroup.add(currentTitle)
        aboutGroup.add(currentCommand)
        currentTitle.connect("apply", lambda row: on_title_changed(row.get_text(), game, existingGames))
        currentCommand.connect("apply", lambda row: on_command_changed(row.get_text(), game, existingGames))
    else:
        currentTitle = Adw.ActionRow(title="Title", subtitle=game.title)
        currentCommand = Adw.ActionRow(title="Launch Command", subtitle=" ".join(game.command))
        aboutGroup.add(currentTitle)
        aboutGroup.add(currentCommand)

    delGame = editBuilder.get_object("delGame")
    delGame.connect("activated", lambda button: on_del_game(game, existingGames))

    editWindow.set_transient_for(window)
    editWindow.present()
    editWindow.set_focus(None)

    def on_title_changed(newTitle, game, existingGames):
        game.title = newTitle
        manager.save("games.json", existingGames.values())
        refreshGamesList()

    def on_command_changed(newCommand, game, existingGames):
        game.command = newCommand
        manager.save("games.json", existingGames.values())
        refreshGamesList()

    def on_del_game(game, existingGames):
        alert = Adw.AlertDialog.new(
            f"Delete {game.title}",
            f"Are you sure you want to delete {game.title}?"
        )
        alert.add_response("cancel", "No")
        alert.add_response("delete", "Yes")
        alert.set_response_appearance("delete", Adw.ResponseAppearance.DESTRUCTIVE)
        alert.set_default_response("cancel")
        alert.set_close_response("cancel")

        def onChoice(alert, result):
            response = alert.choose_finish(result)
            if response == "delete":
                del existingGames[game.id]
                manager.save("games.json", existingGames.values())
                refreshGamesList()
                editWindow.close()
        alert.choose(editWindow, None, onChoice)


def changeCover(game, window, gameCoverWidget, gameCards, existingGames):
    def onFileChosen(path):
        destination = DATA_DIR / "covers" / f"{game.id}.png"
        shutil.copy(path, destination)
        game.cover = str(destination)
        gameCoverWidget.set_filename(game.cover)
        refreshSingleCover(game, gameCards)

        manager.save("games.json", existingGames.values())

    pickCoverFile(window, onFileChosen)

def resetCover(game, gameCards, gameCoverWidget, existingGames,editWindow):
    download = downloadCover(game)
    if not download:
        game.cover = None
        gameCoverWidget.set_filename(str(placeholderPath))

        alert = Adw.AlertDialog.new(
            "No Cover Found",
            f"No cover for {game.title} found."
        )
        alert.add_response("ok", "OK")
        alert.set_default_response("ok")
        alert.set_close_response("ok")
        alert.present(editWindow)
    else:
        gameCoverWidget.set_filename(str(game.cover))
    refreshSingleCover(game, gameCards)

    manager.save("games.json", existingGames.values())

    
def onHideToggled(switch, state, game, existingGames, refreshGamesList, favSwitch, favManagerId):
    if state:
        game.hidden = True
        game.favorite = False
        with favSwitch.handler_block(favManagerId):
            favSwitch.set_active(game.favorite)
    else:
        game.hidden = False

    manager.save("games.json", existingGames.values())
    GLib.idle_add(refreshGamesList)

def onFavToggled(
    switch,
    state,
    game,
    existingGames,
    refreshGamesList,
    hideSwitch,
    hideManagerId
):
    if state:
        game.favorite = True
        game.hidden = False
        with hideSwitch.handler_block(hideManagerId):
            hideSwitch.set_active(game.hidden)
    else:
        game.favorite = False

    manager.save("games.json", existingGames.values())
    GLib.idle_add(refreshGamesList)

