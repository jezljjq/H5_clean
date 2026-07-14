import json
from typing import Any

from protocol.commands import Command, CommandType
from protocol.error_codes import ErrorCode
from protocol.events import Event, EventType
from protocol.protocol_version import PROTOCOL_VERSION


class ProtocolError(ValueError):
    def __init__(self, code: ErrorCode, message: str):
        super().__init__(message)
        self.code = code


def serialize_message(message: Command | Event) -> str:
    return json.dumps(
        message.to_dict(),
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    )


def deserialize_message(line: str) -> Command | Event:
    try:
        data = json.loads(line)
    except (json.JSONDecodeError, TypeError) as exc:
        raise ProtocolError(ErrorCode.INVALID_JSON, f"Invalid JSON: {exc}") from exc

    if not isinstance(data, dict):
        raise ProtocolError(ErrorCode.INVALID_MESSAGE, "Protocol message must be an object")

    version = data.get("protocol_version")
    if version != PROTOCOL_VERSION:
        raise ProtocolError(
            ErrorCode.VERSION_MISMATCH,
            f"Unsupported protocol version: {version!r}",
        )

    message_type = data.get("message_type")
    if message_type == "command":
        return _decode_command(data)
    if message_type == "event":
        return _decode_event(data)
    raise ProtocolError(
        ErrorCode.INVALID_MESSAGE,
        f"Unknown message_type: {message_type!r}",
    )


def _decode_command(data: dict[str, Any]) -> Command:
    try:
        command = CommandType(_required_string(data, "command"))
    except ValueError as exc:
        raise ProtocolError(
            ErrorCode.UNKNOWN_COMMAND,
            f"Unknown command: {data.get('command')!r}",
        ) from exc

    return Command(
        command=command,
        command_id=_required_string(data, "command_id"),
        task_id=_optional_string(data, "task_id"),
        module_id=_required_string(data, "module_id"),
        timestamp=_required_string(data, "timestamp"),
        payload=_payload(data),
        protocol_version=PROTOCOL_VERSION,
    )


def _decode_event(data: dict[str, Any]) -> Event:
    try:
        event = EventType(_required_string(data, "event"))
    except ValueError as exc:
        raise ProtocolError(
            ErrorCode.INVALID_MESSAGE,
            f"Unknown event: {data.get('event')!r}",
        ) from exc

    error_code_value = data.get("error_code")
    try:
        error_code = ErrorCode(error_code_value) if error_code_value else None
    except ValueError as exc:
        raise ProtocolError(
            ErrorCode.INVALID_MESSAGE,
            f"Unknown error code: {error_code_value!r}",
        ) from exc

    return Event(
        event=event,
        event_id=_required_string(data, "event_id"),
        task_id=_optional_string(data, "task_id"),
        module_id=_required_string(data, "module_id"),
        timestamp=_required_string(data, "timestamp"),
        payload=_payload(data),
        error_code=error_code,
        error_message=_optional_string(data, "error_message"),
        protocol_version=PROTOCOL_VERSION,
    )


def _required_string(data: dict[str, Any], key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value:
        raise ProtocolError(
            ErrorCode.INVALID_MESSAGE,
            f"Field {key!r} must be a non-empty string",
        )
    return value


def _optional_string(data: dict[str, Any], key: str) -> str | None:
    value = data.get(key)
    if value is None:
        return None
    if not isinstance(value, str):
        raise ProtocolError(
            ErrorCode.INVALID_MESSAGE,
            f"Field {key!r} must be a string or null",
        )
    return value


def _payload(data: dict[str, Any]) -> dict[str, Any]:
    payload = data.get("payload", {})
    if not isinstance(payload, dict):
        raise ProtocolError(ErrorCode.INVALID_MESSAGE, "payload must be an object")
    return dict(payload)
