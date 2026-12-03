custom_target( 'blueprints',
    command: [
        find_program('blueprint-compiler'),
        'batch-compile',
        '@OUTPUT@',
        '@CURRENT_SOURCE_DIR@',
        '@INPUT@',
        ],
    input: files(
        'game-edit.blp',
        'game-wizard.blp',
        'main.blp',
        'preferences.blp'
    ),
    output: '.',
    install: true,
    install_dir: pkgUiDir
 )

 install_data(
    files('placeholder.png', 'style.css'),
    install_dir: pkgUiDir
 )