import getpass

from PySide6.QtCore import QObject, Signal
from PySide6.QtNetwork import QLocalServer, QLocalSocket

CONNECT_TIMEOUT_MS = 300


class SingleInstance(QObject):
    """Evita que se abran dos gatos.

    La primera copia del programa abre un "canal" con nombre (QLocalServer).
    Si se abre una segunda copia, se conecta a ese canal, avisa y se cierra.
    """

    # La copia que ya estaba abierta recibe esta señal cuando alguien intenta abrir otra
    another_launched = Signal()

    def __init__(self):
        super().__init__()
        # Un nombre por usuario de Windows, para no chocar si hay varias sesiones abiertas
        self._name = f"bananocat-{getpass.getuser()}"
        self._server = None

    def already_running(self):
        """True si ya hay un Bananocat abierto (y le avisa). Si no, empieza a escuchar."""
        socket = QLocalSocket()
        socket.connectToServer(self._name)
        if socket.waitForConnected(CONNECT_TIMEOUT_MS):
            socket.disconnectFromServer()
            return True

        # Si el programa se cerró mal, puede quedar un canal viejo: se limpia antes de crear uno
        QLocalServer.removeServer(self._name)
        self._server = QLocalServer(self)
        self._server.newConnection.connect(self._on_new_connection)
        self._server.listen(self._name)
        return False

    def _on_new_connection(self):
        connection = self._server.nextPendingConnection()
        connection.disconnected.connect(connection.deleteLater)
        self.another_launched.emit()
