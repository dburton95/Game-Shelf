# Game Shelf

A GTK4 + Libadwaita game launcher for Linux that gathers your games from every
source you actually use into one native GNOME shelf. Built as an actively maintained replacement for
[Cartridges](https://github.com/kra-mo/cartridges), which is no longer
maintained.

> **Status: early development.** Scanning, launching, adding/editing games,
> and a preferences window all work day-to-day; packaging is the main piece
> left (see [Roadmap](#roadmap)). Expect rough edges.

![Game Shelf main window](data/screenshots/main.png)

## What it does

Game Shelf scans your system for installed games and shows them all in a
single sidebar-filterable grid, with cover art pulled automatically from
[SteamGridDB](https://www.steamgriddb.com/). Click a game, it launches.

Sources currently supported:

- **Steam**
- **Lutris**
- **Heroic Games Launcher** (GOG, Epic, and Amazon/Nile storefronts, scanned
  and tracked separately)
- **Native Linux apps** (`.desktop` entries, filtered to the Games category)
- **Manual entries** (added by hand via the Add Game dialog, or edited
  in-place afterward)

Each source is re-scanned on launch, so newly installed games show up without
any manual step. Every importer can be individually disabled from
Preferences, and each source's games can be wiped and re-imported
independently.

Beyond the raw source list, the sidebar also has two filtered views:

- **Favorites** — games you've starred, regardless of source
- **Hidden** — games you've hidden from the main grid, regardless of source

A persistent search field in the sidebar filters the grid by title as you
type — it captures keystrokes anywhere in the window, so you don't need to
click into it first.

Per-game actions (via the edit screen, opened from a game's card) include:
toggling Favorite/Hidden, changing or re-downloading cover art (including a
direct SteamGridDB search), and deleting the game. Manually-added games can
also have their title and launch command edited in place.

## Running it

Game Shelf isn't packaged yet (see [Roadmap](#roadmap)) — for now, run it
straight from a clone.

**System dependencies** (install via your distro's package manager):
- Python 3
- PyGObject, with GTK 4 and Libadwaita 1 bindings
- `blueprint-compiler` (required — the compiled `.ui` files aren't tracked
  in git, so you need it to build them before the app will even start; see
  [UI files](#ui-files) below)

**Python dependencies:**
```sh
pip install --user requests
```

**Run:**
```sh
git clone https://github.com/dburton95/Game-Shelf.git
cd Game-Shelf
python main.py
```

### Cover art (optional)

Cover art is fetched from SteamGridDB and needs a free API key from
[steamgriddb.com](https://www.steamgriddb.com/). Enter it in
**Preferences → User Interface → SteamGridDB API Key** once the app is
running, or set it directly via GSettings using the schema in `data/`:

```sh
GSETTINGS_SCHEMA_DIR=data gsettings set io.github.dburton95.Game-Shelf steamgriddb-api-key "YOUR_KEY_HERE"
```

Without a key, games still appear and launch fine — they'll just show a
placeholder cover (or you can upload one manually per-game).

### UI files

The interface is written in [Blueprint](https://jwestman.pages.gitlab.gnome.org/blueprint-compiler/)
(`.blp` files under `src/ui/`), compiled to GTK's `.ui` XML format. The app
loads the compiled `.ui`, never the `.blp` directly — and those `.ui` files
are gitignored (generated output, not source), so on a fresh clone none of
them exist yet. Compile all four before the first run, and again any time
you change a `.blp` file:

```sh
blueprint-compiler compile src/ui/main.blp --output src/ui/main.ui
blueprint-compiler compile src/ui/game-edit.blp --output src/ui/game-edit.ui
blueprint-compiler compile src/ui/game-wizard.blp --output src/ui/game-wizard.ui
blueprint-compiler compile src/ui/preferences.blp --output src/ui/preferences.ui
```

## Project layout

```
main.py                        # app entry point and GTK window wiring
src/gameshelf/core/
  models.py                    # Game data model + GameCard widget wrapper
  library.py                   # load/merge/save for games.json
  library_builder.py           # orchestrates all importers + cover fetching
  host.py                      # launches games (handles Flatpak sandboxing)
  covers.py                    # SteamGridDB cover art fetching/search
  paths.py                     # shared filesystem paths
  importers/                   # one module per source (steam, lutris, ...)
src/gameshelf/windows/
  game_editor.py                # per-game edit window (hide/favorite/cover/delete)
  game_wizard.py                 # Add Game dialog
  preferences.py                 # preferences window
src/ui/                        # Blueprint (.blp) UI source + compiled .ui
data/                          # GSettings schema, cached cover art
```

## Roadmap

- [ ] Meson build + Flatpak packaging (app ID settled as
      `io.github.dburton95.Game-Shelf`; manifest/desktop/metainfo files not
      started yet)

## License

[GPL-3.0](LICENSE)
