# -*- mode: python ; coding: utf-8 -*-
# Receta de PyInstaller para empaquetar Bananocat.
# Se usa con:  pyinstaller bananocat.spec --noconfirm --clean   (o con build.bat)
#
# Genera una CARPETA (dist/Bananocat/) en vez de un solo .exe:
# arranca más rápido y los antivirus lo marcan mucho menos,
# porque no tiene que descomprimirse en una carpeta temporal al abrirse.

a = Analysis(
    ['main.py'],
    datas=[('assets', 'assets')],   # imágenes y fuente dentro del programa
    excludes=['tkinter'],
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,          # modo carpeta: las librerías van al lado del .exe
    name='Bananocat',
    icon='assets/cat/cat_icon.ico', # ícono del .exe en el explorador
    version='version_info.txt',     # nombre, versión y autor en Propiedades > Detalles
    console=False,                  # sin ventana negra de terminal
    upx=False,                      # UPX comprime el .exe pero dispara antivirus
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    name='Bananocat',
    upx=False,
)
