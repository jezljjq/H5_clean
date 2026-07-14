import json
import unittest

from protocol.commands import Command, CommandType
from protocol.error_codes import ErrorCode
from protocol.events import Event, EventType
from protocol.protocol_version import PROTOCOL_VERSION
from protocol.serialization import ProtocolError, deserialize_message, serialize_message
from protocol.task_status import TaskStatus


class ProtocolSerializationTests(unittest.TestCase):
    def test_command_json_round_trip(self):
        command = Command.create(
            CommandType.START_TASK,
            task_id="task-1",
            module_id="mock",
            payload={"steps": 5},
        )

        decoded = deserialize_message(serialize_message(command))

        self.assertIsInstance(decoded, Command)
        self.assertEqual(decoded.command, CommandType.START_TASK)
        self.assertEqual(decoded.command_id, command.command_id)
        self.assertEqual(decoded.payload, {"steps": 5})

    def test_event_json_round_trip(self):
        event = Event.create(
            EventType.STATUS,
            task_id="task-1",
            module_id="mock",
            payload={"status": TaskStatus.RUNNING.value},
        )

        decoded = deserialize_message(serialize_message(event))

        self.assertIsInstance(decoded, Event)
        self.assertEqual(decoded.event, EventType.STATUS)
        self.assertEqual(decoded.payload["status"], TaskStatus.RUNNING.value)

    def test_unknown_fields_are_ignored(self):
        raw = {
            "message_type": "command",
            "protocol_version": PROTOCOL_VERSION,
            "command": CommandType.PING.value,
            "command_id": "cmd-1",
            "task_id": None,
            "module_id": "mock",
            "timestamp": "2026-07-14T00:00:00+00:00",
            "payload": {},
            "future_field": "safe to ignore",
        }

        decoded = deserialize_message(json.dumps(raw))

        self.assertEqual(decoded.command, CommandType.PING)

    def test_unknown_protocol_version_is_rejected(self):
        raw = {
            "message_type": "command",
            "protocol_version": "999.0",
            "command": CommandType.PING.value,
            "command_id": "cmd-1",
            "module_id": "mock",
            "timestamp": "2026-07-14T00:00:00+00:00",
            "payload": {},
        }

        with self.assertRaises(ProtocolError) as context:
            deserialize_message(json.dumps(raw))

        self.assertEqual(context.exception.code, ErrorCode.VERSION_MISMATCH)

    def test_invalid_message_type_is_rejected(self):
        raw = {
            "message_type": "mystery",
            "protocol_version": PROTOCOL_VERSION,
        }

        with self.assertRaises(ProtocolError) as context:
            deserialize_message(json.dumps(raw))

        self.assertEqual(context.exception.code, ErrorCode.INVALID_MESSAGE)


if __name__ == "__main__":
    unittest.main()
