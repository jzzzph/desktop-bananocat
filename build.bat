@echo off
REM Genera el ejecutable de Bananocat y un ZIP listo para subir a GitHub Releases.
REM Uso: doble clic en este archivo, o escribe  .\build.bat  en la terminal del proyecto.

cd /d "%~dp0"

REM Usamos directamente el Python del entorno virtual (sin "activar"), asi no
REM importa si la carpeta del proyecto se movio de lugar.
set "PY=.venv\Scripts\python.exe"

if not exist "%PY%" (
    echo No se encontro el entorno virtual .venv
    exit /b 1
)

"%PY%" -c "import PySide6" 2>nul || (
    echo El entorno virtual no tiene PySide6. Ejecuta: "%PY%" -m pip install -r requirements.txt
    exit /b 1
)

REM Si Bananocat esta abierto, bloquea los archivos de dist: lo cerramos
taskkill /im Bananocat.exe /f >nul 2>&1

echo Instalando PyInstaller...
"%PY%" -m pip install pyinstaller --quiet || exit /b 1

echo Empaquetando Bananocat...
"%PY%" -m PyInstaller bananocat.spec --noconfirm --clean || exit /b 1

echo Comprimiendo en ZIP...
REM Se reintenta unas veces porque el antivirus a veces revisa los archivos recien creados
powershell -NoProfile -Command "$ErrorActionPreference='Stop'; for ($i = 1; $i -le 5; $i++) { try { Compress-Archive -Path 'dist\Bananocat' -DestinationPath 'dist\Bananocat-windows.zip' -Force; exit 0 } catch { Start-Sleep -Seconds 3 } }; exit 1"
if errorlevel 1 (
    echo No se pudo crear el ZIP. Cierra Bananocat.exe y vuelve a ejecutar build.bat
    pause
    exit /b 1
)

echo.
echo Listo:
echo   dist\Bananocat\Bananocat.exe   (para probarlo)
echo   dist\Bananocat-windows.zip     (para subirlo a GitHub Releases)
pause
