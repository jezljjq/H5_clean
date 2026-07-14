# Module Integration Boundary

This document defines future integration contracts. None of these real modules are connected in v2.0.01.

## Launcher

- Execution mode: worker.
- Integrate a stable headless core or CLI adapter only.
- Do not copy the original launcher UI into H5_clean.
- Credentials, cookies and tokens must be passed through a future secure runtime channel, never committed to config.

## Syncer

- Execution mode: lightweight worker.
- The future worker may reference `WindowSyncer.Core.dll` through a narrow adapter.
- Do not package or launch the original WPF application as part of H5_clean.
- Window identities and mappings must come from runtime configuration, not constants.

## Role Information Service

- Execution mode: local HTTP client.
- Keep the service as an independent process and codebase.
- Define request timeouts, health checks and typed response validation before connection.
- Do not merge service source or secrets into the desktop application.

## Vision

- Execution mode: inference worker.
- Package only the final inference entrypoint, approved model and runtime rules when that phase begins.
- Exclude capture tools, training data, labels, `runs/`, notebooks and training utilities.
- No OpenCV, OCR or YOLO dependency is introduced in the current phase.

## Required Contract for Any Future Module

Each module must declare `module_id`, display name, execution mode, enabled state, relative entrypoint, capabilities and health status. Integration requires protocol tests, lifecycle tests, timeout behavior, cleanup behavior and an explicit phase approval.
