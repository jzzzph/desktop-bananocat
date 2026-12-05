from PySide6.QtGui import QFont, QFontDatabase

from desktop_cat.paths import PIXEL_FONT

# Paleta del bananocat: cámbiala aquí y se actualiza en toda la app
TEXT_COLOR = "#3a2a00"       # marrón oscuro (contornos)
BACKGROUND_COLOR = "#fffbe6"  # crema
HIGHLIGHT_COLOR = "#ffe066"   # amarillo plátano
HOVER_COLOR = "#fff0a0"       # amarillo claro (al pasar el mouse)
PRESSED_COLOR = "#f2c94c"     # amarillo oscuro (al hacer clic)

FONT_SIZE_PX = 16
MENU_FONT_SIZE_PX = 14

# Medidas de la burbuja (las usa también speech_bubble.py para calcular su ancho)
BUBBLE_BORDER_PX = 3
BUBBLE_PADDING_X = 10
BUBBLE_PADDING_Y = 6

APP_STYLESHEET = f"""
    QLabel#speechBubble {{
        background-color: {BACKGROUND_COLOR};
        color: {TEXT_COLOR};
        border: {BUBBLE_BORDER_PX}px solid {TEXT_COLOR};
        padding: {BUBBLE_PADDING_Y}px {BUBBLE_PADDING_X}px;
    }}

    QMenu {{
        background-color: {BACKGROUND_COLOR};
        color: {TEXT_COLOR};
        border: 2px solid {TEXT_COLOR};
        padding: 2px;
        font-size: {MENU_FONT_SIZE_PX}px;
    }}

    QMenu::item {{
        padding: 3px 12px;
    }}

    QMenu::item:selected {{
        background-color: {HIGHLIGHT_COLOR};
    }}

    QMenu::separator {{
        height: 2px;
        background-color: {TEXT_COLOR};
        margin: 3px 6px;
    }}

    /* ---------- Ventana de ajustes ---------- */

    QFrame#settingsPanel {{
        background-color: {BACKGROUND_COLOR};
        border: 3px solid {TEXT_COLOR};
    }}

    QFrame#titleBar {{
        background-color: {HIGHLIGHT_COLOR};
        border: none;
        border-bottom: 3px solid {TEXT_COLOR};
    }}

    QLabel {{
        color: {TEXT_COLOR};
    }}

    QPushButton {{
        background-color: {HIGHLIGHT_COLOR};
        color: {TEXT_COLOR};
        border: 2px solid {TEXT_COLOR};
        padding: 4px 10px;
    }}

    QPushButton:hover {{
        background-color: {HOVER_COLOR};
    }}

    QPushButton:pressed {{
        background-color: {PRESSED_COLOR};
    }}

    QPushButton#closeButton {{
        background-color: transparent;
        border: none;
        padding: 0px 6px;
    }}

    QPushButton#closeButton:hover {{
        color: {BACKGROUND_COLOR};
        background-color: {TEXT_COLOR};
    }}

    QCheckBox {{
        color: {TEXT_COLOR};
        spacing: 8px;
    }}

    QCheckBox::indicator {{
        width: 10px;
        height: 10px;
        border: 2px solid {TEXT_COLOR};
        background-color: {BACKGROUND_COLOR};
    }}

    QCheckBox::indicator:checked {{
        background-color: {TEXT_COLOR};
    }}

    QSlider::groove:horizontal {{
        height: 6px;
        background-color: {BACKGROUND_COLOR};
        border: 2px solid {TEXT_COLOR};
    }}

    QSlider::sub-page:horizontal {{
        background-color: {HIGHLIGHT_COLOR};
        border: 2px solid {TEXT_COLOR};
    }}

    QSlider::handle:horizontal {{
        width: 10px;
        margin: -6px 0px;
        background-color: {HIGHLIGHT_COLOR};
        border: 2px solid {TEXT_COLOR};
    }}
"""


def load_pixel_font():
    """Registra la fuente pixel art en Qt y devuelve el nombre de su familia."""
    font_id = QFontDatabase.addApplicationFont(str(PIXEL_FONT))
    if font_id == -1:
        raise FileNotFoundError(f"No se pudo cargar la fuente: {PIXEL_FONT}")
    return QFontDatabase.applicationFontFamilies(font_id)[0]


def apply_app_style(app):
    """Aplica la fuente y los colores del bananocat a toda la aplicación."""
    font = QFont(load_pixel_font())
    font.setPixelSize(FONT_SIZE_PX)
    app.setFont(font)
    app.setStyleSheet(APP_STYLESHEET)
