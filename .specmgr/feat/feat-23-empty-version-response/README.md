---
classification: null
created: '2026-12-29T07:27:33.279+01:00'
id: feat-23-empty-version-response
status: planning
type: feat
updated: '2026-12-29T11:08:34.498+01:00'
version: 1.0.0
---

# Feature: Populate the MCP initialize response's serverInfo.version field

## Plan

### Overview

The MCP `initialize` result currently reports an empty `serverInfo.version` — the v3.2.0 smoke test (clean PyPI install, Python 3.12, stdio client) logged `server: asdste100-mcp (version: "")`, while the `asdste100://version` resource already reports correct versions via `importlib.metadata.version(...)`. This feature populates the `MCPServer`'s `Implementation` version from the same authoritative source, so MCP clients can determine the server version during the handshake.

### Requirements

- REQ-001: The `initialize` response's `serverInfo.version` must report the installed `biz-dfch-asdste100mcp` distribution version and must not be empty on a normal install.
- REQ-002: The version must resolve via `importlib.metadata.version("biz-dfch-asdste100mcp")`, falling back to the package's `__version__` when the metadata lookup fails.
- REQ-003: A test must pin the initialize response's version field so a regression fails the build.

### Acceptance Criteria

- [ ] ACC-001: A stdio client's `initialize` call returns a non-empty `serverInfo.version` equal to the installed distribution version.
- [ ] ACC-002: With distribution metadata unavailable, the `__version__` fallback is used (no crash, no empty string).
- [ ] ACC-003: A test pinning the initialize response's version field passes on all supported Python versions (3.11, 3.12, 3.13, 3.14).

### Scope

#### Included

- `server.py` — populate the `MCPServer`'s `Implementation` version.
- `__init__.py` — add `__version__`, the concrete fallback value for when distribution metadata is unavailable.
- A version-resolution helper (metadata lookup with `__version__` fallback on `PackageNotFoundError`).
- Tests: the initialize-response version pin and the `PackageNotFoundError` fallback test.

#### Explicitly Out Of Scope

