import json
import queue
import subprocess
import sys
import threading
import time
import unittest
from pathlib import Path

from protocol.commands import Command, CommandType
from protocol.events import EventType
from protocol.protocol_version import PROTOCOL_VERSION
from protocol.serialization import deserialize_message, serialize_message
from protocol.task_status import TaskStatus
from services.worker_client import WorkerClient


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MOCK_WORKER = PROJECT_ROOT / "workers" / "mock_worker.py"
CRASH_WORKER = PROJECT_ROOT / "tests" / "fixtures" / "crash_worker.py"


class EventCollector:
    def __init__(self):
        self.events = []
        self.condition = threading.Condition()

    def __call__(self, event):
        with self.condition:
            self.events.append(event)
            self.condition.notify_all()

    def wait_for(self, predicate, timeout=3.0):
        deadline = time.monotonic() + timeout
        with self.condition:
            while True:
                for event in self.events:
                    if predicate(event):
                        return event
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise AssertionError(
                        f"Timed out waiting for event; received: "
                        f"{[event.event.value for event in self.events]}"
                    )
                self.condition.wait(remaining)

    def latest_progress(self):
        values = [
            int(event.payload["progress"])
            for event in self.events
            if event.event is EventType.PROGRESS
        ]
        return values[-1] if values else 0


class MockWorkerIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.collector = EventCollector()
        self.client = WorkerClient(
            entrypoint=MOCK_WORKER,
            project_root=PROJECT_ROOT,
            module_id="mock",
            event_callback=self.collector,
        )
        self.client.start()

    def tearDown(self):
        self.client.close()
        self.assertFalse(self.client.is_running)

    def test_ping_returns_ack(self):
        command = Command.create(CommandType.PING, module_id="mock")
        self.client.send(command)

        event = self.collector.wait_for(
            lambda item: item.event is EventType.ACK
            and item.payload.get("command_id") == command.command_id
        )

        self.assertTrue(event.payload["pong"])

    def test_start_progresses_and_completes(self):
        command = Command.create(
            CommandType.START_TASK,
            module_id="mock",
            task_id="task-complete",
            payload={"steps": 5, "interval_seconds": 0.02},
        )
        self.client.send(command)

        completed = self.collector.wait_for(
            lambda item: item.event is EventType.COMPLETED,
            timeout=3.0,
        )

        self.assertEqual(completed.task_id, "task-complete")
        self.assertEqual(completed.payload["progress"], 100)
        self.assertGreaterEqual(self.collector.latest_progress(), 100)
        self.assertTrue(
            any(item.event is EventType.HEARTBEAT for item in self.collector.events)
        )

    def test_pause_stops_progress_until_resume(self):
        self.client.send(
            Command.create(
                CommandType.START_TASK,
                module_id="mock",
                task_id="task-pause",
                payload={"steps": 20, "interval_seconds": 0.03},
            )
        )
        self.collector.wait_for(
            lambda item: item.event is EventType.PROGRESS
            and item.payload.get("progress", 0) >= 10
        )
        self.client.send(
            Command.create(
                CommandType.PAUSE_TASK,
                module_id="mock",
                task_id="task-pause",
            )
        )
        self.collector.wait_for(
            lambda item: item.event is EventType.STATUS
            and item.payload.get("status") == TaskStatus.PAUSED.value
        )
        paused_progress = self.collector.latest_progress()

        time.sleep(0.15)

        self.assertEqual(self.collector.latest_progress(), paused_progress)
        self.client.send(
            Command.create(
                CommandType.RESUME_TASK,
                module_id="mock",
                task_id="task-pause",
            )
        )
        self.collector.wait_for(lambda item: item.event is EventType.COMPLETED)

    def test_stop_returns_cancelled_not_completed(self):
        self.client.send(
            Command.create(
                CommandType.START_TASK,
                module_id="mock",
                task_id="task-stop",
                payload={"steps": 50, "interval_seconds": 0.03},
            )
        )
        self.collector.wait_for(
            lambda item: item.event is EventType.STATUS
            and item.payload.get("status") == TaskStatus.RUNNING.value
        )
        self.client.send(
            Command.create(
                CommandType.STOP_TASK,
                module_id="mock",
                task_id="task-stop",
            )
        )

        cancelled = self.collector.wait_for(
            lambda item: item.event is EventType.CANCELLED
        )

        self.assertEqual(cancelled.task_id, "task-stop")
        self.assertFalse(
            any(
                item.event is EventType.COMPLETED and item.task_id == "task-stop"
                for item in self.collector.events
            )
        )


class WorkerCrashTests(unittest.TestCase):
    def test_unexpected_exit_emits_failed_event(self):
        collector = EventCollector()
        client = WorkerClient(
            entrypoint=CRASH_WORKER,
            project_root=PROJECT_ROOT,
            module_id="mock",
            event_callback=collector,
            python_executable=sys.executable,
        )
        client.start()

        failed = collector.wait_for(
            lambda item: item.event is EventType.FAILED,
            timeout=3.0,
        )
        client.close()

        self.assertIn("exited", failed.error_message.lower())
        self.assertFalse(client.is_running)


class MockWorkerProtocolErrorTests(unittest.TestCase):
    def test_unknown_command_returns_failed_and_worker_keeps_running(self):
        process = subprocess.Popen(
            [sys.executable, "-u", str(MOCK_WORKER)],
            cwd=str(PROJECT_ROOT),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            bufsize=1,
            shell=False,
        )
        lines = queue.Queue()

        def read_stdout():
            for line in process.stdout:
                lines.put(line)

        reader = threading.Thread(target=read_stdout, daemon=True)
        reader.start()
        try:
            invalid = {
                "message_type": "command",
                "protocol_version": PROTOCOL_VERSION,
                "command": "UnknownCommand",
                "command_id": "invalid-1",
                "task_id": None,
                "module_id": "mock",
                "timestamp": "2026-07-14T00:00:00+00:00",
                "payload": {},
            }
            process.stdin.write(json.dumps(invalid) + "\n")
            process.stdin.flush()
            failed = deserialize_message(lines.get(timeout=2.0))

            ping = Command.create(CommandType.PING, module_id="mock")
            process.stdin.write(serialize_message(ping) + "\n")
            process.stdin.flush()
            ack = deserialize_message(lines.get(timeout=2.0))

            self.assertEqual(failed.event, EventType.FAILED)
            self.assertEqual(ack.event, EventType.ACK)
            self.assertTrue(ack.payload["pong"])
        finally:
            if process.poll() is None:
                shutdown = Command.create(CommandType.SHUTDOWN, module_id="mock")
                process.stdin.write(serialize_message(shutdown) + "\n")
                process.stdin.flush()
                process.wait(timeout=2.0)
            for stream in (process.stdin, process.stdout, process.stderr):
                if stream is not None:
                    stream.close()
            reader.join(timeout=1.0)


if __name__ == "__main__":
    unittest.main()
