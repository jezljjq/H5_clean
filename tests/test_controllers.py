import time
import unittest
from pathlib import Path

from controllers.main_controller import MainController
from controllers.task_controller import TaskController
from controllers.topics import WORKER_EVENT
from core.app_state import AppState
from core.event_bus import EventBus
from core.module_manager import ModuleManager
from core.task_manager import TaskManager
from models.module import ExecutionMode, HealthStatus, ModuleDefinition
from protocol.error_codes import ErrorCode
from protocol.events import Event, EventType
from protocol.task_status import TaskStatus


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def wait_until(predicate, timeout=4.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(0.01)
    raise AssertionError("Timed out waiting for controller state")


def build_running_task_controller(event_bus=None):
    bus = event_bus or EventBus()
    state = AppState()
    tasks = TaskManager()
    modules = ModuleManager()
    modules.register(
        ModuleDefinition(
            module_id="mock",
            display_name="Mock Worker",
            execution_mode=ExecutionMode.WORKER,
            enabled=True,
            entrypoint="workers/mock_worker.py",
            capabilities=("exercise",),
        )
    )
    modules.register(
        ModuleDefinition(
            module_id="other",
            display_name="Other Worker",
            execution_mode=ExecutionMode.WORKER,
            enabled=True,
            entrypoint="workers/mock_worker.py",
            capabilities=("exercise",),
        )
    )
    controller = TaskController(
        project_root=PROJECT_ROOT,
        event_bus=bus,
        app_state=state,
        task_manager=tasks,
        module_manager=modules,
    )
    task_id = "task-current"
    tasks.create_task(task_id, "mock")
    tasks.transition(task_id, TaskStatus.QUEUED)
    tasks.transition(task_id, TaskStatus.STARTING)
    tasks.transition(task_id, TaskStatus.RUNNING)
    controller.current_task_id = task_id
    state.update(
        module_id="mock",
        task_id=task_id,
        task_status=TaskStatus.RUNNING,
        progress=10,
        worker_health=HealthStatus.HEALTHY,
        message="running",
    )
    return controller, bus, state, tasks, modules


class MainControllerTests(unittest.TestCase):
    def setUp(self):
        self.controller = MainController(PROJECT_ROOT)
        self.logs = []
        self.controller.subscribe_log(self.logs.append)

    def tearDown(self):
        self.controller.shutdown()
        self.assertFalse(self.controller.worker_running)

    def test_non_exercise_mode_does_not_start_worker(self):
        task_id = self.controller.start_global("手动模式")

        self.assertIsNone(task_id)
        self.assertFalse(self.controller.worker_running)
        self.assertIn("真实业务尚未接入", self.logs[-1].message)

    def test_exercise_mode_completes_from_worker_events(self):
        task_id = self.controller.start_global("演练模式")

        wait_until(
            lambda: self.controller.snapshot().task_status
            is TaskStatus.COMPLETED
        )

        self.assertIsNotNone(task_id)
        self.assertEqual(self.controller.snapshot().progress, 100)
        self.assertEqual(
            self.controller.task_manager.get(task_id).status,
            TaskStatus.COMPLETED,
        )

    def test_pause_resume_and_stop_follow_worker_status(self):
        task_id = self.controller.task_controller.start_exercise(
            {"steps": 50, "interval_seconds": 0.03}
        )
        wait_until(
            lambda: self.controller.snapshot().task_status is TaskStatus.RUNNING
        )

        self.assertTrue(self.controller.pause_or_resume_global())
        wait_until(
            lambda: self.controller.snapshot().task_status is TaskStatus.PAUSED
        )
        self.assertTrue(self.controller.pause_or_resume_global())
        wait_until(
            lambda: self.controller.snapshot().task_status is TaskStatus.RUNNING
        )
        self.assertTrue(self.controller.stop_global())
        wait_until(
            lambda: self.controller.snapshot().task_status is TaskStatus.CANCELLED
        )

        self.assertEqual(
            self.controller.task_manager.get(task_id).status,
            TaskStatus.CANCELLED,
        )


class WorkerCrashControllerTests(unittest.TestCase):
    def test_worker_crash_marks_active_task_failed(self):
        bus = EventBus()
        state = AppState()
        tasks = TaskManager()
        modules = ModuleManager()
        modules.register(
            ModuleDefinition(
                module_id="mock",
                display_name="Crashing Mock",
                execution_mode=ExecutionMode.WORKER,
                enabled=True,
                entrypoint="tests/fixtures/crash_worker.py",
                capabilities=("exercise",),
            )
        )
        controller = TaskController(
            project_root=PROJECT_ROOT,
            event_bus=bus,
            app_state=state,
            task_manager=tasks,
            module_manager=modules,
        )

        task_id = controller.start_exercise()
        wait_until(lambda: state.snapshot().task_status is TaskStatus.FAILED)
        controller.shutdown()

        self.assertIsNotNone(task_id)
        self.assertEqual(tasks.get(task_id).status, TaskStatus.FAILED)
        self.assertFalse(controller.worker_running)


class TaskEventIsolationTests(unittest.TestCase):
    def test_stale_and_foreign_task_events_do_not_change_current_task(self):
        controller, bus, state, tasks, _ = build_running_task_controller()
        before = state.snapshot()
        events = [
            Event.create(
                EventType.PROGRESS,
                module_id="mock",
                task_id="task-old",
                payload={"progress": 99},
            ),
            Event.create(
                EventType.STATUS,
                module_id="other",
                task_id="task-current",
                payload={"status": TaskStatus.PAUSED.value, "progress": 50},
            ),
            Event.create(
                EventType.COMPLETED,
                module_id="mock",
                task_id="task-old",
                payload={"progress": 100},
            ),
            Event.create(
                EventType.CANCELLED,
                module_id="other",
                task_id="task-current",
                payload={"progress": 10},
            ),
        ]

        for event in events:
            bus.publish(WORKER_EVENT, event)

        self.assertEqual(state.snapshot(), before)
        self.assertEqual(tasks.get("task-current").status, TaskStatus.RUNNING)
        controller.shutdown()

    def test_stale_failed_event_does_not_fail_new_task(self):
        controller, bus, state, tasks, _ = build_running_task_controller()

        bus.publish(
            WORKER_EVENT,
            Event.create(
                EventType.FAILED,
                module_id="mock",
                task_id="task-old",
                error_code=ErrorCode.WORKER_EXITED,
                error_message="old worker failed",
            ),
        )

        self.assertEqual(state.snapshot().task_status, TaskStatus.RUNNING)
        self.assertEqual(tasks.get("task-current").status, TaskStatus.RUNNING)
        controller.shutdown()

    def test_heartbeat_updates_module_health_only_for_its_owner(self):
        controller, bus, state, _, modules = build_running_task_controller()
        original_heartbeat = state.snapshot().last_heartbeat

        bus.publish(
            WORKER_EVENT,
            Event.create(
                EventType.HEARTBEAT,
                module_id="other",
                task_id="other-task",
                payload={"status": TaskStatus.RUNNING.value, "progress": 88},
            ),
        )

        self.assertEqual(modules.get("other").health_status, HealthStatus.HEALTHY)
        self.assertEqual(state.snapshot().last_heartbeat, original_heartbeat)
        self.assertEqual(state.snapshot().progress, 10)

        current_heartbeat = Event.create(
            EventType.HEARTBEAT,
            module_id="mock",
            task_id="task-current",
            payload={"status": TaskStatus.RUNNING.value, "progress": 10},
        )
        bus.publish(WORKER_EVENT, current_heartbeat)

        self.assertEqual(state.snapshot().last_heartbeat, current_heartbeat.timestamp)
        controller.shutdown()


class EventBusWorkerIsolationTests(unittest.TestCase):
    def test_failing_subscriber_does_not_stop_worker_event_processing(self):
        subscriber_errors = []
        bus = EventBus(
            error_handler=lambda topic, callback, error: subscriber_errors.append(
                (topic, error)
            )
        )

        def failing_subscriber(event):
            raise RuntimeError(f"subscriber rejected {event.event.value}")

        bus.subscribe(WORKER_EVENT, failing_subscriber)
        state = AppState()
        tasks = TaskManager()
        modules = ModuleManager.from_json(PROJECT_ROOT / "configs" / "modules.json")
        controller = TaskController(
            project_root=PROJECT_ROOT,
            event_bus=bus,
            app_state=state,
            task_manager=tasks,
            module_manager=modules,
        )

        task_id = controller.start_exercise(
            {"steps": 5, "interval_seconds": 0.02}
        )
        wait_until(lambda: state.snapshot().task_status is TaskStatus.COMPLETED)

        self.assertIsNotNone(task_id)
        self.assertTrue(controller.worker_running)
        self.assertTrue(subscriber_errors)
        controller.shutdown()


class TaskControllerShutdownTests(unittest.TestCase):
    def test_shutdown_is_idempotent_unsubscribes_and_ignores_late_events(self):
        controller = MainController(PROJECT_ROOT)
        task_id = controller.task_controller.start_exercise(
            {"steps": 100, "interval_seconds": 0.03}
        )
        wait_until(
            lambda: controller.snapshot().task_status is TaskStatus.RUNNING
        )
        client = controller.task_controller.worker_client
        stdout_thread = client._stdout_thread
        stderr_thread = client._stderr_thread

        controller.shutdown()
        controller.shutdown()

        self.assertEqual(
            controller.task_manager.get(task_id).status,
            TaskStatus.CANCELLED,
        )
        self.assertFalse(controller.worker_running)
        self.assertFalse(stdout_thread.is_alive())
        self.assertFalse(stderr_thread.is_alive())
        self.assertIsNone(controller.task_controller._unsubscribe_worker)

        snapshot_after_shutdown = controller.snapshot()
        controller.event_bus.publish(
            WORKER_EVENT,
            Event.create(
                EventType.PROGRESS,
                module_id="mock",
                task_id=task_id,
                payload={"progress": 99},
            ),
        )
        self.assertEqual(controller.snapshot(), snapshot_after_shutdown)


if __name__ == "__main__":
    unittest.main()
