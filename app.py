import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from controllers.main_controller import MainController
from core.config_manager import ConfigManager
from ui.main_window import APP_VERSION, MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(f"H5 控制台 {APP_VERSION}")

    config_path = Path(__file__).resolve().parent / "configs" / "app_config.json"
    project_root = Path(__file__).resolve().parent
    config = ConfigManager(config_path).load()
    controller = MainController(project_root)

    window = MainWindow(config=config, controller=controller)
    app.aboutToQuit.connect(controller.shutdown)
    window.show()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
