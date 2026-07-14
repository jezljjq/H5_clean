from enum import Enum


class ErrorCode(str, Enum):
    INVALID_JSON = "invalid_json"
    INVALID_MESSAGE = "invalid_message"
    VERSION_MISMATCH = "version_mismatch"
    UNKNOWN_COMMAND = "unknown_command"
    INVALID_STATE = "invalid_state"
    MODULE_DISABLED = "module_disabled"
    WORKER_START_FAILED = "worker_start_failed"
    WORKER_EXITED = "worker_exited"
    WORKER_IO_ERROR = "worker_io_error"
    INTERNAL_ERROR = "internal_error"
