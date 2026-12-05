import sys

from desktop_cat.error_log import setup_logging, show_fatal_error


def main():
    setup_logging()
    try:
        return run()
    except Exception as exc:
        show_fatal_error(exc)
        return 1


def run():
    # Los imports de Qt van aquí dentro: si algo falla al cargarlos
    # (por ejemplo, falta PySide6), el error también queda registrado
    from PySide6.QtWidgets import QApplication

    from desktop_cat.cat import Cat
    from desktop_cat.pet_window import PetWindow
    from desktop_cat.settings import Settings
    from desktop_cat.settings_window import SettingsWindow
    from desktop_cat.single_instance import SingleInstance
    from desktop_cat.style import apply_app_style
    from desktop_cat.tray import TrayIcon

    app = QApplication(sys.argv)

    # Si ya hay un Bananocat abierto, le avisamos y esta copia se cierra
    instance = SingleInstance()
    if instance.already_running():
        return 0

    apply_app_style(app)
    settings = Settings()

    # El cerebro y el cuerpo
    cat = Cat(settings)
    window = PetWindow(cat, settings)
    window.show()

    # Ajustes
    settings_window = SettingsWindow(settings)
    settings_window.scale_changed.connect(window.set_scale)
    settings_window.messages_toggled.connect(cat.set_messages_enabled)
    settings_window.stay_still_toggled.connect(cat.set_stay_still)
    settings_window.talk_requested.connect(cat.talk_now)

    tray = TrayIcon()
    tray.settings_requested.connect(settings_window.open)
    tray.show()

    # Si alguien intenta abrir otro Bananocat, este lo saluda
    instance.another_launched.connect(lambda: cat.say("¡Ya estoy aquí!"))

    cat.start()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
