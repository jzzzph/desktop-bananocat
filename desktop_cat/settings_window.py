from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QGuiApplication, QPixmap
from PySide6.QtWidgets import (
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from desktop_cat.paths import TRAY_ICON

SCALE_STEP = 25                  # el slider avanza de 25 en 25 %
SCALE_RANGE = (50, 200)          # tamaño mínimo y máximo, en %
ICON_SIZE = 24


class TitleBar(QFrame):
    """Barra de título propia: la ventana no tiene bordes de Windows."""

    def mousePressEvent(self, event):
        # Le pedimos a Windows que mueva la ventana mientras se arrastra la barra
        if event.button() == Qt.MouseButton.LeftButton:
            self.window().windowHandle().startSystemMove()


class SettingsWindow(QWidget):
    """Ventana de ajustes con el estilo pixel art del bananocat."""

    # Señales: la ventana avisa de los cambios y main.py las conecta con el gato
    scale_changed = Signal(float)
    messages_toggled = Signal(bool)
    stay_still_toggled = Signal(bool)
    talk_requested = Signal()

    def __init__(self, settings):
        super().__init__()
        self.settings = settings

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # Panel con fondo y borde (el estilo está en style.py)
        panel = QFrame(self)
        panel.setObjectName("settingsPanel")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(panel)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._build_title_bar())
        layout.addWidget(self._build_body())

        self._load_values()
        self.setFixedWidth(260)
        self.adjustSize()

    # ---------- Construcción ----------

    def _build_title_bar(self):
        bar = TitleBar()
        bar.setObjectName("titleBar")

        icon = QLabel()
        pixmap = QPixmap(str(TRAY_ICON)).scaled(
            ICON_SIZE, ICON_SIZE,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        icon.setPixmap(pixmap)

        title = QLabel("Bananocat")
        title.setObjectName("titleLabel")

        close_button = QPushButton("x")
        close_button.setObjectName("closeButton")
        close_button.setCursor(Qt.CursorShape.PointingHandCursor)
        close_button.clicked.connect(self.hide)

        row = QHBoxLayout(bar)
        row.setContentsMargins(8, 4, 4, 4)
        row.setSpacing(6)
        row.addWidget(icon)
        row.addWidget(title)
        row.addStretch()
        row.addWidget(close_button)
        return bar

    def _build_body(self):
        body = QWidget()
        column = QVBoxLayout(body)
        column.setContentsMargins(14, 12, 14, 14)
        column.setSpacing(10)

        # Tamaño
        size_row = QHBoxLayout()
        size_row.addWidget(QLabel("Tamaño"))
        size_row.addStretch()
        self.scale_value = QLabel()
        size_row.addWidget(self.scale_value)
        column.addLayout(size_row)

        # El slider trabaja en "pasos": 2 = 50 %, 4 = 100 %, 8 = 200 %
        self.scale_slider = QSlider(Qt.Orientation.Horizontal)
        self.scale_slider.setRange(SCALE_RANGE[0] // SCALE_STEP, SCALE_RANGE[1] // SCALE_STEP)
        self.scale_slider.setPageStep(1)
        self.scale_slider.valueChanged.connect(self._on_scale_changed)
        column.addWidget(self.scale_slider)

        # Opciones
        self.messages_check = QCheckBox("Mostrar mensajes")
        self.messages_check.toggled.connect(self._on_messages_toggled)
        column.addWidget(self.messages_check)

        self.still_check = QCheckBox("Quedarse quieto")
        self.still_check.toggled.connect(self._on_stay_still_toggled)
        column.addWidget(self.still_check)

        # Acciones
        talk_button = QPushButton("Decir algo")
        talk_button.setCursor(Qt.CursorShape.PointingHandCursor)
        talk_button.clicked.connect(self.talk_requested.emit)
        column.addWidget(talk_button)

        return body

    def _load_values(self):
        percent = self.settings.get("scale_percent")
        self.scale_slider.setValue(percent // SCALE_STEP)
        self.scale_value.setText(f"{percent}%")
        self.messages_check.setChecked(self.settings.get("messages"))
        self.still_check.setChecked(self.settings.get("stay_still"))

    # ---------- Reacciones a los controles ----------

    def _on_scale_changed(self, step):
        percent = step * SCALE_STEP
        self.scale_value.setText(f"{percent}%")
        self.settings.set("scale_percent", percent)
        self.scale_changed.emit(percent / 100)

    def _on_messages_toggled(self, checked):
        self.settings.set("messages", checked)
        self.messages_toggled.emit(checked)

    def _on_stay_still_toggled(self, checked):
        self.settings.set("stay_still", checked)
        self.stay_still_toggled.emit(checked)

    # ---------- Mostrar ----------

    def open(self):
        """Abre la ventana en el centro de la pantalla (o la trae al frente si ya está abierta)."""
        if not self.isVisible():
            area = QGuiApplication.primaryScreen().availableGeometry()
            self.move(area.center().x() - self.width() // 2, area.center().y() - self.height() // 2)
        self.show()
        self.raise_()
        self.activateWindow()
