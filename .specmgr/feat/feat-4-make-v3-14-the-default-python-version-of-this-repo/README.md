---
classification: null
created: '2026-12-27T10:46:35.755+01:00'
id: feat-4-make-v3-14-the-default-python-version-of-this-repo
status: planning
type: feat
updated: '2026-12-27T10:46:35.755+01:00'
version: 1.0.0
---

# Feature: Make v3.14 the default Python version of this repo

## Plan

### Overview

Make Python 3.14 the default Python version of this repository. Today local development defaults to 3.13 via `.python-version`, `requires-python` is `>=3.11`, and CI tests 3.11-3.13. This feature moves the default to 3.14 while keeping the uv-based reproducible workflow (`uv run --frozen`, tracked `uv.lock`) intact.

### Requirements

- REQ-001: `.python-version` pins 3.14.
- REQ-002: The CI test matrix includes Python 3.14.
- REQ-003: `pyproject.toml` version metadata and the docs (AGENTS.md, README) state the supported/default version policy correctly.
- REQ-004: `uv sync --frozen` and `uv run --frozen` resolve and run on 3.14 (lock-file compatibility).

### Acceptance Criteria

- [ ] ACC-001: On a clean checkout, `uv run --frozen python --version` reports 3.14.x.
- [ ] ACC-002: CI is green with 3.14 in the matrix.
- [ ] ACC-003: ruff format/check and the unittest suite pass on every matrix version, including 3.14.
- [ ] ACC-004: AGENTS.md and README name 3.14 as the default.
- [ ] ACC-005: `pyproject.toml` version metadata (`requires-python`, classifiers) matches the documented support policy.

### Scope

#### Included

- The `.python-version` pin for the default Python version.
- The CI test matrix in `.github/workflows/ci.yml`.
- `pyproject.toml` version metadata (`requires-python`, classifiers).
- AGENTS.md and README wording.
- A `uv.lock` refresh if 3.14 requires it.

#### Explicitly Out Of Scope

- Changing the package manager (uv stays).
- Unrelated tool defaults.
- Dropping support for older Python versions (`requires-python` stays `>=3.11`).

### Design Notes

Keep `requires-python = ">=3.11"` so existing 3.11-3.13 consumers keep working; 3.14 becomes the dev default and a CI matrix member only. `uv.lock` must stay resolvable across the matrix; refresh it with `uv sync` on 3.14 if needed.

### Task List

#### Phase 100: Bump the default

- [ ] Task 100.100: Update `.python-version` to 3.14.
- [ ] Task 100.110: Update `pyproject.toml` version metadata per policy (keep `requires-python = ">=3.11"`).
- [ ] Task 100.120: Refresh and verify `uv.lock` on 3.14 (`uv sync --frozen --python 3.14 --all-extras`).

#### Phase 110: CI and gates

- [ ] Task 110.100: Add 3.14 to the CI test matrix in `.github/workflows/ci.yml`.
- [ ] Task 110.110: Run ruff format/check, pylint (advisory), and the unittest suite on every matrix version.

#### Phase 120: Docs and close-out

- [ ] Task 120.100: Update AGENTS.md and README to name 3.14 as the default.
- [ ] Task 120.110: Verify the acceptance criteria and link/close GitHub issue #4.

## Progress

### Current Status

**As of 2026-12-27**: Planning - drafted from GitHub issue #4; no implementation started.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27 09:46:29.235Z - Created

Feature drafted from GitHub issue #4 ("Make v3.14 the default Python version of this repo"). All mandatory and selected optional sections were confirmed with the maintainer during drafting. Status: planning.

### Decisions Made

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27 09:46:29.235Z - Keep the Python >=3.11 support floor

`requires-python` stays `>=3.11`; Python 3.14 becomes the dev default and a CI matrix member, not a new supported floor. Rationale: existing 3.11-3.13 consumers keep working. Decided during drafting.

### Related PRs / Commits

- [Issue #4](https://github.com/dfch/biz.dfch.AsdSte100Mcp/issues/4): tracking issue for this feature.
