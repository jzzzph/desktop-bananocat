import random
from datetime import datetime

# Frases del bananocat agrupadas por contexto.
# Agrega las tuyas: aquí vive la personalidad del gato.
PHRASES = {
    "general": [
        "Miau.",
        "¿Ya tomaste agua?",
        "Endereza la espalda.",
        "Descansa la vista un rato.",
        "¿Ya guardaste tu trabajo?",
        "Estírate un poquito.",
        "Vas bien, sigue así.",
        "Una pausa corta también cuenta.",
    ],
    "morning": [
        "Buenos días... todavía tengo sueño.",
        "¿Ya desayunaste?",
        "Buen día para avanzar algo.",
    ],
    "afternoon": [
        "¿Ya almorzaste?",
        "Ya vamos por la mitad del día.",
        "Levántate a caminar un ratito.",
    ],
    "night": [
        "Ya es tarde... ¿no deberías dormir?",
        "Mañana se continúa.",
        "Baja el brillo, cuida tus ojos.",
        "Ya hiciste bastante por hoy.",
    ],
    "idle": [
        "Aquí estoy, por si acaso.",
        "Me quedo un ratito aquí.",
    ],
    "sprint": [
        "¡Ya vuelvo!",
        "Voy a estirar las patas.",
    ],
    # Reacciones: solo se usan cuando pasa algo concreto
    "pet": [
        "Miau :3",
        "Prrr...",
        "¿Me llamabas?",
        "Aquí estoy.",
    ],
    "dragged": [
        "¡Bájame!",
        "Wiii...",
        "¿A dónde vamos?",
    ],
}


def _time_of_day(hour):
    if 6 <= hour < 12:
        return "morning"
    if 12 <= hour < 19:
        return "afternoon"
    return "night"


def pick_phrase(state, avoid=None):
    """Elige una frase según la hora del día y el estado del gato, sin repetir la anterior."""
    hour = datetime.now().hour
    pool = PHRASES["general"] + PHRASES[_time_of_day(hour)] + PHRASES.get(state, [])
    options = [p for p in pool if p != avoid] or pool
    return random.choice(options)


def pick_reaction(kind, avoid=None):
    """Elige una frase solo del grupo indicado (por ejemplo "pet" o "dragged")."""
    pool = PHRASES[kind]
    options = [p for p in pool if p != avoid] or pool
    return random.choice(options)
