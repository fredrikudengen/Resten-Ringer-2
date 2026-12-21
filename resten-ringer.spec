# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['src/app/main.py'],
    pathex=['.'],
    binaries=[],
    datas=[('src/rooms/maps', 'src/rooms/maps'), ('assets', 'assets')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
# Råopptak og arbeidsfiler for lyd (assets/sfx/lydopptak/) skal ikke med i spillet,
# bare de ferdige lydene i assets/sfx/.
a.datas = [d for d in a.datas if "lydopptak" not in d[0].replace("\\", "/").split("/")]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    exclude_binaries=False,
    name='main',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
