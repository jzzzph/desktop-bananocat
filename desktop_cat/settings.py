from PySide6.QtCore import QSettings

# Valores por defecto de cada ajuste
DEFAULTS = {
    "scale_percent": 100,   # tamaño del gato
    "messages": True,       # mostrar mensajes
    "stay_still": False,    # quedarse quieto (no correr)
}


class Settings:
    """Guarda los ajustes entre ejecuciones.

    QSettings los guarda en el registro de Windows, así que al volver a abrir
    el bananocat recuerda el tamaño y las opciones que elegiste.
    """

    def __init__(self):
        self._store = QSettings("Bananocat", "Bananocat")

    def get(self, key):
        default = DEFAULTS[key]
        return self._store.value(key, default, type=type(default))

    def set(self, key, value):
        self._store.setValue(key, value)
