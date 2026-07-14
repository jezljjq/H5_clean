import os
import subprocess
import sys
import threading
from collections import deque
from collections.abc import Callable
from pathlib import Path

from protocol.commands import Command, CommandType
from protocol.error_codes import ErrorCode
from protocol.events import Event, EventType
from protocol.serialization import ProtocolError, deserialize_message, serialize_message


class WorkerClientError(RuntimeError):
    pass


class WorkerClient:
    """Owns one worker subprocess and its JSON Lines transport."""

    def __init__(
        self,
        *,
        entrypoint: str | Path,
        project_root: str | Path,
        module_id: str,
        event_callback: Callable[[Event], None],
        python_executable: str | None = None,
    ):
        self.project_root = Path(project_root).resolve()
        candidate = Path(entrypoint)
        self.entrypoint = (
            candidate.resolve()
            if candidate.is_absolute()
            else (self.project_root / candidate).resolve()
        )
        if not self.entrypoint.is_relative_to(self.project_root):
            raise WorkerClientError("Worker entrypoint must be inside the project root")

        self.module_id = module_id
        self.event_callback = event_callback
        self.python_executable = python_executable or sys.executable
        self._lock = threading.RLock()
        self._write_lock = threading.Lock()
        self._process: subprocess.Popen[str] | None = None
        self._stdout_thread: threading.Thread | None = None
        self._stderr_thread: threading.Thread | None = None
        self._stderr_lines: deque[str] = deque(maxlen=20)
        self._expected_exit = False
        self._failure_emitted = False
        self._last_task_id: str | None = None

    @property
    def is_running(self) -> bool:
        with self._lock:
            return self._process is not None and self._process.poll() is None

    @property
    def process_id(self) -> int | None:
        with self._lock:
            return self._process.pid if self._process is not None else None

    def start(self) -> None:
        with self._lock:
            if self.is_running:
                return
            if not self.entrypoint.is_file():
                raise WorkerClientError(
                    f"Worker entrypoint does not exist: {self.entrypoint}"
                )

            creationflags = 0
            if os.name == "nt" and hasattr(subprocess, "CREATE_NO_WINDOW"):
                creationflags = subprocess.CREATE_NO_WINDOW

            try:
                process = subprocess.Popen(
                    [self.python_executable, "-u", str(self.entrypoint)],
                    cwd=str(self.project_root),
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    bufsize=1,
                    shell=False,
                    creationflags=creationflags,
                )
            except OSError as exc:
                raise WorkerClientError(f"Failed to start worker: {exc}") from exc

            self._process = process
            self._expected_exit = False
            self._failure_emitted = False
            self._stderr_lines.clear()
            self._stdout_thread = threading.Thread(
                target=self._read_stdout,
                args=(process,),
                name=f"{self.module_id}-stdout",
                daemon=True,
            )
            self._stderr_thread = threading.Thread(
                target=self._read_stderr,
                args=(process,),
                name=f"{self.module_id}-stderr",
                daemon=True,
            )
            self._stdout_thread.start()
            self._stderr_thread.start()

    def send(self, command: Command) -> None:
        with self._write_lock:
            with self._lock:
                process = self._process
                if process is None or process.poll() is not None or process.stdin is None:
                    raise WorkerClientError("Worker is not running")
                self._last_task_id = command.task_id or self._last_task_id
                stdin = process.stdin
            try:
                stdin.write(serialize_message(command) + "\n")
                stdin.flush()
            except (BrokenPipeError, OSError) as exc:
                raise WorkerClientError(f"Failed to write worker command: {exc}") from exc

    def close(self, timeout: float = 2.0) -> None:
        with self._lock:
            process = self._process
            if process is None:
                return
            self._expected_exit = True

        if process.poll() is None:
            try:
                self.send(
                    Command.create(
                        CommandType.SHUTDOWN,
                        module_id=self.module_id,
                        task_id=self._last_task_id,
                    )
                )
            except WorkerClientError:
                pass

            try:
                process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                process.terminate()
                try:
                    process.wait(timeout=1.0)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=1.0)

        current_thread = threading.current_thread()
        for thread in (self._stdout_thread, self._stderr_thread):
            if thread is not None and thread is not current_thread:
                thread.join(timeout=1.0)

        for stream in (process.stdin, process.stdout, process.stderr):
            if stream is not None:
                try:
                    stream.close()
                except OSError:
                    pass

        with self._lock:
            if self._process is process:
                self._process = None
            self._stdout_thread = None
            self._stderr_thread = None

    def _read_stdout(self, process: subprocess.Popen[str]) -> None:
        try:
            if process.stdout is None:
                return
            for raw_line in process.stdout:
                line = raw_line.strip()
                if not line:
                    continue
                try:
                    message = deserialize_message(line)
                    if not isinstance(message, Event):
                        raise ProtocolError(
                            ErrorCode.INVALID_MESSAGE,
                            "Worker stdout must contain events",
                        )
                except ProtocolError as exc:
                    self._emit_failure(exc.code, str(exc))
                    continue
                self.event_callback(message)
        except OSError as exc:
            self._emit_failure(ErrorCode.WORKER_IO_ERROR, str(exc))
        finally:
            return_code = process.wait()
            with self._lock:
                expected_exit = self._expected_exit
            if not expected_exit:
                stderr = " | ".join(self._stderr_lines)
                detail = f"Worker exited unexpectedly with code {return_code}"
                if stderr:
                    detail = f"{detail}: {stderr}"
                self._emit_failure(ErrorCode.WORKER_EXITED, detail)

    def _read_stderr(self, process: subprocess.Popen[str]) -> None:
        if process.stderr is None:
            return
        try:
            for raw_line in process.stderr:
                line = raw_line.strip()
                if line:
                    self._stderr_lines.append(line)
        except OSError:
            return

    def _emit_failure(self, code: ErrorCode, message: str) -> None:
        with self._lock:
            if self._failure_emitted:
                return
            self._failure_emitted = True
        self.event_callback(
            Event.create(
                EventType.FAILED,
                module_id=self.module_id,
                task_id=self._last_task_id,
                error_code=code,
                error_message=message,
            )
        )
