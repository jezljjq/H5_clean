from dataclasses import dataclass, replace
from datetime import datetime, timezone
from threading import RLock

from protocol.task_status import TaskStatus


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True, slots=True)
class TaskRecord:
    task_id: str
    module_id: str
    status: TaskStatus
    reason: str
    created_at: str
    updated_at: str


class TaskNotFoundError(KeyError):
    pass


class InvalidTaskTransition(RuntimeError):
    pass


ALLOWED_TRANSITIONS: dict[TaskStatus, set[TaskStatus]] = {
    TaskStatus.IDLE: {TaskStatus.QUEUED},
    TaskStatus.QUEUED: {
        TaskStatus.STARTING,
        TaskStatus.CANCELLED,
        TaskStatus.FAILED,
    },
    TaskStatus.STARTING: {
        TaskStatus.RUNNING,
        TaskStatus.STOPPING,
        TaskStatus.CANCELLED,
        TaskStatus.FAILED,
    },
    TaskStatus.RUNNING: {
        TaskStatus.PAUSED,
        TaskStatus.STOPPING,
        TaskStatus.COMPLETED,
        TaskStatus.FAILED,
    },
    TaskStatus.PAUSED: {
        TaskStatus.RUNNING,
        TaskStatus.STOPPING,
        TaskStatus.FAILED,
    },
    TaskStatus.STOPPING: {TaskStatus.CANCELLED, TaskStatus.FAILED},
    TaskStatus.COMPLETED: set(),
    TaskStatus.FAILED: set(),
    TaskStatus.CANCELLED: set(),
}


class TaskManager:
    def __init__(self):
        self._lock = RLock()
        self._tasks: dict[str, TaskRecord] = {}

    def create_task(self, task_id: str, module_id: str) -> TaskRecord:
        with self._lock:
            if task_id in self._tasks:
                raise ValueError(f"Task already exists: {task_id}")
            timestamp = _now()
            record = TaskRecord(
                task_id=task_id,
                module_id=module_id,
                status=TaskStatus.IDLE,
                reason="",
                created_at=timestamp,
                updated_at=timestamp,
            )
            self._tasks[task_id] = record
            return record

    def get(self, task_id: str) -> TaskRecord:
        with self._lock:
            try:
                return self._tasks[task_id]
            except KeyError as exc:
                raise TaskNotFoundError(task_id) from exc

    def transition(
        self, task_id: str, new_status: TaskStatus, reason: str = ""
    ) -> TaskRecord:
        with self._lock:
            current = self.get(task_id)
            if current.status == new_status:
                return current
            if new_status not in ALLOWED_TRANSITIONS[current.status]:
                raise InvalidTaskTransition(
                    f"Illegal task transition: {current.status.value} -> "
                    f"{new_status.value} for {task_id}"
                )
            updated = replace(
                current,
                status=new_status,
                reason=reason,
                updated_at=_now(),
            )
            self._tasks[task_id] = updated
            return updated

    def records(self) -> list[TaskRecord]:
        with self._lock:
            return list(self._tasks.values())
