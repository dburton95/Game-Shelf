import json
from gi.repository import GLib, Gio
from gameshelf.core.library import LibraryManager
from gameshelf.core.importers import desktop, heroic, steam, lutris
from gameshelf.core.covers import downloadCover
from pathlib import Path
from gameshelf.core.paths import GAMES_FILE, COVER_DIR

manager = LibraryManager()


def buildGamesList(existingGames, onLibraryUpdated, onCoverUpdated, onCoverProgress, onCoversFinished):
    settings = Gio.Settings.new("io.github.dburton95.Game-Shelf")
    existingById = manager.list_by_id(existingGames)
    desktopGames = desktop.run() if settings.get_boolean("desktop-state") else None
    heroicGames = heroic.run() if settings.get_boolean("heroic-state") else None
    steamGames = steam.run() if settings.get_boolean("steam-state") else None
    lutrisGames = lutris.run() if settings.get_boolean("lutris-state") else None

    existingById = manager.merge(existingById, desktopGames, "desktop")
    for source, games in heroicGames.items():
        existingById = manager.merge(existingById, games, source)
    existingById = manager.merge(existingById, steamGames, "steam")
    existingById = manager.merge(existingById, lutrisGames, "lutris")

    totalGames = len(existingById)

    manager.save(GAMES_FILE, existingById.values())

    GLib.idle_add(onLibraryUpdated)
    refreshCovers(onCoverUpdated, existingById, onCoverProgress, totalGames, onCoversFinished)
    


def refreshSingleCover(game, gameCards):
    if game.id in gameCards:
        gameCards[game.id].updateCover(game.cover)


def refreshCovers(onCoverUpdated, existingById, onCoverProgress, totalGames, onCoversFinished):
    for index, game in enumerate(existingById.values(), start=1):
        GLib.idle_add(onCoverProgress, index, totalGames)
        coverPath = COVER_DIR / f"{game.id}.png"
        if coverPath.exists():
            game.cover = str(coverPath)
            GLib.idle_add(onCoverUpdated, game)
            continue
        if downloadCover(game):
            GLib.idle_add(onCoverUpdated, game)

    manager.save(GAMES_FILE, existingById.values())
    GLib.idle_add(onCoversFinished)
