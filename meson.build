project(
    'game-shelf',
    version: '0.1.0',
    meson_version: '>= 0.59.0',
    license: 'GPL-3.0-or-later'
)

pkgDataDir = join_paths(get_option('prefix'), get_option('datadir'), meson.project_name())
pkgUiDir = join_paths(pkgDataDir, 'ui')

subdir('data')
subdir('src')

gnome = import('gnome')
gnome.post_install(glib_compile_schemas: true)
