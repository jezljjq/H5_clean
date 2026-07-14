from collections.abc import Callable
from pathlib import Path

from controllers.task_controller import TaskController
from controllers.topics import APP_LOG, APP_STATE_CHANGED
from core.app_state import AppState, AppStateSnapshot
from core.event_bus import EventBus
from core.module_manager import ModuleManager
from core.task_manager import TaskManager
from models.log_entry import LogEntry


class MainController:
    def __init__(self, project_root: str | Path):
        self.project_root = Path(project_root).resolve()
        self.event_bus = EventBus()
        self.app_state = AppState()
        self.task_manager = TaskManager()
        self.module_manager = ModuleManager.from_json(
            self.project_root / "configs" / "modules.json"
        )
        self.task_controller = TaskController(
            project_root=self.project_root,
            event_bus=self.event_bus,
            app_state=self.app_state,
            task_manager=self.task_manager,
            module_manager=self.module_manager,
        )
        self._shutdown = False

    def subscribe_state(
        self, callback: Callable[[AppStateSnapshot], None]
    ) -> Callable[[], None]:
        return self.event_bus.subscribe(APP_STATE_CHANGED, callback)

    def subscribe_log(
        self, callback: Callable[[LogEntry], None]
    ) -> Callable[[], None]:
        return self.event_bus.subscribe(APP_LOG, callback)

    def snapshot(self) -> AppStateSnapshot:
        return self.app_state.snapshot()

    def announce_startup(self, version: str) -> None:
        self.event_bus.publish(APP_STATE_CHANGED, self.app_state.snapshot())
        self.log("INFO", f"程序启动，当前版本：{version}")

    def start_global(self, run_mode: str) -> str | None:
        if run_mode != "演练模式":
            self.log("WARNING", "真实业务尚未接入，本次未执行")
            return None
        return self.task_controller.start_exercise()

    def pause_or_resume_global(self) -> bool:
        return self.task_controller.pause_or_resume()

    def stop_global(self) -> bool:
        return self.task_controller.stop()

    def unavailable_action(self, action: str) -> None:
        self.log("INFO", f"点击了{action}，功能未接入")

    def log(
        self,
        level: str,
        message: str,
        *,
        module_id: str = "core",
        task_id: str | None = None,
    ) -> None:
        self.event_bus.publish(
            APP_LOG,
            LogEntry(
                level=level.upper(),
                message=message,
                module_id=module_id,
                task_id=task_id,
            ),
        )

    def shutdown(self) -> None:
        if self._shutdown:
            return
        self._shutdown = True
        self.task_controller.shutdown()

    @property
    def worker_running(self) -> bool:
        return self.task_controller.worker_running
