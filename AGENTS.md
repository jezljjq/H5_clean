# H5_clean Engineering Rules

- H5_clean is the only main integration workspace. Do not copy entire sibling projects into it.
- Keep UI, controllers, core state, protocols, services, workers, and future adapters separated.
- UI widgets may send user intent and render state; they must not manage subprocesses, threads, or JSON protocols.
- Future launcher, syncer, role service, and vision integrations must use explicit worker or HTTP boundaries.
- Do not add real credentials, cookies, tokens, account mappings, window titles, coordinates, resolutions, or machine-specific business paths to defaults.
- Do not connect real window scanning, clicking, launcher, syncer, OCR, YOLO, or DM functionality without an explicit phase plan.
- Do not package an EXE in the architecture phase.
- Do not bulk-delete files or use destructive Git commands such as `git reset --hard` or `git clean -fd`.
- Do not automatically commit or push changes.
- When no version is specified, increment the patch component by `0.0.01`. Explicit release plans override this rule.
- Before handoff, run the full unit-test suite and `python -m compileall .`.
- Status reports must distinguish completed, developed but unverified, incomplete, blocked, and next work.
