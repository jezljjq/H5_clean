import queue
import sys
import threading
import time
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from protocol.commands import Command, CommandType
from protocol.error_codes import ErrorCode
from protocol.events import Event, EventType
from protocol.serialization import ProtocolError, deserialize_message, serialize_message
from protocol.task_status import TaskStatus


class MockWorker:
    def __init__(self):
        self.module_id = "mock"
        self.status = TaskStatus.IDLE
        self.task_id: str | None = None
        self.progress = 0
        self.steps = 10
        self.current_step = 0
        self.interval_seconds = 0.05
        self.next_progress_at = 0.0
        self.next_heartbeat_at = 0.0
        self.commands: queue.Queue[str | None] = queue.Queue()
        self.shutdown_requested = False

    def run(self) -> int:
        reader = threading.Thread(
            target=self._read_commands,
            name="mock-worker-stdin",
            daemon=True,
        )
        reader.start()

        while not self.shutdown_requested:
            self._process_command_queue()
            self._advance_task()
            self._emit_heartbeat_if_due()
            time.sleep(0.005)
        return 0

    def _read_commands(self) -> None:
        for line in sys.stdin:
            self.commands.put(line)
        self.commands.put(None)

    def _process_command_queue(self) -> None:
        while True:
            try:
                raw = self.commands.get_nowait()
            except queue.Empty:
                return
            if raw is None:
                self.shutdown_requested = True
                return
            try:
                message = deserialize_message(raw)
                if not isinstance(message, Command):
                    raise ProtocolError(
                        ErrorCode.INVALID_MESSAGE,
                        "Mock Worker accepts commands only",
                    )
                self._handle_command(message)
            except ProtocolError as exc:
                self._emit(
                    Event.create(
                        EventType.FAILED,
                        module_id=self.module_id,
                        task_id=self.task_id,
                        error_code=exc.code,
                        error_message=str(exc),
                    )
                )
            except Exception as exc:
                self._emit(
                    Event.create(
                        EventType.FAILED,
                        module_id=self.module_id,
                        task_id=self.task_id,
                        error_code=ErrorCode.INTERNAL_ERROR,
                        error_message=str(exc),
                    )
                )

    def _handle_command(self, command: Command) -> None:
        if command.module_id != self.module_id:
            self._fail_command(command, ErrorCode.INVALID_MESSAGE, "Wrong module_id")
            return

        handlers = {
            CommandType.PING: self._handle_ping,
            CommandType.GET_STATUS: self._handle_get_status,
            CommandType.START_TASK: self._handle_start,
            CommandType.PAUSE_TASK: self._handle_pause,
            CommandType.RESUME_TASK: self._handle_resume,
            CommandType.STOP_TASK: self._handle_stop,
            CommandType.SHUTDOWN: self._handle_shutdown,
        }
        handlers[command.command](command)

    def _handle_ping(self, command: Command) -> None:
        self._ack(command, pong=True)

    def _handle_get_status(self, command: Command) -> None:
        self._ack(command)
        self._status_event()

    def _handle_start(self, command: Command) -> None:
        if not command.task_id:
            self._fail_command(
                command, ErrorCode.INVALID_MESSAGE, "StartTask requires task_id"
            )
            return
        if self.status in {
            TaskStatus.STARTING,
            TaskStatus.RUNNING,
            TaskStatus.PAUSED,
            TaskStatus.STOPPING,
        }:
            self._fail_command(
                command, ErrorCode.INVALID_STATE, "A task is already active"
            )
            return

        self.task_id = command.task_id
        self.steps = max(1, min(100, int(command.payload.get("steps", 10))))
        self.interval_seconds = max(
            0.01,
            min(1.0, float(command.payload.get("interval_seconds", 0.05))),
        )
        self.current_step = 0
        self.progress = 0
        self._ack(command)
        self.status = TaskStatus.STARTING
        self._status_event()
        self._log("INFO", "Mock 演练任务正在启动")
        self.status = TaskStatus.RUNNING
        self.next_progress_at = time.monotonic() + self.interval_seconds
        self.next_heartbeat_at = time.monotonic()
        self._status_event()

    def _handle_pause(self, command: Command) -> None:
        if not self._matches_active_task(command, TaskStatus.RUNNING):
            return
        self._ack(command)
        self.status = TaskStatus.PAUSED
        self._status_event()
        self._log("INFO", "Mock 演练任务已暂停")

    def _handle_resume(self, command: Command) -> None:
        if not self._matches_active_task(command, TaskStatus.PAUSED):
            return
        self._ack(command)
        self.status = TaskStatus.RUNNING
        self.next_progress_at = time.monotonic() + self.interval_seconds
        self._status_event()
        self._log("INFO", "Mock 演练任务已恢复")

    def _handle_stop(self, command: Command) -> None:
        if not self._matches_active_task(
            command,
            TaskStatus.STARTING,
            TaskStatus.RUNNING,
            TaskStatus.PAUSED,
        ):
            return
        self._ack(command)
        self.status = TaskStatus.STOPPING
        self._status_event()
        self._log("INFO", "Mock 演练任务正在停止")
        self.status = TaskStatus.CANCELLED
        self._emit(
            Event.create(
                EventType.CANCELLED,
                module_id=self.module_id,
                task_id=self.task_id,
                payload={"progress": self.progress},
            )
        )

    def _handle_shutdown(self, command: Command) -> None:
        if self.status in {
            TaskStatus.STARTING,
            TaskStatus.RUNNING,
            TaskStatus.PAUSED,
        }:
            self.status = TaskStatus.STOPPING
            self._status_event()
            self.status = TaskStatus.CANCELLED
            self._emit(
                Event.create(
                    EventType.CANCELLED,
                    module_id=self.module_id,
                    task_id=self.task_id,
                    payload={"progress": self.progress, "reason": "shutdown"},
                )
            )
        self._ack(command)
        self.shutdown_requested = True

    def _matches_active_task(
        self, command: Command, *allowed_statuses: TaskStatus
    ) -> bool:
        if command.task_id != self.task_id or self.status not in allowed_statuses:
            self._fail_command(
                command,
                ErrorCode.INVALID_STATE,
                f"Command is invalid while task status is {self.status.value}",
            )
            return False
        return True

    def _advance_task(self) -> None:
        if self.status is not TaskStatus.RUNNING:
            return
        now = time.monotonic()
        if now < self.next_progress_at:
            return

        self.current_step += 1
        self.progress = min(100, round(self.current_step * 100 / self.steps))
        self._emit(
            Event.create(
                EventType.PROGRESS,
                module_id=self.module_id,
                task_id=self.task_id,
                payload={
                    "progress": self.progress,
                    "step": self.current_step,
                    "total_steps": self.steps,
                },
            )
        )
        self._log("INFO", f"Mock 演练进度 {self.progress}%")
        self.next_progress_at = now + self.interval_seconds

        if self.current_step >= self.steps:
            self.status = TaskStatus.COMPLETED
            self._emit(
                Event.create(
                    EventType.COMPLETED,
                    module_id=self.module_id,
                    task_id=self.task_id,
                    payload={"progress": 100},
                )
            )

    def _emit_heartbeat_if_due(self) -> None:
        if self.status not in {TaskStatus.RUNNING, TaskStatus.PAUSED}:
            return
        now = time.monotonic()
        if now < self.next_heartbeat_at:
            return
        self._emit(
            Event.create(
                EventType.HEARTBEAT,
                module_id=self.module_id,
                task_id=self.task_id,
                payload={
                    "status": self.status.value,
                    "progress": self.progress,
                },
            )
        )
        self.next_heartbeat_at = now + 0.25

    def _ack(self, command: Command, **payload) -> None:
        self._emit(
            Event.create(
                EventType.ACK,
                module_id=self.module_id,
                task_id=command.task_id,
                payload={"command_id": command.command_id, **payload},
            )
        )

    def _status_event(self) -> None:
        self._emit(
            Event.create(
                EventType.STATUS,
                module_id=self.module_id,
                task_id=self.task_id,
                payload={"status": self.status.value, "progress": self.progress},
            )
        )

    def _log(self, level: str, message: str) -> None:
        self._emit(
            Event.create(
                EventType.LOG,
                module_id=self.module_id,
                task_id=self.task_id,
                payload={"level": level, "message": message},
            )
        )

    def _fail_command(
        self, command: Command, code: ErrorCode, message: str
    ) -> None:
        self._emit(
            Event.create(
                EventType.FAILED,
                module_id=self.module_id,
                task_id=command.task_id,
                payload={"command_id": command.command_id},
                error_code=code,
                error_message=message,
            )
        )

    @staticmethod
    def _emit(event: Event) -> None:
        sys.stdout.write(serialize_message(event) + "\n")
        sys.stdout.flush()


def main() -> int:
    return MockWorker().run()


if __name__ == "__main__":
    raise SystemExit(main())
