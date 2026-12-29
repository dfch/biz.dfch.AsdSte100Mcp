---
classification: null
created: '2026-12-29T07:27:33.279+01:00'
id: feat-23-empty-version-response
status: done
type: feat
updated: '2026-12-29T22:01:58.000+01:00'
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

- [x] ACC-001: A stdio client's `initialize` call returns a non-empty `serverInfo.version` equal to the installed distribution version.
- [x] ACC-002: With distribution metadata unavailable, the `__version__` fallback is used (no crash, no empty string).
- [x] ACC-003: A test pinning the initialize response's version field passes on all supported Python versions (3.11, 3.12, 3.13, 3.14).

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

- [x] Task 100.100: Add the version-resolution helper in `server.py` (`importlib.metadata.version("biz-dfch-asdste100mcp")` first, falling back to `__version__` only on `PackageNotFoundError`) and populate the `MCPServer`'s `Implementation` version.
- [x] Task 100.110: Add a test pinning the `initialize` response's `serverInfo.version`: assert it equals `importlib.metadata.version("biz-dfch-asdste100mcp")` and is non-empty — no version literal, so the test stays green across release bumps.
- [x] Task 100.120: Add `__version__` to `__init__.py`, mirroring the `version` in `pyproject.toml`, so the fallback path has a concrete value.
- [x] Task 100.130: Add the fallback test: patch `importlib.metadata.version` to raise `PackageNotFoundError` and assert the resolved version equals `__version__`, is non-empty, and the server constructs without crashing.

#### Phase 110: Verification

- [x] Task 110.100: Run ruff format/check and the unittest suite on Python 3.11, 3.12, 3.13, 3.14.
- [x] Task 110.110: Smoke-test a clean install: create a fresh venv (`uv venv /tmp/smoke-venv --python 3.12`), install the distribution into it (`uv pip install --python /tmp/smoke-venv/bin/python biz-dfch-asdste100mcp`), run a minimal stdio MCP client `initialize` handshake against the venv's `asdste100-mcp`, and confirm `serverInfo.version` is non-empty and equals the installed version; record the handshake output under Updates.
- [x] Task 110.120: Confirm the Task 100.110 pin is non-vacuous (REQ-003): temporarily force the resolved version to an empty string (e.g. monkeypatch the resolution helper), run the test, and confirm it fails; restore the code afterwards.

## Progress

### Current Status