- The `asdste100://version` resource (already correct).
- The MCP Registry listing staleness (issue #22, tracked separately).
- Other `serverInfo` fields (the name is already correct).
- Keeping the `__init__.py` `__version__` literal in sync with `pyproject.toml` on release (release-process concern; see Design Notes).

### Design Notes

The `MCPServer` from `mcp.server` takes an `Implementation` (name + version) that fills `serverInfo` in the `initialize` result; `server.py` currently constructs it with only `name`, `instructions`, and `lifespan`, so `version` stays empty. The fix passes a `version` resolved by a small helper: `importlib.metadata.version("biz-dfch-asdste100mcp")` first, then the package's `__version__` as fallback.

`__init__.py` defines no `__version__` today; this feature adds one, mirroring the `version` in `pyproject.toml`. Tolerating its absence was the alternative, but it would leave ACC-002 unsatisfiable — with no fallback value, "no crash, no empty string" cannot hold. The fallback triggers only when `importlib.metadata.version(...)` raises `PackageNotFoundError` (the expected failure mode when distribution metadata is absent, e.g. in frozen/PyInstaller builds); any other exception propagates instead of being masked by a possibly-stale fallback. Note that release commits are constrained to `pyproject.toml` + `uv.lock` + `CHANGELOG.md`, so the `__version__` literal can drift between releases; this is acceptable for the fallback-only path, because the primary source stays authoritative on any normal install, and keeping the literal in sync is a release-process follow-up outside this feature. This mirrors `resources/version.py`, which already reads `importlib.metadata.version("biz-dfch-asdste100mcp")` for `asdste100://version`, keeping the handshake and the resource consistent.

### Task List

#### Phase 100: Implementation

- [ ] Task 100.100: Add the version-resolution helper in `server.py` (`importlib.metadata.version("biz-dfch-asdste100mcp")` first, falling back to `__version__` only on `PackageNotFoundError`) and populate the `MCPServer`'s `Implementation` version.
- [ ] Task 100.110: Add a test pinning the `initialize` response's `serverInfo.version`: assert it equals `importlib.metadata.version("biz-dfch-asdste100mcp")` and is non-empty — no version literal, so the test stays green across release bumps.
- [ ] Task 100.120: Add `__version__` to `__init__.py`, mirroring the `version` in `pyproject.toml`, so the fallback path has a concrete value.
- [ ] Task 100.130: Add the fallback test: patch `importlib.metadata.version` to raise `PackageNotFoundError` and assert the resolved version equals `__version__`, is non-empty, and the server constructs without crashing.

#### Phase 110: Verification

- [ ] Task 110.100: Run ruff format/check and the unittest suite on Python 3.11, 3.12, 3.13, 3.14.
- [ ] Task 110.110: Smoke-test a clean install: create a fresh venv (`uv venv /tmp/smoke-venv --python 3.12`), install the distribution into it (`uv pip install --python /tmp/smoke-venv/bin/python biz-dfch-asdste100mcp`), run a minimal stdio MCP client `initialize` handshake against the venv's `asdste100-mcp`, and confirm `serverInfo.version` is non-empty and equals the installed version; record the handshake output under Updates.
- [ ] Task 110.120: Confirm the Task 100.110 pin is non-vacuous (REQ-003): temporarily force the resolved version to an empty string (e.g. monkeypatch the resolution helper), run the test, and confirm it fails; restore the code afterwards.

## Progress

### Current Status

**As of 2026-12-29**: planned from GitHub issue #23; implementation not started.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-29T10:08:17.570Z - Plan refined after feat-refiner pass

Applied the refinement findings: resolved the undecided fallback branch (add `__version__` to `__init__.py`; Tasks 100.120, Scope, Design Notes), added the fallback test (Task 100.130, patching `importlib.metadata.version` to raise `PackageNotFoundError`), added a non-vacuity check for the version pin (Task 110.120), pinned the test against live metadata instead of a version literal (Task 100.110), defined the fallback trigger as `PackageNotFoundError` only (Design Notes), and made the clean-install smoke task executable (Task 110.110).

#### 2026-12-29T06:27:32.994Z - Created

Feature drafted from GitHub issue #23 (empty `serverInfo.version` in the MCP `initialize` response). Candidate fix recorded: populate the `MCPServer`'s `Implementation` version from `importlib.metadata.version("biz-dfch-asdste100mcp")`, with a package `__version__` fallback, plus a test pinning the initialize response's version field.

### Decisions Made

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-29T10:08:17.570Z - Fallback branch: add __version__ to __init__.py

The Design Notes left "add one or tolerate its absence" undecided; tolerating absence leaves no fallback value, which makes ACC-002 ("no crash, no empty string") unsatisfiable. Decision: add `__version__` to `__init__.py`, mirroring the `pyproject.toml` version. The literal can drift between releases (release commits touch only `pyproject.toml`, `uv.lock`, `CHANGELOG.md`); this is accepted for the fallback-only path — the primary source stays authoritative on any normal install — and keeping it in sync is a release-process follow-up outside this feature.

#### 2026-12-29T10:08:17.570Z - Fallback trigger: PackageNotFoundError only

The helper falls back to `__version__` only when `importlib.metadata.version(...)` raises `PackageNotFoundError` (the expected failure mode when distribution metadata is absent); any other exception propagates rather than being masked by a possibly-stale fallback value.

#### 2026-12-29T06:27:32.994Z - Version source: importlib.metadata with __version__ fallback

Resolve `serverInfo.version` from `importlib.metadata.version("biz-dfch-asdste100mcp")` — the same source `asdste100://version` already uses — with a package `__version__` fallback for environments where the distribution metadata is unavailable.

### Related PRs / Commits

- [Issue #23](https://github.com/dfch/biz.dfch.AsdSte100Mcp/issues/23): tracking issue for this feature.

### More Information

Observed in the v3.2.0 smoke test (clean PyPI install, Python 3.12, stdio client):

```text
initialize OK; server: asdste100-mcp   (version: "")
```

The `asdste100://version` resource reported `{"mcp":"3.2.0","vocab":"0.8.1","rules":"0.1.1","nlp":"0.1.0"}` correctly. Full report: https://github.com/dfch/biz.dfch.AsdSte100Mcp/issues/23.
