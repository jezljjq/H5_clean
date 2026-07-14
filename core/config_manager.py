import json
from copy import deepcopy
from pathlib import Path
from typing import Any


DEFAULT_CONFIG: dict[str, Any] = {
    "window_width": 1280,
    "window_height": 820,
    "run_mode": "手动模式",
    "layout": {
        "window_width": 420,
        "window_height": 760,
        "window_count": 0,
        "windows_per_row": 3,
        "dynamic_scale_detection": True,
        "speed_multiplier": 1.0,
    },
    "available_run_modes": ["手动模式", "半自动模式", "演练模式"],
}


class ConfigManager:
    """Minimal JSON config loader/saver for the UI shell."""

    def __init__(self, config_path: str | Path):
        self.config_path = Path(config_path)

    def load(self) -> dict[str, Any]:
        if not self.config_path.exists():
            return deepcopy(DEFAULT_CONFIG)

        with self.config_path.open("r", encoding="utf-8") as config_file:
            loaded = json.load(config_file)

        return self._merge_defaults(deepcopy(DEFAULT_CONFIG), loaded)

    def save(self, config: dict[str, Any]) -> None:
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with self.config_path.open("w", encoding="utf-8") as config_file:
            json.dump(config, config_file, ensure_ascii=False, indent=2)
            config_file.write("\n")

    def _merge_defaults(
        self, defaults: dict[str, Any], loaded: dict[str, Any]
    ) -> dict[str, Any]:
        for key, value in loaded.items():
            if isinstance(value, dict) and isinstance(defaults.get(key), dict):
                defaults[key] = self._merge_defaults(defaults[key], value)
            else:
                defaults[key] = value
        return defaults
