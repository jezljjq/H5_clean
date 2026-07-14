import os
import time
import unittest
from copy import deepcopy
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from controllers.main_controller import MainController
from core.config_manager import DEFAULT_CONFIG
from protocol.task_status import TaskStatus
from ui.main_window import MainWindow


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def wait_ui(app, predicate, timeout=4.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        app.processEvents()
        if predicate():
            return
        time.sleep(0.01)
    raise AssertionError("Timed out waiting for UI state")


class UiControllerIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.controller = MainController(PROJECT_ROOT)
        self.window = MainWindow(
            config=deepcopy(DEFAULT_CONFIG),
            controller=self.controller,
        )

    def tearDown(self):
        self.window.close()
        self.app.processEvents()
        self.controller.shutdown()
        self.assertFalse(self.controller.worker_running)

    def test_non_exercise_start_does_not_launch_worker(self):
        self.window.run_mode_combo.setCurrentText("手动模式")

        self.window.global_start_button.click()
        self.app.processEvents()

        self.assertFalse(self.controller.worker_running)
        self.assertIn("真实业务尚未接入", self.window.log_text.toPlainText())

    def test_exercise_start_updates_state_and_structured_log(self):
        self.window.run_mode_combo.setCurrentText("演练模式")

        self.window.global_start_button.click()
        wait_ui(
            self.app,
            lambda: (
                self.controller.snapshot().task_status is TaskStatus.COMPLETED
                and "任务：Completed" in self.window.status_label.text()
                and "100%" in self.window.status_label.text()
            ),
        )

        self.assertIn("任务：Completed", self.window.status_label.text())
        self.assertIn("[mock]", self.window.log_text.toPlainText())
        self.assertIn("100%", self.window.status_label.text())

    def test_close_window_cleans_up_worker(self):
        self.window.run_mode_combo.setCurrentText("演练模式")
        self.window.global_start_button.click()
        wait_ui(
            self.app,
            lambda: self.controller.snapshot().task_status
            is TaskStatus.RUNNING,
        )

        self.window.close()
        self.app.processEvents()

        self.assertFalse(self.controller.worker_running)


if __name__ == "__main__":
    unittest.main()
