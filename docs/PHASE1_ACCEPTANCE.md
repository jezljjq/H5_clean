# Phase 1 Acceptance

## Implemented

- [x] v2.0.01 window title and startup log.
- [x] UI/controller/core/protocol/worker separation.
- [x] Commands, events, task statuses and error codes.
- [x] JSON serialization, version rejection and unknown-field handling.
- [x] EventBus, AppState, TaskManager and ModuleManager.
- [x] Relative module configuration with disabled future modules.
- [x] WorkerClient process start, IO threads, failure reporting and cleanup.
- [x] Mock Worker Ping, status, progress, heartbeat, pause, resume, stop and shutdown.
- [x] Global start/pause/resume/stop UI connection.
- [x] Non-exercise mode refuses execution.
- [x] Structured UI logs and state-driven top status.

## Deliberately Not Implemented

- [ ] Real window scanning or window arrangement.
- [ ] Real launcher, auction or account actions.
- [ ] Real syncer or role information service.
- [ ] YOLO, OCR, DM plugin or real clicking.
- [ ] EXE packaging.

## Final Verification

- [x] Full unit-test suite completed: 44 tests, 0 failures.
- [x] `python -m compileall .` completed successfully.
- [x] Git status and bridge status reviewed.
