import random

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QWidget, QLabel

from desktop_cat.animation import Animation, load_frames, mirror_frames, scale_frames
from desktop_cat.paths import IDLE_SHEET, SPRINT_SHEET
from desktop_cat.phrases import pick_phrase
from desktop_cat.speech_bubble import SpeechBubble

IDLE_FRAME_COUNT = 6
IDLE_FRAME_MS = 200   # 6 FPS

SPRINT_FRAME_COUNT = 4
SPRINT_FRAME_MS = 200    # 5 FPS
SPRINT_SPEED = 2         # píxeles que avanza en cada actualización (al 100 %)

MOVE_INTERVAL_MS = 16    # ~60 actualizaciones por segundo

IDLE_DURATION_MS = (2000, 6000)     # (mínimo, máximo)
SPRINT_DURATION_MS = (3000, 8000)   # (mínimo, máximo)

TALK_INTERVAL_MS = (15000, 40000)   # cada cuánto habla (mínimo, máximo)
TALK_DURATION_MS = 4000             # cuánto dura visible la burbuja


class PetWindow(QWidget):
    def __init__(self, settings):
        super().__init__()

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # Burbuja de diálogo (se crea antes de cualquier move)
        self.bubble = SpeechBubble()
        self.last_phrase = None

        # Ajustes guardados
        self.messages_enabled = settings.get("messages")
        self.stay_still = settings.get("stay_still")

        # Animaciones al tamaño guardado
        self._load_animations(settings.get("scale_percent") / 100)

        self.direction = 1  # 1 = derecha, -1 = izquierda
        self.state = "idle"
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

        # Reloj del movimiento
        self.move_timer = QTimer(self)
        self.move_timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.move_timer.timeout.connect(self._move_step)

        # Reloj de los estados: uno solo, así reiniciarlo cancela el cambio pendiente
        self.state_timer = QTimer(self)
        self.state_timer.setSingleShot(True)
        self.state_timer.timeout.connect(self._on_state_timeout)

        # Reloj de los mensajes
        self.talk_timer = QTimer(self)
        self.talk_timer.setSingleShot(True)
        self.talk_timer.timeout.connect(self._talk)

        self._place_on_screen()
        self._enter_idle()
        self._schedule_talk()

    # ---------- Ajustes (los llama la ventana de ajustes) ----------

    def set_scale(self, scale):
        self._load_animations(scale)
        current = self.idle if self.state == "idle" else self._sprint_animation()
        self._set_animation(current)
        self._keep_on_screen()

    def set_messages_enabled(self, enabled):
        self.messages_enabled = enabled
        if not enabled:
            self.bubble.hide()

    def set_stay_still(self, still):
        self.stay_still = still
        if still and self.state == "sprint":
            self._enter_idle()

    def talk_now(self):
        self._talk(force=True)

    # ---------- Estados ----------

    def _enter_idle(self):
        self.state = "idle"
        self.move_timer.stop()
        self._set_animation(self.idle)
        self.state_timer.start(random.randint(*IDLE_DURATION_MS))

    def _enter_sprint(self):
        self.state = "sprint"
        self._set_animation(self._sprint_animation())
        self.move_timer.start(MOVE_INTERVAL_MS)
        self.state_timer.start(random.randint(*SPRINT_DURATION_MS))

    def _on_state_timeout(self):
        if self.state == "idle" and not self.stay_still:
            self._enter_sprint()
        else:
            self._enter_idle()

    # ---------- Diálogo ----------

    def _schedule_talk(self):
        self.talk_timer.start(random.randint(*TALK_INTERVAL_MS))

    def _talk(self, force=False):
        if self.messages_enabled or force:
            self.last_phrase = pick_phrase(self.state, avoid=self.last_phrase)
            self.bubble.say(self.last_phrase, TALK_DURATION_MS, self)
        self._schedule_talk()

    def moveEvent(self, event):
        # Qt llama a este método cada vez que la ventana se mueve:
        # la burbuja sigue al gato mientras corre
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
        return self.sprint_right if self.direction == 1 else self.sprint_left

    def _show_current_frame(self):
        self.label.setPixmap(self.animation.current_frame())

    def _next_frame(self):
        self.animation.advance()
        self._show_current_frame()

    # ---------- Movimiento ----------

    def _place_on_screen(self):
        area = QGuiApplication.primaryScreen().availableGeometry()

        x = area.x() + (area.width() - self.width()) // 2
        y = area.y() + area.height() - self.height()

        self.move(x, y)

    def _keep_on_screen(self):
        """Si al agrandarlo quedó cortado por un borde, lo mete de vuelta."""
        area = QGuiApplication.primaryScreen().availableGeometry()
        x = max(area.x(), min(self.x(), area.x() + area.width() - self.width()))
        self.move(x, self.y())

    def _move_step(self):
        area = QGuiApplication.primaryScreen().availableGeometry()
        left_limit = area.x()
        right_limit = area.x() + area.width() - self.width()

        new_x = self.x() + self.speed * self.direction

        if new_x <= left_limit or new_x >= right_limit:
            new_x = max(left_limit, min(new_x, right_limit))
            self._turn_around()

        self.move(new_x, self.y())

    def _turn_around(self):
        self.direction *= -1
        self._set_animation(self._sprint_animation())
