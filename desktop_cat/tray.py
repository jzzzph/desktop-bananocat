from PySide6.QtCore import Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from desktop_cat.paths import TRAY_ICON


class TrayIcon(QSystemTrayIcon):
    # Avisa que el usuario quiere abrir los ajustes (main.py decide qué hacer)
    settings_requested = Signal()

    def __init__(self):
        super().__init__()

        self.setIcon(QIcon(str(TRAY_ICON)))
        self.setToolTip("Bananocat")

        self.menu = QMenu()
        settings_action = self.menu.addAction("Ajustes")
        settings_action.triggered.connect(self.settings_requested.emit)
        self.menu.addSeparator()
        quit_action = self.menu.addAction("Salir")
        quit_action.triggered.connect(QApplication.quit)

        self.setContextMenu(self.menu)

        # Clic izquierdo en el ícono también abre los ajustes
        self.activated.connect(self._on_activated)

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.settings_requested.emit()
