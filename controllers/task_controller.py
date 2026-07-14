import logging
import threading
from pathlib import Path
from typing import Any
from uuid import uuid4

from controllers.topics import APP_LOG, APP_STATE_CHANGED, WORKER_EVENT
from core.app_state import AppState, AppStateSnapshot
from core.event_bus import EventBus
from core.module_manager import ModuleDisabledError, ModuleManager
from core.task_manager import InvalidTaskTransition, TaskManager
from models.log_entry import LogEntry
from models.module import HealthStatus
from protocol.commands import Command, CommandType
from protocol.events import Event, EventType
from protocol.task_status import TaskStatus
from services.worker_client import WorkerClient, WorkerClientError


LOGGER = logging.getLogger(__name__)


class TaskController:
    def __init__(
        self,
        *,
        project_root: str | Path,
        event_bus: EventBus,
        app_state: AppState,
        task_manager: TaskManager,
        module_manager: ModuleManager,
    ):
        self.project_root = Path(project_root).resolve()
        self.event_bus = event_bus
        self.app_state = app_state
        self.task_manager = task_manager
        self.module_manager = module_manager
        self.worker_client: WorkerClient | None = None
        self.current_task_id: str | None = None
        self._lock = threading.RLock()
        self._shutdown = False
        self._shutting_down = False
        self._unsubscribe_worker = self.event_bus.subscribe(
            WORKER_EVENT, self._on_worker_event
        )

    def start_exercise(self, payload: dict[str, Any] | None = None) -> str | None:
        with self._lock:
            if self._shutdown or self._shutting_down:
                self._log("ERROR", "控制器已关闭，无法启动任务")
                return None
            if self._has_active_task():
                self._log("WARNING", "已有任务正在运行，本次未重复启动")
                return None

            try:
                module = self.module_manager.require_enabled("mock")
            except ModuleDisabledError as exc:
                self._log("ERROR", str(exc), module_id="mock")
                return None
            if not module.entrypoint:
                self._log("ERROR", "Mock Worker 未配置入口", module_id="mock")
                return None

            task_id = f"mock-{uuid4().hex[:12]}"
            self.current_task_id = task_id
            self.task_manager.create_task(task_id, "mock")
            self.task_manager.transition(task_id, TaskStatus.QUEUED)
            self.task_manager.transition(task_id, TaskStatus.STARTING)
            self.module_manager.update_health("mock", HealthStatus.STARTING)
            self._update_state(
                module_id="mock",
                task_id=task_id,
                task_status=TaskStatus.STARTING,
                progress=0,
                worker_health=HealthStatus.STARTING,
                message="Mock Worker 启动中",
            )
            self._log("INFO", "正在启动 Mock 演练任务", task_id=task_id)

            try:
                self._ensure_worker(module.entrypoint)
                self.module_manager.update_health("mock", HealthStatus.HEALTHY)
                self._update_state(
                    worker_health=HealthStatus.HEALTHY,
                    message="等待 Worker 状态事件",
                )
                self.worker_client.send(
                    Command.create(
                        CommandType.START_TASK,
                        module_id="mock",
                        task_id=task_id,
                        payload=payload or {},
                    )
                )
            except (OSError, WorkerClientError) as exc:
                self._fail_current(f"Mock Worker 启动失败：{exc}")
                return None
            return task_id

    def pause_or_resume(self) -> bool:
        with self._lock:
            record = self._current_record()
            if record is None or self.worker_client is None:
                self._log("WARNING", "当前没有可暂停或恢复的任务")
                return False
            if record.status is TaskStatus.RUNNING:
                command_type = CommandType.PAUSE_TASK
            elif record.status is TaskStatus.PAUSED:
                command_type = CommandType.RESUME_TASK
            else:
                self._log(
                    "WARNING",
                    f"任务状态 {record.status.value} 不支持暂停或恢复",
                    task_id=record.task_id,
                )
                return False
            try:
                self.worker_client.send(
                    Command.create(
                        command_type,
                        module_id="mock",
                        task_id=record.task_id,
                    )
                )
            except WorkerClientError as exc:
                self._fail_current(f"Worker 通信失败：{exc}")
                return False
            return True

    def stop(self) -> bool:
        with self._lock:
            record = self._current_record()
            if record is None or self.worker_client is None:
                self._log("WARNING", "当前没有可停止的任务")
                return False
            if record.status not in {
                TaskStatus.STARTING,
                TaskStatus.RUNNING,
                TaskStatus.PAUSED,
            }:
                self._log(
                    "WARNING",
                    f"任务状态 {record.status.value} 不支持停止",
                    task_id=record.task_id,
                )
                return False
            try:
                self.worker_client.send(
                    Command.create(
                        CommandType.STOP_TASK,
                        module_id="mock",
                        task_id=record.task_id,
                    )
                )
            except WorkerClientError as exc:
                self._fail_current(f"Worker 通信失败：{exc}")
                return False
            return True

    def shutdown(self) -> None:
        with self._lock:
            if self._shutdown or self._shutting_down:
                return
            self._shutting_down = True
            record = self._current_record()
            client = self.worker_client

        if (
            client is not None
            and record is not None
            and record.status in {
                TaskStatus.STARTING,
                TaskStatus.RUNNING,
                TaskStatus.PAUSED,
            }
        ):
            try:
                client.send(
                    Command.create(
                        CommandType.STOP_TASK,
                        module_id=record.module_id,
                        task_id=record.task_id,
                    )
                )
            except WorkerClientError:
                LOGGER.exception("Failed to request task stop during shutdown")

        if client is not None:
            client.close()

        with self._lock:
            self._cancel_active_task_after_worker_exit()
            self.module_manager.update_health("mock", HealthStatus.STOPPED)
            self._update_state(
                worker_health=HealthStatus.STOPPED,
                message="Worker 已退出",
            )
            self.worker_client = None
            unsubscribe = self._unsubscribe_worker
            self._unsubscribe_worker = None
            self._shutdown = True
            self._shutting_down = False

        if unsubscribe is not None:
            try:
                unsubscribe()
            except Exception:
                LOGGER.exception("Failed to unsubscribe Worker event handler")

    @property
    def worker_running(self) -> bool:
        return self.worker_client is not None and self.worker_client.is_running

    def _ensure_worker(self, entrypoint: str) -> None:
        if self.worker_client is not None and self.worker_client.is_running:
            return
        if self.worker_client is not None:
            self.worker_client.close()
        self.worker_client = WorkerClient(
            entrypoint=entrypoint,
            project_root=self.project_root,
            module_id="mock",
            event_callback=lambda event: self.event_bus.publish(WORKER_EVENT, event),
        )
        self.worker_client.start()

    def _on_worker_event(self, event: Event) -> None:
        with self._lock:
            if self._shutdown:
                return

            if event.event is EventType.HEARTBEAT:
                self._handle_heartbeat(event)
                return

            if event.event is EventType.ACK:
                return

            if not self._belongs_to_current_task(event):
                self._log(
                    "WARNING",
                    f"已忽略非当前任务事件：{event.event.value}",
                    module_id=event.module_id,
                    task_id=event.task_id,
                    timestamp=event.timestamp,
                )
                return

            if event.event is EventType.LOG:
                self._log(
                    str(event.payload.get("level", "INFO")),
                    str(event.payload.get("message", "")),
                    module_id=event.module_id,
                    task_id=event.task_id,
                    timestamp=event.timestamp,
                )
                return

            if event.event is EventType.PROGRESS:
                self._update_state(
                    progress=int(event.payload.get("progress", 0)),
                    message="Mock 演练运行中",
                )
                return

            if event.event is EventType.STATUS:
                self._apply_status_event(event)
                return

            if event.event is EventType.COMPLETED:
                self._apply_terminal_event(
                    event,
                    TaskStatus.COMPLETED,
                    "Mock 演练任务已完成",
                    "INFO",
                )
                return

            if event.event is EventType.CANCELLED:
                self._apply_terminal_event(
                    event,
                    TaskStatus.CANCELLED,
                    "Mock 演练任务已取消",
                    "WARNING",
                )
                return

            if event.event is EventType.FAILED:
                message = event.error_message or "Worker 返回失败事件"
                self.module_manager.update_health("mock", HealthStatus.UNHEALTHY)
                self._fail_current(message)

    def _apply_status_event(self, event: Event) -> None:
        try:
            status = TaskStatus(str(event.payload["status"]))
        except (KeyError, ValueError):
            self._fail_current("Worker 返回无效任务状态")
            return
        try:
            self.task_manager.transition(event.task_id, status)
        except InvalidTaskTransition as exc:
            self._fail_current(str(exc))
            return
        self._update_state(
            task_status=status,
            progress=int(event.payload.get("progress", self.app_state.snapshot().progress)),
            message=f"任务状态：{status.value}",
        )

    def _apply_terminal_event(
        self,
        event: Event,
        status: TaskStatus,
        message: str,
        level: str,
    ) -> None:
        try:
            self.task_manager.transition(event.task_id, status)
        except InvalidTaskTransition as exc:
            self._fail_current(str(exc))
            return
        progress = int(event.payload.get("progress", self.app_state.snapshot().progress))
        self._update_state(task_status=status, progress=progress, message=message)
        self._log(level, message, task_id=event.task_id)

    def _fail_current(self, message: str) -> None:
        record = self._current_record()
        if record is not None and not record.status.is_terminal:
            try:
                self.task_manager.transition(record.task_id, TaskStatus.FAILED, message)
            except InvalidTaskTransition:
                pass
        self.module_manager.update_health("mock", HealthStatus.UNHEALTHY)
        self._update_state(
            task_status=TaskStatus.FAILED,
            worker_health=HealthStatus.UNHEALTHY,
            message=message,
        )
        self._log("ERROR", message, task_id=self.current_task_id)

    def _belongs_to_current_task(self, event: Event) -> bool:
        record = self._current_record()
        if record is None:
            return False
        if event.module_id != record.module_id:
            return False
        if event.event is EventType.LOG and event.task_id is None:
            return True
        return event.task_id == record.task_id

    def _handle_heartbeat(self, event: Event) -> None:
        try:
            module = self.module_manager.get(event.module_id)
        except KeyError:
            self._log(
                "WARNING",
                "已忽略未知模块 Heartbeat",
                module_id=event.module_id,
                task_id=event.task_id,
                timestamp=event.timestamp,
            )
            return
        if not module.enabled:
            self._log(
                "WARNING",
                "已忽略禁用模块 Heartbeat",
                module_id=event.module_id,
                task_id=event.task_id,
                timestamp=event.timestamp,
            )
            return

        self.module_manager.update_health(event.module_id, HealthStatus.HEALTHY)
        record = self._current_record()
        if (
            record is None
            or event.module_id != record.module_id
            or event.task_id != record.task_id
        ):
            return
        self._update_state(
            worker_health=HealthStatus.HEALTHY,
            last_heartbeat=event.timestamp,
        )

    def _cancel_active_task_after_worker_exit(self) -> None:
        record = self._current_record()
        if record is None or record.status.is_terminal:
            return
        try:
            if record.status in {
                TaskStatus.STARTING,
                TaskStatus.RUNNING,
                TaskStatus.PAUSED,
            }:
                record = self.task_manager.transition(
                    record.task_id,
                    TaskStatus.STOPPING,
                    "application shutdown",
                )
            if record.status is TaskStatus.QUEUED:
                record = self.task_manager.transition(
                    record.task_id,
                    TaskStatus.CANCELLED,
                    "application shutdown",
                )
            elif record.status is TaskStatus.STOPPING:
                record = self.task_manager.transition(
                    record.task_id,
                    TaskStatus.CANCELLED,
                    "application shutdown",
                )
        except InvalidTaskTransition:
            LOGGER.exception("Failed to cancel active task during shutdown")
            return
        self._update_state(
            task_status=record.status,
            message="任务已随程序退出取消",
        )

    def _has_active_task(self) -> bool:
        record = self._current_record()
        return record is not None and not record.status.is_terminal

    def _current_record(self):
        if self.current_task_id is None:
            return None
        return self.task_manager.get(self.current_task_id)

    def _update_state(self, **changes) -> AppStateSnapshot:
        snapshot = self.app_state.update(**changes)
        self.event_bus.publish(APP_STATE_CHANGED, snapshot)
        return snapshot

    def _log(
        self,
        level: str,
        message: str,
        *,
        module_id: str = "mock",
        task_id: str | None = None,
        timestamp: str = "",
    ) -> None:
        self.event_bus.publish(
            APP_LOG,
            LogEntry(
                level=level.upper(),
                message=message,
                module_id=module_id,
                task_id=task_id,
                timestamp=timestamp,
            ),
        )
