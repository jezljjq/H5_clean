from PySide6.QtCore import QObject, Signal


class UiEventBridge(QObject):
    state_received = Signal(object)
    log_received = Signal(object)
