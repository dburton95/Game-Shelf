# Game Shelf

A GTK4 + Libadwaita game launcher for Linux that gathers your games from every
source you actually use into one native GNOME shelf. Built as an actively maintained replacement for
[Cartridges](https://github.com/kra-mo/cartridges), which is no longer
maintained.

> **Status: early development.** Scanning, launching, adding/editing games,
> a preferences window, a Meson-based build, and Flatpak packaging all work
> day-to-day; Flathub submission is the main piece left (see
> [Roadmap](#roadmap)). Expect rough edges.

![Game Shelf main window](data/screenshots/main.png)

## What it does

Game Shelf scans your system for installed games and shows them all in a
single grid, with cover art pulled automatically from
[SteamGridDB](https://www.steamgriddb.com/). Click a game, it launches.

Sources currently supported:

- **Steam**
- **Lutris**
- **Heroic Games Launcher** 
- **Native Linux apps** (`.desktop` entries, filtered to the Games category)
- **Manual entries** (added by hand via the Add Game dialog, or edited
  in-place afterward)

Each source is re-scanned on launch, so newly installed games show up without
any manual step. Every importer can be individually disabled from
Preferences, and each source's games can be wiped and re-imported
independently. New games appear in the grid right away with a placeholder
cover, and a banner shows live progress while real cover art downloads in the
background.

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

Game Shelf isn't on Flathub yet (see [Roadmap](#roadmap)), but there are two
ways to get it running today.

### Option A: Flatpak (recommended)

Grab the latest `.flatpak` file from the
[Releases page](https://github.com/dburton95/Game-Shelf/releases) and
install it:

```sh
flatpak install --user game-shelf.flatpak
```

You'll also need the GNOME 51 runtime if you don't already have it:

```sh
flatpak install flathub org.gnome.Platform//51
```

To build the Flatpak yourself from a clone instead of using a release
artifact:

```sh
git clone https://github.com/dburton95/Game-Shelf.git
cd Game-Shelf
flatpak install flathub org.gnome.Sdk//51 org.gnome.Platform//51
flatpak-builder --user --install --force-clean build-dir io.github.dburton95.Game-Shelf.json
```

This builds every dependency (including `requests`) inside the sandbox from
pinned sources — no system-wide `pip install` needed for this path.

### Option B: Meson, from a clone

For development, or if you'd rather not use Flatpak at all, Game Shelf also
has a plain [Meson](https://mesonbuild.com/) build.

**System dependencies** (install via your distro's package manager):
- Python 3
- PyGObject, with GTK 4 and Libadwaita 1 bindings
- [Meson](https://mesonbuild.com/) and `ninja`
- `blueprint-compiler` (the build compiles `.blp` UI source to `.ui` for you
  — you just need the tool present on your system)

**Python dependencies:**
```sh
pip install --user requests
```

**Build, install, and run:**
```sh
git clone https://github.com/dburton95/Game-Shelf.git
cd Game-Shelf
meson setup builddir --prefix="$HOME/.local"
meson install -C builddir
game-shelf
```

`~/.local/bin` needs to be on your `PATH` for the `game-shelf` command to be
found — most modern distros (Fedora included) already add it automatically
if the directory exists. Re-run `meson install -C builddir` any time you
pull new changes; `meson setup` only needs to run once (or again if you want
to change the install prefix).

### Cover art (optional)

Cover art is fetched from SteamGridDB and needs a free API key from
[steamgriddb.com](https://www.steamgriddb.com/). Enter it in
**Preferences → User Interface → SteamGridDB API Key** once the app is
running, or set it directly via GSettings:

```sh
gsettings set io.github.dburton95.Game-Shelf steamgriddb-api-key "YOUR_KEY_HERE"
```

Without a key, games still appear and launch fine — they'll just show a
placeholder cover (or you can upload one manually per-game).

### UI files

The interface is written in [Blueprint](https://jwestman.pages.gitlab.gnome.org/blueprint-compiler/)
(`.blp` files under `src/ui/`), compiled to GTK's `.ui` XML format. This
compilation happens automatically as part of the Meson build — you don't
need to run `blueprint-compiler` by hand.

## Project layout

```
io.github.dburton95.Game-Shelf.json   # Flatpak manifest
meson.build                    # top-level build: project(), pkgdatadir, post-install hooks
data/meson.build                # GSettings schema, icon, desktop, metainfo install
src/meson.build                  # Python package install, generated config.py, launcher script
src/ui/meson.build                 # Blueprint compilation
src/gameshelf/
  main.py                      # app entry point and GTK window wiring
  config.py.in                  # template for the generated pkgdatadir config module
  core/
    models.py                    # Game data model + GameCard widget wrapper
    library.py                   # load/merge/save for games.json
    library_builder.py           # orchestrates all importers + cover fetching
    host.py                      # launches games (handles Flatpak sandboxing)
    covers.py                    # SteamGridDB cover art fetching/search
    paths.py                     # shared filesystem paths (pkgdatadir, XDG user data dir)
    importers/                   # one module per source (steam, lutris, ...)
  windows/
    game_editor.py                # per-game edit window (hide/favorite/cover/delete)
    game_wizard.py                 # Add Game dialog
    preferences.py                 # preferences window
src/ui/                        # Blueprint (.blp) UI source + compiled .ui
data/                          # GSettings schema, icon, .desktop file, metainfo, cached cover art
```

## Roadmap

- [x] Meson build system (Python package install, Blueprint compilation,
      GSettings schema install, generated launcher script)
- [x] Flatpak packaging (app ID: `io.github.dburton95.Game-Shelf`; manifest,
      app icon, `.desktop` file, and AppStream metainfo all in place and
      build-tested with `flatpak-builder`)
- [ ] Flathub submission

## License

[GPL-3.0](LICENSE)
