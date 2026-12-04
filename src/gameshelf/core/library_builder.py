import json
from gi.repository import GLib, Gio
from gameshelf.core.library import LibraryManager
from gameshelf.core.importers import desktop, heroic, steam, lutris
from gameshelf.core.covers import downloadCover, InvalidApiKeyError
from pathlib import Path
from gameshelf.core.paths import GAMES_FILE, COVER_DIR
import logging

logger = logging.getLogger(__name__)
manager = LibraryManager()


def buildGamesList(existingGames, onLibraryUpdated, onCoverUpdated, onCoverProgress, onCoversFinished, onMissingApiKey, onInvalidApiKey):
    settings = Gio.Settings.new("io.github.dburton95.Game-Shelf")
    existingById = manager.list_by_id(existingGames)

    try:
        desktopGames = desktop.run() if settings.get_boolean("desktop-state") else None
    except Exception:
        logger.exception("Desktop importer failed")
        desktopGames = None

    try:
        heroicGames = heroic.run() if settings.get_boolean("heroic-state") else None
    except Exception:
        logger.exception("Heroic import failed")
        heroicGames = None
    
    try:
        steamGames = steam.run() if settings.get_boolean("steam-state") else None
    except Exception:
        logger.exception("Steam importer failed")
        steamGames = None

    try:
        lutrisGames = lutris.run() if settings.get_boolean("lutris-state") else None
    except Exception:
        logger.exception("Lutris importer failed")
        lutrisGames = None

    existingById = manager.merge(existingById, desktopGames, "desktop")
    for source, games in (heroicGames or {}).items():
        existingById = manager.merge(existingById, games, source)
    existingById = manager.merge(existingById, steamGames, "steam")
    existingById = manager.merge(existingById, lutrisGames, "lutris")

    totalGames = len(existingById)

    manager.save(GAMES_FILE, existingById.values())

    GLib.idle_add(onLibraryUpdated)
    if not settings.get_string("steamgriddb-api-key"):
        GLib.idle_add(onMissingApiKey)
    else:
        refreshCovers(onCoverUpdated, existingById, onCoverProgress, totalGames, onCoversFinished, onInvalidApiKey)
    


def refreshSingleCover(game, gameCards):
    if game.id in gameCards:
        gameCards[game.id].updateCover(game.cover)


def refreshCovers(onCoverUpdated, existingById, onCoverProgress, totalGames, onCoversFinished, onInvalidApiKey):
    for index, game in enumerate(existingById.values(), start=1):
        GLib.idle_add(onCoverProgress, index, totalGames)
        coverPath = COVER_DIR / f"{game.id}.png"
        if coverPath.exists():
            game.cover = str(coverPath)
            GLib.idle_add(onCoverUpdated, game)
            continue
        try:
            if downloadCover(game):
                GLib.idle_add(onCoverUpdated, game)
        except InvalidApiKeyError:
            GLib.idle_add(onInvalidApiKey)
            manager.save(GAMES_FILE, existingById.values())
            return

    manager.save(GAMES_FILE, existingById.values())
    GLib.idle_add(onCoversFinished)
