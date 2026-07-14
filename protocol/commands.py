from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4

from protocol.protocol_version import PROTOCOL_VERSION


class CommandType(str, Enum):
    PING = "Ping"
    GET_STATUS = "GetStatus"
    START_TASK = "StartTask"
    PAUSE_TASK = "PauseTask"
    RESUME_TASK = "ResumeTask"
    STOP_TASK = "StopTask"
    SHUTDOWN = "Shutdown"


def utc_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True, slots=True)
class Command:
    command: CommandType
    command_id: str
    module_id: str
    timestamp: str
    task_id: str | None = None
    payload: dict[str, Any] = field(default_factory=dict)
    protocol_version: str = PROTOCOL_VERSION

    @classmethod
    def create(
        cls,
        command: CommandType,
        *,
        module_id: str,
        task_id: str | None = None,
        payload: dict[str, Any] | None = None,
        command_id: str | None = None,
    ) -> "Command":
        return cls(
            command=command,
            command_id=command_id or str(uuid4()),
            module_id=module_id,
            task_id=task_id,
            timestamp=utc_timestamp(),
            payload=dict(payload or {}),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "message_type": "command",
            "protocol_version": self.protocol_version,
            "command": self.command.value,
            "command_id": self.command_id,
            "task_id": self.task_id,
            "module_id": self.module_id,
            "timestamp": self.timestamp,
            "payload": dict(self.payload),
        }
