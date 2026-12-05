import random

from PySide6.QtCore import QObject, QTimer, Signal

from desktop_cat.phrases import pick_phrase, pick_reaction

IDLE_DURATION_MS = (2000, 6000)     # (mínimo, máximo)
SPRINT_DURATION_MS = (3000, 8000)   # (mínimo, máximo)
TALK_INTERVAL_MS = (15000, 40000)   # cada cuánto habla (mínimo, máximo)
GRAB_TALK_CHANCE = 0.5              # probabilidad de decir algo al agarrarlo


class Cat(QObject):
    """El "cerebro" del gato: decide qué hace y qué dice.

    No sabe nada de ventanas, píxeles ni sprites. Solo cambia de estado y avisa
    con señales; PetWindow escucha esas señales y se encarga de dibujar y mover.
    """

    IDLE = "idle"           # quieto
    SPRINT = "sprint"       # corriendo
    DRAGGED = "dragged"     # agarrado con el mouse
    FALLING = "falling"     # cayendo después de soltarlo

    state_changed = Signal(str)
    direction_changed = Signal(int)   # 1 = derecha, -1 = izquierda
    said = Signal(str)

    def __init__(self, settings):
        super().__init__()

        self.state = self.IDLE
        self.direction = 1
        self.stay_still = settings.get("stay_still")
        self.messages_enabled = settings.get("messages")
        self._last_phrase = None

        # Un solo reloj de estados: reiniciarlo cancela el cambio pendiente
        self._state_timer = QTimer(self)
        self._state_timer.setSingleShot(True)
        self._state_timer.timeout.connect(self._on_state_timeout)

        self._talk_timer = QTimer(self)
        self._talk_timer.setSingleShot(True)
        self._talk_timer.timeout.connect(self._on_talk_timeout)

    def start(self):
        self._enter(self.IDLE)
        self._schedule_talk()

    # ---------- Lo que pasa afuera (lo avisan la ventana y los ajustes) ----------

    def hit_edge(self):
        """Llegó al borde de la pantalla: da la vuelta."""
        self.direction *= -1
        self.direction_changed.emit(self.direction)

    def grab(self):
        self._enter(self.DRAGGED)
        if random.random() < GRAB_TALK_CHANCE:
            self._say(pick_reaction("dragged", avoid=self._last_phrase))

    def release(self):
        self._enter(self.FALLING)

    def land(self):
        self._enter(self.IDLE)

    def pet(self):
        """Le hicieron clic."""
        self._say(pick_reaction("pet", avoid=self._last_phrase))

    def set_stay_still(self, still):
        self.stay_still = still
        if still and self.state == self.SPRINT:
            self._enter(self.IDLE)

    def set_messages_enabled(self, enabled):
        self.messages_enabled = enabled

    def talk_now(self):
        self._say(pick_phrase(self.state, avoid=self._last_phrase))

    def say(self, text):
        self._say(text)

    # ---------- Estados ----------

    def _enter(self, state):
        self.state = state
        self.state_changed.emit(state)

        if state == self.IDLE:
            self._state_timer.start(random.randint(*IDLE_DURATION_MS))
        elif state == self.SPRINT:
            self._state_timer.start(random.randint(*SPRINT_DURATION_MS))
        else:
            # Agarrado o cayendo: no cambia solo, espera a que lo suelten o aterrice
            self._state_timer.stop()

    def _on_state_timeout(self):
        if self.state == self.IDLE and not self.stay_still:
            self._enter(self.SPRINT)
        else:
            self._enter(self.IDLE)

    # ---------- Mensajes ----------

    def _schedule_talk(self):
        self._talk_timer.start(random.randint(*TALK_INTERVAL_MS))

    def _on_talk_timeout(self):
        if self.messages_enabled and self.state in (self.IDLE, self.SPRINT):
            self._say(pick_phrase(self.state, avoid=self._last_phrase))
        self._schedule_talk()

    def _say(self, text):
        self._last_phrase = text
        self.said.emit(text)
