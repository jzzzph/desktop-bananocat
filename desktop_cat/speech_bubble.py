from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from desktop_cat.style import BUBBLE_BORDER_PX, BUBBLE_PADDING_X

BUBBLE_MAX_WIDTH = 260
BUBBLE_GAP = 6  # separación entre la burbuja y la cabeza del gato


class SpeechBubble(QWidget):
    """Ventana aparte, transparente y que deja pasar los clics, con el texto del gato."""

    def __init__(self):
        super().__init__()

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowTransparentForInput
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)

        # El estilo (fuente, colores, borde) está en style.py, con el nombre "speechBubble"
        self.label = QLabel(self)
        self.label.setObjectName("speechBubble")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.label)

        self.hide_timer = QTimer(self)
        self.hide_timer.setSingleShot(True)
        self.hide_timer.timeout.connect(self.hide)

    def say(self, text, duration_ms, target):
        self.label.setText(self._wrap(text))
        self.label.adjustSize()
        self.setFixedSize(self.sizeHint())
        self.follow(target)
        self.show()
        self.hide_timer.start(duration_ms)

    def _wrap(self, text):
        """Parte el texto en líneas que quepan en la burbuja, palabra por palabra.

        Lo hacemos nosotros (en vez del wordWrap de QLabel) para que el recuadro
        mida exactamente lo que mide la línea más larga, sin espacio vacío.
        """
        frame = 2 * (BUBBLE_BORDER_PX + BUBBLE_PADDING_X)  # borde + relleno, izquierda y derecha
        max_text_width = BUBBLE_MAX_WIDTH - frame
        metrics = self.label.fontMetrics()

        lines = []
        current = ""
        for word in text.split():
            candidate = f"{current} {word}" if current else word
            if current and metrics.horizontalAdvance(candidate) > max_text_width:
                lines.append(current)
                current = word
            else:
                current = candidate
        lines.append(current)

        return "\n".join(lines)

    def follow(self, target):
        """Coloca la burbuja centrada sobre la ventana del gato, sin salirse de la pantalla."""
        screen = target.screen() or QGuiApplication.primaryScreen()
        area = screen.availableGeometry()

        x = target.x() + (target.width() - self.width()) // 2
        x = max(area.x(), min(x, area.x() + area.width() - self.width()))
        y = target.y() - self.height() - BUBBLE_GAP

        self.move(x, y)
