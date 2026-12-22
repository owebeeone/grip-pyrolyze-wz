# AGENTS

## Scope
This file defines workspace-level instructions for `grip-pyrolyze-wz` (GWZ workspace root and its member repositories).

## GWZ transition
- On 2026-10-10, the workspace transitioned from the `grip-pyrolyze-dev` submodule layout to GWZ. Members are now self-contained Git repositories, not root Git submodules; do not use submodule commands to manage them.
- `grip-pyrolyze-wz` is the canonical workspace. Legacy `grip-pyrolyze-dev` references now resolve to it, but all future commands, working directories, and file references must use the `grip-pyrolyze-wz` name explicitly.
- Use GWZ for workspace-wide operations and membership changes; do not manually edit GWZ-managed instructions or configuration.

## Paths in version control
- Do not store absolute filesystem paths (for example `/Users/...` or `C:\...`) in any committed file—docs, configs, examples, scripts, or tests.
- Prefer paths relative to the **root of the git repository that owns the file**. In a member repository, use its own root (e.g. `examples/foo.py` inside `pyrolyze`), not a path through the parent workspace or a machine-specific prefix.

## Test coverage shape
- Prefer canonical fixture, golden, snapshot, or integration-style coverage for successful end-to-end behavior when a project already has that harness.
- Keep bespoke unit tests focused on narrow mechanics, recognition/parsing checks, edge-case failures, and diagnostics that the canonical harness cannot express cleanly.
- Avoid duplicating the same success-path assertions in both bespoke tests and canonical output tests; duplicated coverage increases maintenance cost without improving confidence.

## Reactive state
- Represent application state that needs tracking with GRIP atoms/taps in the owning context. Express derived values through graph dependencies and subscribe to them from the UI.
- Reuse the existing context and its lifetime; do not hide tracked state in mutable objects, memo snapshots, or manual redraw counters. Reserve memoization for exceptional native resource identity, with a concrete lifetime reason.

Read and follow `AGENTS_GWZ.md` before doing any work in this workspace.
