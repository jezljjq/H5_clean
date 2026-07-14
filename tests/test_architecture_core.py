import json
import tempfile
import unittest
from pathlib import Path

from core.app_state import AppState
from core.event_bus import EventBus
from core.module_manager import ModuleDisabledError, ModuleManager
from core.task_manager import InvalidTaskTransition, TaskManager
from models.module import ExecutionMode, HealthStatus, ModuleDefinition
from protocol.task_status import TaskStatus


class EventBusTests(unittest.TestCase):
    def test_subscribe_publish_and_unsubscribe(self):
        bus = EventBus()
        received = []
        unsubscribe = bus.subscribe("topic", received.append)

        bus.publish("topic", {"value": 1})
        unsubscribe()
        bus.publish("topic", {"value": 2})

        self.assertEqual(received, [{"value": 1}])

    def test_subscriber_exception_does_not_block_other_subscribers(self):
        errors = []
        received = []
        bus = EventBus(
            error_handler=lambda topic, callback, error: errors.append(
                (topic, callback, error)
            )
        )

        def failing_subscriber(payload):
            raise RuntimeError(f"cannot handle {payload}")

        bus.subscribe("topic", failing_subscriber)
        bus.subscribe("topic", received.append)

        bus.publish("topic", "payload")

        self.assertEqual(received, ["payload"])
        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0][0], "topic")
        self.assertIsInstance(errors[0][2], RuntimeError)

    def test_default_error_recording_is_non_recursive(self):
        received = []
        bus = EventBus()

        def failing_subscriber(payload):
            raise ValueError("subscriber failed")

        bus.subscribe("topic", failing_subscriber)
        bus.subscribe("topic", received.append)

        with self.assertLogs("h5.event_bus", level="ERROR") as captured:
            bus.publish("topic", 42)

        self.assertEqual(received, [42])
        self.assertTrue(
            any("subscriber failed" in line for line in captured.output)
        )

    def test_error_handler_failure_is_logged_without_recursive_publish(self):
        received = []

        def failing_error_handler(topic, callback, error):
            raise RuntimeError("error handler also failed")

        bus = EventBus(error_handler=failing_error_handler)
        bus.subscribe("topic", lambda payload: 1 / 0)
        bus.subscribe("topic", received.append)

        with self.assertLogs("h5.event_bus", level="ERROR") as captured:
            bus.publish("topic", "still delivered")

        self.assertEqual(received, ["still delivered"])
        self.assertTrue(
            any("error handler failed" in line for line in captured.output)
        )


class TaskManagerTests(unittest.TestCase):
    def test_legal_task_lifecycle(self):
        manager = TaskManager()
        manager.create_task("task-1", "mock")

        for status in (
            TaskStatus.QUEUED,
            TaskStatus.STARTING,
            TaskStatus.RUNNING,
            TaskStatus.PAUSED,
            TaskStatus.RUNNING,
            TaskStatus.COMPLETED,
        ):
            manager.transition("task-1", status)

        self.assertEqual(manager.get("task-1").status, TaskStatus.COMPLETED)

    def test_stop_lifecycle_ends_cancelled(self):
        manager = TaskManager()
        manager.create_task("task-1", "mock")
        manager.transition("task-1", TaskStatus.QUEUED)
        manager.transition("task-1", TaskStatus.STARTING)
        manager.transition("task-1", TaskStatus.RUNNING)
        manager.transition("task-1", TaskStatus.STOPPING)
        manager.transition("task-1", TaskStatus.CANCELLED)

        self.assertEqual(manager.get("task-1").status, TaskStatus.CANCELLED)

    def test_illegal_transition_is_rejected_with_reason(self):
        manager = TaskManager()
        manager.create_task("task-1", "mock")

        with self.assertRaises(InvalidTaskTransition) as context:
            manager.transition("task-1", TaskStatus.RUNNING)

        self.assertIn("Idle", str(context.exception))
        self.assertIn("Running", str(context.exception))


class ModuleManagerTests(unittest.TestCase):
    def test_register_disable_and_health_update(self):
        manager = ModuleManager()
        module = ModuleDefinition(
            module_id="mock",
            display_name="Mock Worker",
            execution_mode=ExecutionMode.WORKER,
            enabled=True,
            entrypoint="workers/mock_worker.py",
            capabilities=("exercise",),
        )
        manager.register(module)
        manager.update_health("mock", HealthStatus.HEALTHY)

        self.assertEqual(manager.get("mock").health_status, HealthStatus.HEALTHY)
        manager.set_enabled("mock", False)
        with self.assertRaises(ModuleDisabledError):
            manager.require_enabled("mock")

    def test_loads_relative_module_configuration(self):
        config = {
            "modules": [
                {
                    "module_id": "mock",
                    "display_name": "Mock Worker",
                    "execution_mode": "worker",
                    "enabled": True,
                    "entrypoint": "workers/mock_worker.py",
                    "capabilities": ["exercise"],
                }
            ]
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "modules.json"
            path.write_text(json.dumps(config), encoding="utf-8")

            manager = ModuleManager.from_json(path)

        self.assertEqual(manager.get("mock").entrypoint, "workers/mock_worker.py")

    def test_missing_module_configuration_uses_safe_defaults(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            missing_path = Path(tmpdir) / "missing-modules.json"

            manager = ModuleManager.from_json(missing_path)

        self.assertTrue(manager.get("mock").enabled)
        self.assertFalse(manager.get("launcher").enabled)
        self.assertIsNone(manager.get("vision").entrypoint)


class AppStateTests(unittest.TestCase):
    def test_snapshot_contains_display_state_only(self):
        state = AppState()
        state.update(
            module_id="mock",
            task_id="task-1",
            task_status=TaskStatus.RUNNING,
            progress=40,
            worker_health=HealthStatus.HEALTHY,
            message="演练中",
        )

        snapshot = state.snapshot()

        self.assertEqual(snapshot.task_status, TaskStatus.RUNNING)
        self.assertEqual(snapshot.progress, 40)
        self.assertEqual(snapshot.worker_health, HealthStatus.HEALTHY)


if __name__ == "__main__":
    unittest.main()
