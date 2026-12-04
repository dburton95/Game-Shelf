import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gtk, Adw, Gio
from pathlib import Path
from gameshelf.core.paths import uiPath, GAMES_FILE
from gameshelf.core.library import sources, LibraryManager

prefBuilder = Gtk.Builder()
uiPathPref = Path(uiPath) / "preferences.ui"
manager = LibraryManager()


def openPrefWindow(window, existingGames, refreshGamesList, triggerGameScan):
    prefBuilder.add_from_file(str(uiPathPref))
    prefWindow = prefBuilder.get_object("preferences")
    mainWindow = prefBuilder.get_object("main")

    settings = Gio.Settings.new("io.github.dburton95.Game-Shelf")

    rowMax = prefBuilder.get_object("rowMax")
    settings.bind("max-games-per-row", rowMax, "selected", Gio.SettingsBindFlags.DEFAULT)

    importerList = prefBuilder.get_object("importerList")
    cleanupOptions = prefBuilder.get_object("cleanupOptions")
    for source in sources:
        if source in ("all", "hidden", "favorites"):
            continue
        if source != "manual":
            #Importer toggles
            box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
            switch = Adw.SwitchRow(title=source.capitalize())
            importerList.add(switch)
            settings.bind(f"{source}-state", switch, "active", Gio.SettingsBindFlags.DEFAULT)

            #Reset buttons
        resetButton = Adw.ButtonRow(title=f"Remove all {source.capitalize()} games")
        resetButton.add_css_class("destructive-action")
        resetButton.connect("activated", lambda row, source=source: resetSourceList(source, existingGames))
        cleanupOptions.add(resetButton)

    resetGamesList = prefBuilder.get_object("resetGamesList")
    resetGamesList.connect("activated", lambda row: wipeCache())

    apiKey = prefBuilder.get_object("apiKey")
    apiKey.set_text(settings.get_string("steamgriddb-api-key"))
    apiKey.connect("apply", lambda row: settings.set_string("steamgriddb-api-key", row.get_text()))
    apiKey.connect("apply", lambda row: triggerGameScan())

    prefWindow.set_transient_for(window)
    prefWindow.present()

    def resetSourceList(source, existingGames):
        alert = Adw.AlertDialog.new(
            "Are you sure?",
            f"This will remove all {source.capitalize()} games and reset any {source.capitalize()} games marked as hidden."
        )
        alert.add_response("cancel", "Cancel")
        alert.add_response("reset", f"Reset {source.capitalize()} Games")
        alert.set_response_appearance("reset", Adw.ResponseAppearance.DESTRUCTIVE)
        alert.set_default_response("cancel")
        alert.set_close_response("cancel")

        def onChoice(alert, result):
            response = alert.choose_finish(result)
            if response == "reset":
                for id, game in list(existingGames.items()):
                    if game.source == source or (source == "heroic" and game.source in ("heroic-gog", "heroic-epic", "heroic-amazon")):
                        del existingGames[id]
                manager.save(GAMES_FILE, existingGames.values())
                refreshGamesList()
        alert.choose(prefWindow, None, onChoice)

    def wipeCache():
        alert = Adw.AlertDialog.new(
            "Are you sure?",
            "This will remove all games and reset anything marked as hidden."
        )
        alert.add_response("cancel", "Cancel")
        alert.add_response("reset", "Reset Games")
        alert.set_response_appearance("reset", Adw.ResponseAppearance.DESTRUCTIVE)
        alert.set_default_response("cancel")
        alert.set_close_response("cancel")

        def onChoice(alert, result):
            response = alert.choose_finish(result)
            if response == "reset":
                manager.save(GAMES_FILE, [])
                refreshGamesList()

        alert.choose(prefWindow, None, onChoice)