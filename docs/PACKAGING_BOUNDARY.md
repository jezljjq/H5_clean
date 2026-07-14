# Packaging Boundary

No EXE is produced in v2.0.01. These rules define the later packaging boundary.

## Allowed in a Future Main Package

- H5_clean Python source and approved configuration.
- One selected Python/Qt runtime produced by the packaging tool.
- Protocol, controller, core and UI modules.
- Approved headless Worker entrypoints.
- Approved final inference model and minimal runtime rules when Vision is explicitly integrated.
- Required native libraries with documented origin and license.

## Forbidden

- Complete sibling-project source trees or their independent UIs.
- The launcher UI, syncer WPF App, role-service source tree or YOLO capture/training application.
- Multiple bundled Python or Qt runtimes.
- Training datasets, labels, `runs/`, screenshots, caches or annotation tools.
- Passwords, cookies, tokens, account mappings or machine-specific business paths.
- Development caches, test fixtures, logs and temporary code-review databases.

## Build-Time Checks

A future packager must start from an explicit allowlist, report package contents and sizes, scan for credentials, verify Worker entrypoints and run startup/shutdown smoke tests. Packaging must not discover sibling folders dynamically.
