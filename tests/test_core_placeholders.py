import tempfile
import unittest
from pathlib import Path

from core.config_manager import ConfigManager, DEFAULT_CONFIG
from core.logger import UiLogger
from core.window_registry import WindowRecord, WindowRegistry


class FakeLogWidget:
    def __init__(self):
        self.lines = []

    def appendPlainText(self, text):
        self.lines.append(text)


class ConfigManagerTests(unittest.TestCase):
    def test_loads_default_config_when_file_is_missing(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "app_config.json"
            manager = ConfigManager(config_path)

            config = manager.load()

            self.assertEqual(config["window_width"], DEFAULT_CONFIG["window_width"])
            self.assertIn("run_mode", config)
            self.assertIn("layout", config)

    def test_save_and_load_round_trips_config(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "app_config.json"
            manager = ConfigManager(config_path)
            config = manager.load()
            config["run_mode"] = "手动模式"

            manager.save(config)

            self.assertEqual(manager.load()["run_mode"], "手动模式")


class WindowRegistryTests(unittest.TestCase):
    def test_registry_starts_empty_without_hardcoded_business_windows(self):
        registry = WindowRegistry()

        self.assertEqual(registry.records(), [])
        self.assertEqual(registry.count(), 0)

    def test_registry_accepts_placeholder_window_records(self):
        registry = WindowRegistry()
        record = WindowRecord(
            selected=False,
            title="测试窗口",
            hwnd="0x000000",
            auction_page="未配置",
            scroll_page="未配置",
        )

        registry.add(record)

        self.assertEqual(registry.count(), 1)
        self.assertEqual(registry.records()[0].title, "测试窗口")


class UiLoggerTests(unittest.TestCase):
    def test_logger_appends_messages_to_widget(self):
        widget = FakeLogWidget()
        logger = UiLogger(widget)

        logger.info("点击了扫描窗口，当前仅记录日志，功能未接入")

        self.assertEqual(len(widget.lines), 1)
        self.assertIn("点击了扫描窗口", widget.lines[0])


if __name__ == "__main__":
    unittest.main()
