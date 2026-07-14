from datetime import datetime

from models.log_entry import LogEntry


class UiLogger:
    """Formats structured log entries for the existing UI text widget."""

    def __init__(self, log_widget):
        self.log_widget = log_widget

    def info(self, message: str) -> None:
        self.write(LogEntry(level="INFO", message=message))

    def write(self, entry: LogEntry) -> None:
        try:
            timestamp = datetime.fromisoformat(entry.timestamp).astimezone()
            time_text = timestamp.strftime("%H:%M:%S")
        except ValueError:
            time_text = datetime.now().strftime("%H:%M:%S")
        task_id = entry.task_id or "-"
        self.log_widget.appendPlainText(
            f"[{time_text}] [{entry.level}] [{entry.module_id}] "
            f"[{task_id}] {entry.message}"
        )
