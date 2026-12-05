from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QApplication, QLabel, QWidget

from desktop_cat.animation import Animation, load_frames, mirror_frames, scale_frames
from desktop_cat.cat import Cat
from desktop_cat.paths import DRAG_SHEET, IDLE_SHEET, SPRINT_SHEET
from desktop_cat.speech_bubble import SpeechBubble

IDLE_FRAME_COUNT = 6
IDLE_FRAME_MS = 200      # 5 FPS

SPRINT_FRAME_COUNT = 4
SPRINT_FRAME_MS = 200    # 5 FPS
SPRINT_SPEED = 2         # píxeles que avanza en cada actualización (al 100 %)

# Animación opcional al agarrarlo: si dibujas assets/cat/drag.png se usa sola;
# mientras no exista, se usa la animación idle
DRAG_FRAME_COUNT = 1
DRAG_FRAME_MS = 200

MOVE_INTERVAL_MS = 16    # ~60 actualizaciones por segundo
GRAVITY = 1.5            # cuánto acelera la caída en cada actualización (px)
TALK_DURATION_MS = 4000  # cuánto dura visible la burbuja


class PetWindow(QWidget):
    """Dibuja al gato, lo mueve por la pantalla y recibe el mouse.

    No decide nada: escucha las señales de Cat y le avisa lo que pasa
    (llegó a un borde, lo agarraron, lo soltaron, aterrizó).
    """

    def __init__(self, cat, settings):
        super().__init__()
        self.cat = cat

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setCursor(Qt.CursorShape.OpenHandCursor)

        # Burbuja de diálogo (se crea antes de cualquier move)
        self.bubble = SpeechBubble()

        # Animaciones al tamaño guardado
        self._load_animations(settings.get("scale_percent") / 100)
        self.animation = self.idle

        # Label con el tamaño inicial
        self.label = QLabel(self)
        self._show_current_frame()
        frame_size = self.animation.current_frame().size()
        self.label.resize(frame_size)
        self.resize(frame_size)

        # Reloj de la animación
        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self._next_frame)

        # Reloj del movimiento (correr y caer)
        self.move_timer = QTimer(self)
        self.move_timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.move_timer.timeout.connect(self._move_step)

        # Estado del mouse
        self._press_pos = None      # dónde se presionó (para distinguir clic de arrastre)
        self._grab_offset = None    # distancia del cursor a la esquina de la ventana
        self._fall_speed = 0.0

        # Escuchar al cerebro
        cat.state_changed.connect(self._on_state_changed)
        cat.direction_changed.connect(self._on_direction_changed)
        cat.said.connect(self._on_said)

        self._place_on_screen()

    # ---------- Lo que decide el gato ----------

    def _on_state_changed(self, state):
        if state == Cat.IDLE:
            self.move_timer.stop()
            self._set_animation(self.idle)
        elif state == Cat.SPRINT:
            self._set_animation(self._sprint_animation())
            self.move_timer.start(MOVE_INTERVAL_MS)
        elif state == Cat.DRAGGED:
            self.move_timer.stop()
            self._set_animation(self.drag)
        elif state == Cat.FALLING:
            self._fall_speed = 0.0
            self.move_timer.start(MOVE_INTERVAL_MS)

    def _on_direction_changed(self, direction):
        if self.cat.state == Cat.SPRINT:
            self._set_animation(self._sprint_animation())

    def _on_said(self, text):
        self.bubble.say(text, TALK_DURATION_MS, self)

    # ---------- Ajustes ----------

    def set_scale(self, scale):
        self._load_animations(scale)
        state = self.cat.state
        if state == Cat.SPRINT:
            self._set_animation(self._sprint_animation())
        elif state in (Cat.DRAGGED, Cat.FALLING):
            self._set_animation(self.drag)
        else:
            self._set_animation(self.idle)
        self._keep_on_screen()

    # ---------- Mouse ----------

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._press_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self._press_pos is None:
            return
        cursor = event.globalPosition().toPoint()

        # Empieza a arrastrar solo si el mouse se movió lo suficiente
        if self._grab_offset is None:
            moved = (cursor - self._press_pos).manhattanLength()
            if moved < QApplication.startDragDistance():
                return
            self.cat.grab()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            self._grab_offset = self._press_pos - self.pos()

        self.move(cursor - self._grab_offset)

    def mouseReleaseEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton or self._press_pos is None:
            return

        if self._grab_offset is None:
            self.cat.pet()          # no se movió: fue un clic
        else:
            self.setCursor(Qt.CursorShape.OpenHandCursor)
            self._keep_on_screen()
            self.cat.release()      # lo soltaron: a caer

        self._press_pos = None
        self._grab_offset = None

    def moveEvent(self, event):
        # Qt llama a este método cada vez que la ventana se mueve:
        # la burbuja sigue al gato mientras corre o lo arrastran
        super().moveEvent(event)
        if self.bubble.isVisible():
            self.bubble.follow(self)

    # ---------- Animación ----------

    def _load_animations(self, scale):
        idle_frames = scale_frames(load_frames(IDLE_SHEET, IDLE_FRAME_COUNT), scale)
        sprint_frames = scale_frames(load_frames(SPRINT_SHEET, SPRINT_FRAME_COUNT), scale)

        self.idle = Animation(idle_frames, IDLE_FRAME_MS)
        self.sprint_right = Animation(sprint_frames, SPRINT_FRAME_MS)
        self.sprint_left = Animation(mirror_frames(sprint_frames), SPRINT_FRAME_MS)

        if DRAG_SHEET.exists():
            drag_frames = scale_frames(load_frames(DRAG_SHEET, DRAG_FRAME_COUNT), scale)
            self.drag = Animation(drag_frames, DRAG_FRAME_MS)
        else:
            self.drag = self.idle

        # Más grande, pasos más largos: así las patas no "patinan"
        self.speed = max(1, round(SPRINT_SPEED * scale))

    def _set_animation(self, animation):
        # Guardar el punto de anclaje: centro de los pies
        anchor_x = self.x() + self.width() // 2
        anchor_y = self.y() + self.height()

        self.animation = animation
        self._show_current_frame()

        new_size = animation.current_frame().size()
        self.label.resize(new_size)
        self.resize(new_size)

        # Recolocar la ventana para que el anclaje no se mueva
        self.move(anchor_x - self.width() // 2, anchor_y - self.height())

        self.anim_timer.start(animation.frame_ms)

    def _sprint_animation(self):
        return self.sprint_right if self.cat.direction == 1 else self.sprint_left

    def _show_current_frame(self):
        self.label.setPixmap(self.animation.current_frame())

    def _next_frame(self):
        self.animation.advance()
        self._show_current_frame()

    # ---------- Movimiento ----------

    def _area(self):
        """Zona útil (sin barra de tareas) del monitor donde está el gato."""
        screen = self.screen() or QGuiApplication.primaryScreen()
        return screen.availableGeometry()

    def _ground_y(self):
        area = self._area()
        return area.y() + area.height() - self.height()

    def _place_on_screen(self):
        area = QGuiApplication.primaryScreen().availableGeometry()
        x = area.x() + (area.width() - self.width()) // 2
        y = area.y() + area.height() - self.height()
        self.move(x, y)

    def _keep_on_screen(self):
        """Si quedó cortado por un borde, lo mete de vuelta."""
        area = self._area()
        x = max(area.x(), min(self.x(), area.x() + area.width() - self.width()))
        y = min(self.y(), self._ground_y())
        self.move(x, y)

    def _move_step(self):
        if self.cat.state == Cat.SPRINT:
            self._walk_step()
        elif self.cat.state == Cat.FALLING:
            self._fall_step()

    def _walk_step(self):
        area = self._area()
        left_limit = area.x()
        right_limit = area.x() + area.width() - self.width()

        new_x = self.x() + self.speed * self.cat.direction
        hit_edge = new_x <= left_limit or new_x >= right_limit
        new_x = max(left_limit, min(new_x, right_limit))

        self.move(new_x, self.y())
        if hit_edge:
            self.cat.hit_edge()

    def _fall_step(self):
        self._fall_speed += GRAVITY
        new_y = self.y() + round(self._fall_speed)
        ground = self._ground_y()

        if new_y >= ground:
            self.move(self.x(), ground)
            self.cat.land()
        else:
            self.move(self.x(), new_y)
