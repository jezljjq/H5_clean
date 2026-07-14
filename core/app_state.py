from dataclasses import dataclass, replace
from threading import RLock

from models.module import HealthStatus
from protocol.task_status import TaskStatus


@dataclass(frozen=True, slots=True)
class AppStateSnapshot:
    module_id: str
    task_id: str | None
    task_status: TaskStatus
    progress: int
    worker_health: HealthStatus
    message: str
    last_heartbeat: str | None


class AppState:
    """Thread-safe state that contains display data, never UI widgets."""

    def __init__(self):
        self._lock = RLock()
        self._snapshot = AppStateSnapshot(
            module_id="mock",
            task_id=None,
            task_status=TaskStatus.IDLE,
            progress=0,
            worker_health=HealthStatus.STOPPED,
            message="就绪",
            last_heartbeat=None,
        )

    def snapshot(self) -> AppStateSnapshot:
        with self._lock:
            return self._snapshot

    def update(self, **changes) -> AppStateSnapshot:
        if "progress" in changes:
            progress = int(changes["progress"])
            if not 0 <= progress <= 100:
                raise ValueError("progress must be between 0 and 100")
            changes["progress"] = progress
        with self._lock:
            self._snapshot = replace(self._snapshot, **changes)
            return self._snapshot
