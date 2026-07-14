import json
from dataclasses import replace
from pathlib import Path
from threading import RLock

from models.module import HealthStatus, ModuleDefinition


DEFAULT_MODULES = [
    {
        "module_id": "mock",
        "display_name": "Mock Worker",
        "execution_mode": "worker",
        "enabled": True,
        "entrypoint": "workers/mock_worker.py",
        "capabilities": ["exercise", "heartbeat", "pause", "resume", "stop"],
    },
    {
        "module_id": "launcher",
        "display_name": "上号器",
        "execution_mode": "worker",
        "enabled": False,
        "entrypoint": None,
        "capabilities": ["login"],
    },
    {
        "module_id": "syncer",
        "display_name": "同步器",
        "execution_mode": "worker",
        "enabled": False,
        "entrypoint": None,
        "capabilities": ["window_sync"],
    },
    {
        "module_id": "role_service",
        "display_name": "角色信息服务",
        "execution_mode": "http",
        "enabled": False,
        "entrypoint": None,
        "capabilities": ["role_info"],
    },
    {
        "module_id": "vision",
        "display_name": "视觉推理",
        "execution_mode": "worker",
        "enabled": False,
        "entrypoint": None,
        "capabilities": ["detection"],
    },
]


class ModuleNotFoundError(KeyError):
    pass


class ModuleDisabledError(RuntimeError):
    pass


class ModuleManager:
    def __init__(self):
        self._lock = RLock()
        self._modules: dict[str, ModuleDefinition] = {}

    @classmethod
    def from_json(cls, path: str | Path) -> "ModuleManager":
        manager = cls()
        config_path = Path(path)
        if config_path.exists():
            with config_path.open("r", encoding="utf-8") as config_file:
                data = json.load(config_file)
            module_configs = data.get("modules", [])
        else:
            module_configs = DEFAULT_MODULES
        for module_data in module_configs:
            manager.register(ModuleDefinition.from_dict(module_data))
        return manager

    def register(self, module: ModuleDefinition) -> None:
        with self._lock:
            if module.module_id in self._modules:
                raise ValueError(f"Module already registered: {module.module_id}")
            self._modules[module.module_id] = module

    def get(self, module_id: str) -> ModuleDefinition:
        with self._lock:
            try:
                return self._modules[module_id]
            except KeyError as exc:
                raise ModuleNotFoundError(module_id) from exc

    def require_enabled(self, module_id: str) -> ModuleDefinition:
        module = self.get(module_id)
        if not module.enabled:
            raise ModuleDisabledError(f"Module is disabled: {module_id}")
        return module

    def set_enabled(self, module_id: str, enabled: bool) -> ModuleDefinition:
        with self._lock:
            module = self.get(module_id)
            updated = replace(
                module,
                enabled=enabled,
                health_status=(
                    module.health_status if enabled else HealthStatus.DISABLED
                ),
            )
            self._modules[module_id] = updated
            return updated

    def update_health(
        self, module_id: str, health_status: HealthStatus
    ) -> ModuleDefinition:
        with self._lock:
            module = self.get(module_id)
            updated = replace(module, health_status=health_status)
            self._modules[module_id] = updated
            return updated

    def list_modules(self) -> list[ModuleDefinition]:
        with self._lock:
            return list(self._modules.values())
