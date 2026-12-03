subdir('ui')

pymod = import('python')
python = pymod.find_installation('python3')

python.install_sources(
    files(
        'gameshelf/core/covers.py',
        'gameshelf/core/host.py',
        'gameshelf/core/library_builder.py',
        'gameshelf/core/library.py',
        'gameshelf/core/models.py',
        'gameshelf/core/paths.py'
    ),
    subdir: 'gameshelf/core'
)

python.install_sources(
    files(
        'gameshelf/windows/game_editor.py',
        'gameshelf/windows/game_wizard.py',
        'gameshelf/windows/preferences.py'
    ),
    subdir: 'gameshelf/windows'
)

python.install_sources(
    files(
        'gameshelf/core/importers/desktop.py',
        'gameshelf/core/importers/heroic.py',
        'gameshelf/core/importers/lutris.py',
        'gameshelf/core/importers/manual.py',
        'gameshelf/core/importers/steam.py'
    ),
    subdir: 'gameshelf/core/importers'
)

python.install_sources('gameshelf/main.py', subdir: 'gameshelf')

conf = configuration_data()
conf.set('pkgdatadir', pkgDataDir)
conf.set('pythondir', python.get_install_dir())

configure_file(
    input: 'gameshelf/config.py.in',
    output: 'config.py',    
    configuration: conf,
    install: true,
    install_dir: python.get_install_dir(subdir: 'gameshelf')
)

configure_file(
    input: 'gameshelf/bin.in',
    output: 'game-shelf',
    configuration: conf,
    install: true,
    install_dir: get_option('bindir'),
    install_mode: 'rwxr-xr-x'
)