from pathlib import Path
import json
from gameshelf.core.models import Game
from gameshelf.core.library import LibraryManager
from gameshelf.core.paths import GAMES_FILE


def run():
    heroicPaths = {
        "native": Path.home() / ".config/heroic",
        "flatpak": Path.home() / ".var/app/com.heroicgameslauncher.hgl/config/heroic"
    }

    gogNewGames = []
    epicNewGames = []
    amazonNewGames = []
    manager = LibraryManager()
    existingGames = manager.load(GAMES_FILE)
    existingById = manager.list_by_id(existingGames)
    for label, filePath in heroicPaths.items():
        if filePath.exists():
            
            ### GOG
            try:
                with open(filePath / "gog_store/installed.json") as f:
                    gogGamesList = json.loads(f.read())
                gogGames = gogGamesList["installed"]
                for game in gogGames:
                    if not game["is_dlc"]:
                        gogId = game["appName"]
                        installPath = game["install_path"]
                        with open(Path(installPath) / f"goggame-{gogId}.info") as f:
                            infoFile = json.loads(f.read())

                        title = infoFile["name"]
                        id = f"heroic-gog:{gogId}"
                        command = ["xdg-open", f"heroic://launch?appName={gogId}&runner=gog&gui=false"]
                        game = Game(id, title, list(command), source="heroic-gog")
                        gogNewGames.append(game)
            except FileNotFoundError:
                print("No GOG games found.")

            
            ### Epic Games
            try:
                with open(filePath / "legendaryConfig/legendary/installed.json") as f:
                    epicGamesList = json.loads(f.read())
                for id, game in epicGamesList.items():
                    if not game["is_dlc"]:
                        epicId = game["app_name"]
        
                        title = game["title"]
                        id = f"heroic-epic:{epicId}"
                        command = ["xdg-open", f"heroic://launch?appName={epicId}&runner=legendary&gui=false"]
                        game = Game(id, title, list(command), source="heroic-epic")
                        epicNewGames.append(game)
            except FileNotFoundError:
                print("No Epic games found.")


            ### Amazon Games
            try:
                with open(filePath / "nile_config/nile/installed.json") as f:
                    installedGamesList = json.loads(f.read())
                with open(filePath / "nile_config/nile/library.json") as f:
                    allGamesList = json.loads(f.read())
                allGamesIds = {g["product"]["id"] for g in allGamesList}
                titlesById = {g["product"]["id"]: g["product"]["title"] for g in allGamesList}
                for installedGame in installedGamesList:
                    if installedGame["id"] in titlesById:
                        amazonId = installedGame["id"]

                        title = titlesById[installedGame["id"]]
                        id = f"heroic-amazon:{amazonId}"
                        command = ["xdg-open", f"heroic://launch?appName={amazonId}&runner=nile&gui=false"]
                        game = Game(id, title, list(command), source="heroic-amazon")
                        amazonNewGames.append(game)
            except FileNotFoundError:
                print("No Amazon games found.")

            return {
                "heroic-gog": gogNewGames,
                "heroic-epic": epicNewGames,
                "heroic-amazon": amazonNewGames,
            }