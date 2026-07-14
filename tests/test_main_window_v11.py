import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QGroupBox, QLabel, QPushButton

from core.config_manager import DEFAULT_CONFIG
from ui.main_window import APP_VERSION, MainWindow


class MainWindowV2001Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_window_title_and_startup_log_include_v2001(self):
        window = MainWindow(config=DEFAULT_CONFIG)

        self.assertEqual(window.windowTitle(), "H5 工具控制台 - UI 壳 v2.0.01")
        self.assertEqual(APP_VERSION, "v2.0.01")
        self.assertIn("当前版本：v2.0.01", window.log_text.toPlainText())

    def test_visible_text_uses_formal_names_without_placeholder_word(self):
        window = MainWindow(config=DEFAULT_CONFIG)

        visible_text = []
        visible_text.extend(
            label.text() for label in window.findChildren(QLabel) if label.text()
        )
        visible_text.extend(
            button.text() for button in window.findChildren(QPushButton) if button.text()
        )
        visible_text.append(window.log_text.toPlainText())

        forbidden_word = "\u5360\u4f4d"
        self.assertNotIn(forbidden_word, "\n".join(visible_text))

    def test_top_status_text_uses_initial_app_state(self):
        window = MainWindow(config=DEFAULT_CONFIG)

        self.assertIn("模块：mock", window.status_label.text())
        self.assertIn("任务：Idle", window.status_label.text())
        self.assertIn("进度：0%", window.status_label.text())

    def test_primary_group_titles_are_concise(self):
        window = MainWindow(config=DEFAULT_CONFIG)
        titles = {group.title() for group in window.findChildren(QGroupBox)}

        self.assertIn("窗口管理", titles)
        self.assertIn("实时监控", titles)
        self.assertIn("运行日志与告警", titles)
        self.assertIn("运行状态", titles)

    def test_every_button_appends_one_log_line(self):
        window = MainWindow(config=DEFAULT_CONFIG)
        buttons = window.findChildren(QPushButton)
        initial_line_count = len(window.log_text.toPlainText().splitlines())

        for button in buttons:
            button.click()

        final_line_count = len(window.log_text.toPlainText().splitlines())
        self.assertEqual(final_line_count, initial_line_count + len(buttons))


if __name__ == "__main__":
    unittest.main()
