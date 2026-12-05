import logging
import os
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

# El .exe no tiene consola, así que los errores se guardan en un archivo:
# C:\Users\<usuario>\AppData\Local\Bananocat\bananocat.log
LOG_DIR = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "Bananocat"
LOG_FILE = LOG_DIR / "bananocat.log"

LOG_MAX_BYTES = 200_000  # al llegar a este tamaño se empieza un archivo nuevo


def setup_logging():
    """Prepara el registro de errores. Solo usa la librería estándar, así funciona antes de cargar Qt."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    handlers = [RotatingFileHandler(LOG_FILE, maxBytes=LOG_MAX_BYTES, backupCount=1, encoding="utf-8")]
    if sys.stderr is not None:
        # Ejecutando con "python main.py" también se ve en la terminal
        handlers.append(logging.StreamHandler())

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=handlers,
    )

    # Cualquier error que nadie atrape (incluidos los de dentro del event loop) pasa por aquí
    sys.excepthook = _log_uncaught
    logging.info("Bananocat iniciado")


def _log_uncaught(exc_type, exc, tb):
    logging.critical("Error no controlado", exc_info=(exc_type, exc, tb))


def show_fatal_error(exc):
    """Registra un error que impide arrancar y avisa con una ventana de Windows."""
    logging.critical("Bananocat no pudo iniciar", exc_info=exc)
    message = f"Bananocat no pudo iniciar.\n\n{exc}\n\nLos detalles están en:\n{LOG_FILE}"

    if sys.platform == "win32":
        import ctypes
        MB_ICONERROR = 0x10
        ctypes.windll.user32.MessageBoxW(0, message, "Bananocat", MB_ICONERROR)
