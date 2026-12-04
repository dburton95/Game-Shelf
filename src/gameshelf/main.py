import sys
import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gtk, Adw, Gdk, Gio
from pathlib import Path
from gameshelf.core.library import LibraryManager, sources
from gameshelf.core.host import HostRunner
from gameshelf.core.models import GameCard
from gameshelf.core.library_builder import buildGamesList, refreshSingleCover
from gameshelf.core.paths import uiPath, GAMES_FILE
from gameshelf.windows.game_editor import openEditWindow
from concurrent.futures import ThreadPoolExecutor
from gameshelf.windows.preferences import openPrefWindow
from gameshelf.windows.game_wizard import openGameWizard
import logging


builder = Gtk.Builder()
mainUiPath = Path(uiPath) / "main.ui"
manager = LibraryManager()
currentSource = "all"
existingById = manager.list_by_id(manager.load(GAMES_FILE))
scanExecutor = ThreadPoolExecutor(max_workers=1)
settings = Gio.Settings.new("io.github.dburton95.Game-Shelf")

def on_invalid_api_key():
    loadBanner.set_button_label("Preferences")
    loadBanner.set_button_style("suggested")
    loadBanner.set_action_name("app.preferences")
    loadBanner.set_title("Steam Grid DB rejected API key. Covers will not be downloaded.")
    loadBanner.set_revealed(True)

def on_missing_api_key():
    loadBanner.set_button_label("Preferences")
    loadBanner.set_button_style("suggested")
    loadBanner.set_action_name("app.preferences")
    loadBanner.set_title("Missing Steam Grid DB API key. Covers will not be downloaded.")
    loadBanner.set_revealed(True)

def on_cover_progress(current, total):
    loadBanner.set_revealed(True)
    loadBanner.set_title(f"Fetching covers... ({current}/{total})")

def on_covers_finished():
    loadBanner.set_revealed(False)

def refreshGamesList():
    freshGames = manager.list_by_id(manager.load(GAMES_FILE))
    for id in list(existingById.keys()):
        if id not in freshGames:
            del existingById[id]
    for id, freshGame in freshGames.items():
        if id in existingById:
            existingById[id].__dict__.update(freshGame.__dict__)
        else:
            existingById[id] = freshGame
    filtered = getFilteredGames(currentSource, existingById.values())
    gamesList.remove_all()
    showGames(filtered)

gameCards = {}

def showGames(list):
    gameCards.clear()
    for game in sorted(list, key=lambda game: game.title):
        entry = GameCard(game, on_edit_clicked)
        gameCards[game.id] = entry
        gamesList.append(entry.widget)
        entry.widget.get_parent().set_valign(Gtk.Align.START)
    gamesList.invalidate_filter()

def buildSourceList():
    sourceList = builder.get_object("sourceList")
    for source in sources:
        entry = Adw.SidebarItem(title=source.capitalize())
        sourceList.append(entry)


def on_activate(app):
    global gamesList, existingById, window, loadBanner

    stylePath = f"{uiPath}/style.css"
    cssProvider = Gtk.CssProvider()
    cssProvider.load_from_path(str(stylePath))

    Gtk.StyleContext.add_provider_for_display(
        Gdk.Display.get_default(),
        cssProvider,
        Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
    )

    existingById = manager.list_by_id(manager.load(GAMES_FILE))
    builder.add_from_file(str(mainUiPath))
    window = builder.get_object("main")
    window.set_application(app)

    gamesList = builder.get_object("gamesList")
    rowMaxIndex = settings.get_uint("max-games-per-row")
    maxPerRow = rowMaxIndex + 2
    gamesList.set_max_children_per_line(maxPerRow)
    settings.connect("changed::max-games-per-row", on_max_games_per_row_changed)
    gamesList.connect("child-activated", on_game_clicked)
    gamesList.set_filter_func(filter_game_card)

    loadBanner = builder.get_object("loadBanner")

    searchEntry = builder.get_object("searchEntry")
    searchEntry.connect("search-changed", on_search_changed)

    filtered = getFilteredGames(currentSource, existingById.values())
    showGames(filtered)
      
    buildSourceList()

    sidebar = builder.get_object("sidebar")
    sidebar.connect("activated", on_source_clicked)
    sidebar.set_selected(1)

    rescan_action = Gio.SimpleAction.new("rescan", None)
    rescan_action.connect("activate", lambda action, param: triggerGameScan())
    app.add_action(rescan_action)

    prefs_action = Gio.SimpleAction.new("preferences", None)
    prefs_action.connect(
        "activate",
        lambda action, param: openPrefWindow(window, existingById, refreshGamesList, triggerGameScan)
    )
    app.add_action(prefs_action)

    #Add Game Button
    addGame = builder.get_object("addGame")
    addGame.connect("clicked", on_addGame_clicked)

    window.present()
    triggerGameScan()


currentSearchText = ""

def triggerGameScan():
    scanExecutor.submit(buildGamesList, list(existingById.values()), refreshGamesList, lambda game: refreshSingleCover(game, gameCards), on_cover_progress, on_covers_finished, on_missing_api_key, on_invalid_api_key)

def on_search_changed(entry):
    global currentSearchText
    currentSearchText = entry.get_text().lower()
    gamesList.invalidate_filter()
    Gtk.Editable.get_delegate(entry).grab_focus_without_selecting()

def filter_game_card(child):
    game = child.get_child().entryRef.game
    return currentSearchText in game.title.lower()


def on_game_clicked(flowbox, row):
    entry = row.get_child().entryRef
    HostRunner().run(entry.game.command)
    window.get_application().quit()


def getFilteredGames(source, list):
    if source == "hidden":
        filtered = [game for game in existingById.values() if game.hidden]
    elif source == "all":
        filtered = [game for game in existingById.values() if not game.hidden]
    elif source == "heroic":
        filtered = [game for game in existingById.values() if game.source in ["heroic-gog", "heroic-epic", "heroic-amazon"] and not game.hidden]
    elif source == "favorites":
        filtered = [game for game in existingById.values() if game.favorite and not game.hidden]
    else:
        filtered = [game for game in existingById.values() if game.source == source and not game.hidden]
    return filtered

def on_source_clicked(sidebar, index):
    global currentSource
    currentSource = sources[index]
    filtered = getFilteredGames(currentSource, existingById.values())
    gamesList.remove_all()
    showGames(filtered)

def on_addGame_clicked(button):
    openGameWizard(
        window,
        existingById,
        refreshGamesList
    )

def on_edit_clicked(game):
    openEditWindow(
        game,
        window,
        gameCards,
        gamesList,
        showGames,
        getFilteredGames,
        currentSource,
        existingById,
        refreshGamesList
    )

def on_max_games_per_row_changed(settings, key):
    index = settings.get_uint(key)
    gamesList.set_max_children_per_line(index + 2)


def main():
    logging.basicConfig(level=logging.INFO)
    app = Adw.Application(application_id="io.github.dburton95.Game-Shelf")
    app.connect("activate", on_activate)
    app.run(sys.argv)