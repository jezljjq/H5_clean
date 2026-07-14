# H5_clean v2.0.01 Architecture

## Layers

| Layer | Responsibility | Must not do |
| --- | --- | --- |
| `ui/` | Collect user intent and render AppState/logs | Start subprocesses, parse JSON, infer task success |
| `controllers/` | Coordinate UI intent, tasks, modules and workers | Access concrete Qt widgets |
| `core/` | State machine, event bus, AppState and module registry | Depend on PySide6 |
| `protocol/` | Versioned command/event models and JSON Lines encoding | Store credentials or depend on UI |
| `services/` | Process and external-service transport boundaries | Contain business-specific UI logic |
| `workers/` | Isolated executable work units | Manipulate main-window widgets |
| `backends/` | Future real capture/click adapters | Pretend unavailable integrations succeeded |

## Data Flow

```mermaid
flowchart LR
    UI["PySide6 MainWindow"] -->|user intent| MC["MainController"]
    MC --> TC["TaskController"]
    TC --> TM["TaskManager"]
    TC --> MM["ModuleManager"]
    TC --> WC["WorkerClient"]
    WC -->|JSON Lines stdin| MW["Mock Worker"]
    MW -->|JSON Lines stdout| WC
    WC -->|worker.event| EB["EventBus"]
    EB --> TC
    TC --> AS["AppState"]
    TC -->|state/log topics| EB
    EB -->|Qt Signal bridge| UI
```

Worker stdout is read on a background thread. EventBus callbacks run on the publishing thread, so UI subscribers emit through `UiEventBridge`; Qt delivers widget updates on the UI thread.

EventBus isolates subscriber exceptions. Failures are written directly through the `h5.event_bus` logger rather than republished through the same bus, so one bad subscriber cannot stop later subscribers or create recursive error events.

## Protocol

Protocol version is `2.0`. Every message contains its version, message kind, ID, module, timestamp, payload and optional task ID. Events can also contain an error code and message.

Commands: Ping, GetStatus, StartTask, PauseTask, ResumeTask, StopTask and Shutdown.

Events: Ack, Log, Progress, Status, Heartbeat, Completed, Failed and Cancelled.

Unknown JSON fields are ignored. Invalid JSON, unknown commands and unsupported versions produce explicit protocol errors.

## Task State Machine

Primary successful path:

```text
Idle -> Queued -> Starting -> Running -> Completed
```

Pause and resume:

```text
Running -> Paused -> Running
```

Cancellation:

```text
Running/Paused -> Stopping -> Cancelled
```

Failures are accepted from active states. Illegal transitions raise `InvalidTaskTransition`; UI text is never used as proof of success.

## Process Ownership and Exit

- WorkerClient launches only a configured project-local entrypoint.
- Commands are passed as an argument list with `shell=False`.
- Only processes created by the current WorkerClient are stopped.
- Shutdown uses a protocol command, finite wait, terminate, then kill as a final bounded fallback.
- stdout and stderr reader threads are joined and streams are closed.
- Unexpected Worker exit emits a Failed event and marks the active task Failed.
