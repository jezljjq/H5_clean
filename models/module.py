from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class ExecutionMode(str, Enum):
    IN_PROCESS = "in_process"
    WORKER = "worker"
    HTTP = "http"


class HealthStatus(str, Enum):
    UNKNOWN = "unknown"
    STARTING = "starting"
    HEALTHY = "healthy"
    UNHEALTHY = "unhealthy"
    STOPPED = "stopped"
    DISABLED = "disabled"


@dataclass(frozen=True, slots=True)
class ModuleDefinition:
    module_id: str
    display_name: str
    execution_mode: ExecutionMode
    enabled: bool
    entrypoint: str | None
    capabilities: tuple[str, ...] = field(default_factory=tuple)
    health_status: HealthStatus = HealthStatus.UNKNOWN

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ModuleDefinition":
        return cls(
            module_id=str(data["module_id"]),
            display_name=str(data["display_name"]),
            execution_mode=ExecutionMode(data["execution_mode"]),
            enabled=bool(data.get("enabled", False)),
            entrypoint=data.get("entrypoint"),
            capabilities=tuple(str(value) for value in data.get("capabilities", [])),
            health_status=(
                HealthStatus.UNKNOWN
                if data.get("enabled", False)
                else HealthStatus.DISABLED
            ),
        )