**As of 2026-12-29**: Phase 110 (verification) complete — ruff format/check green; unittest suite green (303 tests) on Python 3.11, 3.12, 3.13, and 3.14; clean-install smoke test passed against a fresh Python 3.12 venv with the local working-tree distribution (`serverInfo.version` = `3.2.0`, non-empty, equals the installed version); the Task 100.110 pin confirmed non-vacuous (fails when the version is forced empty). Feature ready for review; status set to `review`. Post-review follow-up complete (2026-12-29): CHANGELOG.md gained the `### Fixed` entry under `[Unreleased]` (issue #23), and `tests/test_server.py` was hardened per the review — metadata-precedence test with a distinct sentinel (verified non-vacuous), sentinel-based `PackageNotFoundError` fallback assertion, and a new exception-propagation test; gates re-run green on the 305-test tree — full unittest discovery OK on every supported Python (3.11.15, 3.12.13, 3.13.13, 3.14.11) and an independent in-memory non-vacuity check confirmed the precedence pin fails with `FALLBACK-SENTINEL != 3.2.0` when the metadata lookup is bypassed (no source modified); no production code changed. **Feature is Done:** PR #24 merged into dev at 2026-12-29T20:51:49Z (merge commit `66986796fc93b4275140c54da26a46f50fe885c7`); issue #23 closed automatically at 2026-12-29T20:51:50Z; ACC-001, ACC-002, and ACC-003 were verified before merge and independently reviewed; the review verdict was approve with no blocking defects; and the in-scope review follow-ups landed before merge. Status is `done`.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-29T21:01:58.000Z - Feature closeout

Closed feat-23-empty-version-response and set its status to `done`.

- PR #24 merged into dev at 2026-12-29T20:51:49Z.
- Merge commit: `66986796fc93b4275140c54da26a46f50fe885c7`.
- Issue #23 closed automatically at 2026-12-29T20:51:50Z.
- Final implementation head: `d2407976ed6ee3d6bb3cf70d8067358920bdeb33`.
- Review verdict: approve; no blocking defects.
- Post-review follow-up commit `d240797` added the changelog entry and test hardening before merge.
- Feature closed and status set to `done`.

#### 2026-12-29T20:33:28.000Z - Post-review follow-up: changelog entry and test hardening

Addressed the in-scope gaps from the PR #24 review (verdict: no blocking implementation defects). No production code changes — `server.py` and `__init__.py` untouched.

- **CHANGELOG.md**: added a `### Fixed` entry under `[Unreleased]` — the MCP `initialize` response now reports the installed `biz-dfch-asdste100mcp` distribution version in `serverInfo.version` instead of an empty value (issue #23), with the `__version__` fallback applying only when distribution metadata is unavailable. No new release section; released versions unchanged.
- **tests/test_server.py** (303 → 305 tests):
  - New `test_metadata_precedence_over_fallback_sentinel` (non-vacuous metadata precedence): patches `server.__version__` to the distinct sentinel `FALLBACK-SENTINEL`, leaves `importlib.metadata.version` live, and asserts `_resolve_version()` returns the live installed distribution version, not the sentinel. Verified non-vacuous: temporarily mutating `_resolve_version` to return `__version__` unconditionally made the test fail; source restored via `git checkout` and re-verified green.
  - Updated `test_falls_back_to_package_version_on_package_not_found`: now also patches `server.__version__` to `FALLBACK-SENTINEL` while `importlib.metadata.version` raises `PackageNotFoundError`, and asserts the resolved value equals the sentinel and is non-empty. The `PackageNotFoundError`-only fallback contract is unchanged.
  - New `test_non_package_not_found_exceptions_propagate`: patches `importlib.metadata.version` to raise `RuntimeError` and asserts the exception propagates from `_resolve_version()` instead of being replaced by the fallback (Design Notes contract).
  - Preserved: the initialize handshake pin with its live-metadata comparison (REQ-003) and the fallback construction test.
- **Gates** (default Python 3.14): `ruff format --check` → 112 files already formatted; `ruff check` → All checks passed; focused `tests.test_server` → 6 tests OK; full unittest suite → `Ran 305 tests in 52.312s — OK`.
- **Independent orchestrator re-run** (same 305-test tree): `ruff format --check` → 112 files already formatted; `ruff check` → All checks passed; full unittest discovery green on every supported Python — 3.11.15, 3.12.13, 3.13.13, and 3.14.11, each `Ran 305 tests — OK`; independent non-vacuity check replaced `server._resolve_version` in memory with an unconditional fallback return and confirmed `test_metadata_precedence_over_fallback_sentinel` fails with `FALLBACK-SENTINEL != 3.2.0`, as required — no source file modified.

#### 2026-12-29T11:14:00.000Z - Phase 110 verification complete

Verified Phase 100's implementation; no code changes (working tree restored to commit `9fe3903` after the non-vacuity check).

**Task 110.100 — ruff + multi-version gate (all green):**

- `uv run --frozen ruff format --check` → `112 files already formatted`
- `uv run --frozen ruff check` → `All checks passed!`
- `uv run --python 3.11 --frozen python -m unittest discover -v -s tests -t . -p "test_*.py"` → `Ran 303 tests in 53.273s — OK`
- `uv run --python 3.12 --frozen python -m unittest discover -v -s tests -t . -p "test_*.py"` → `Ran 303 tests in 50.990s — OK`
- `uv run --python 3.13 --frozen python -m unittest discover -v -s tests -t . -p "test_*.py"` → `Ran 303 tests in 49.241s — OK`
- `uv run --python 3.14 --frozen python -m unittest discover -v -s tests -t . -p "test_*.py"` → `Ran 303 tests in 51.086s — OK`

**Task 110.110 — clean-install smoke test (passed).** Per orchestrator clarification the LOCAL WORKING TREE distribution was installed (the feature is not published, so a PyPI install could not verify it); the rest of the clean-venv/handshake requirement is unchanged:

```text
rm -rf /tmp/smoke-venv
uv venv /tmp/smoke-venv --python 3.12        # CPython 3.12.13, genuinely fresh
uv pip install --python /tmp/smoke-venv/bin/python .   # local working tree → dist 3.2.0
```

Minimal stdio MCP client (`mcp.client.Client` over `StdioServerParameters(command="/tmp/smoke-venv/bin/asdste100-mcp")`, mcp 2.4.1) `initialize` handshake output:

```text
initialize OK; server: asdste100-mcp   (version: '3.2.0')
installed distribution version (client side): 3.2.0
serverInfo.version non-empty and equals installed version: True
```

`serverInfo.version` is non-empty and equals the installed distribution version — the v3.2.0 regression (`version: ""`, issue #23) is fixed on a clean install.

**Task 110.120 — pin non-vacuity (confirmed, REQ-003).** Temporarily set `version=""` in the `MCPServer(...)` construction in `server.py` (Task 100.100 code path); the pin test then failed as required:

```text
FAIL: test_server_info_version_matches_installed_distribution (tests.test_server.TestInitializeServerInfo...)
AssertionError: '' != '3.2.0'
Ran 1 test in 0.180s — FAILED (failures=1)
```

Source restored via `git checkout -- src/biz/dfch/asdste100mcp/server.py`; `git status` clean, line 169 back to `version=_resolve_version()`, and `tests.test_server` re-run green (4 tests, OK). No temporary regression remains.

#### 2026-12-29T10:28:41.000Z - Phase 100 implementation complete

Implemented Phase 100: added the `_resolve_version()` helper to `server.py` (`importlib.metadata.version("biz-dfch-asdste100mcp")` first, `__version__` fallback on `PackageNotFoundError` only, any other exception propagates) and populated the `MCPServer`'s `Implementation` version (Task 100.100); added `tests/test_server.py` with the initialize-response pin — an in-memory legacy `Client` handshake asserting `serverInfo.version` equals live `importlib.metadata.version(...)` and is non-empty, no version literal (Task 100.110) — and the fallback tests patching `importlib.metadata.version` to raise `PackageNotFoundError` (helper resolves to `__version__`, non-empty; module-level `MCPServer` constructs via reload without crashing) (Task 100.130); added `__version__ = "3.2.0"` to `__init__.py` mirroring `pyproject.toml` (Task 100.120). Gate green on the default Python (3.14): `ruff format --check` (112 files), `ruff check`, full unittest suite (303 tests, OK). Pin sanity-checked non-vacuous: temporarily forcing `version=""` fails the pin test; code restored.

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

- [PR #24](https://github.com/dfch/biz.dfch.AsdSte100Mcp/pull/24): implementation PR, merged into dev with merge commit `6698679`.
- [Issue #23](https://github.com/dfch/biz.dfch.AsdSte100Mcp/issues/23): tracking issue for this feature.

### More Information

Observed in the v3.2.0 smoke test (clean PyPI install, Python 3.12, stdio client):

```text
initialize OK; server: asdste100-mcp   (version: "")
```

The `asdste100://version` resource reported `{"mcp":"3.2.0","vocab":"0.8.1","rules":"0.1.1","nlp":"0.1.0"}` correctly. Full report: https://github.com/dfch/biz.dfch.AsdSte100Mcp/issues/23.
