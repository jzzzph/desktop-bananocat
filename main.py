import sys
from PySide6.QtWidgets import QApplication
from desktop_cat.pet_window import PetWindow
from desktop_cat.settings import Settings
from desktop_cat.settings_window import SettingsWindow
from desktop_cat.style import apply_app_style
from desktop_cat.tray import TrayIcon


def main():
    app = QApplication(sys.argv)
    apply_app_style(app)

    settings = Settings()

    window = PetWindow(settings)
    window.show()

    settings_window = SettingsWindow(settings)
    settings_window.scale_changed.connect(window.set_scale)
    settings_window.messages_toggled.connect(window.set_messages_enabled)
    settings_window.stay_still_toggled.connect(window.set_stay_still)
    settings_window.talk_requested.connect(window.talk_now)

    tray = TrayIcon()
    tray.settings_requested.connect(settings_window.open)
    tray.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
