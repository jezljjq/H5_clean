from dataclasses import dataclass, field
from enum import Enum
from typing import Any
from uuid import uuid4

from protocol.commands import utc_timestamp
from protocol.error_codes import ErrorCode
from protocol.protocol_version import PROTOCOL_VERSION


class EventType(str, Enum):
    ACK = "Ack"
    LOG = "Log"
    PROGRESS = "Progress"
    STATUS = "Status"
    HEARTBEAT = "Heartbeat"
    COMPLETED = "Completed"
    FAILED = "Failed"
    CANCELLED = "Cancelled"


@dataclass(frozen=True, slots=True)
class Event:
    event: EventType
    event_id: str
    module_id: str
    timestamp: str
    task_id: str | None = None
    payload: dict[str, Any] = field(default_factory=dict)
    error_code: ErrorCode | None = None
    error_message: str | None = None
    protocol_version: str = PROTOCOL_VERSION

    @classmethod
    def create(
        cls,
        event: EventType,
        *,
        module_id: str,
        task_id: str | None = None,
        payload: dict[str, Any] | None = None,
        error_code: ErrorCode | None = None,
        error_message: str | None = None,
    ) -> "Event":
        return cls(
            event=event,
            event_id=str(uuid4()),
            module_id=module_id,
            task_id=task_id,
            timestamp=utc_timestamp(),
            payload=dict(payload or {}),
            error_code=error_code,
            error_message=error_message,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "message_type": "event",
            "protocol_version": self.protocol_version,
            "event": self.event.value,
            "event_id": self.event_id,
            "task_id": self.task_id,
            "module_id": self.module_id,
            "timestamp": self.timestamp,
            "payload": dict(self.payload),
            "error_code": self.error_code.value if self.error_code else None,
            "error_message": self.error_message,
        }
