---
classification: null
created: '2026-12-27T10:46:35.755+01:00'
id: feat-4-make-v3-14-the-default-python-version-of-this-repo
status: done
type: feat
updated: '2026-12-27T12:54:26.926+01:00'
version: 1.0.0
---

# Feature: Make v3.14 the default Python version of this repo

## Plan

### Overview

Make Python 3.14 the default Python version of this repository. Today local development defaults to 3.13 via `.python-version`, `requires-python` is `>=3.11`, and CI tests 3.11-3.13. This feature moves the default to 3.14 while keeping the uv-based reproducible workflow (`uv run --frozen`, tracked `uv.lock`) intact.

### Requirements

- REQ-001: `.python-version` pins 3.14.
- REQ-002: The CI test matrix includes Python 3.14.
- REQ-003: The trove classifiers in `pyproject.toml` include `Programming Language :: Python :: 3.14`, while `requires-python` stays `>=3.11`.
- REQ-004: `uv sync --frozen` and `uv run --frozen` resolve and run on 3.14 (lock-file compatibility).
- REQ-005: The docs (AGENTS.md, README) name 3.14 as the default Python version wherever the version policy, the matrix lists, or the badge appear.

### Acceptance Criteria

- [x] ACC-001: On a clean checkout, `uv run --frozen python --version` reports 3.14.x.
- [x] ACC-002: CI is green with 3.14 in the matrix; its install step (`uv sync --frozen --python 3.14 --all-extras`) covers the `uv sync` half of REQ-004.
- [x] ACC-003: ruff format/check and the unittest suite pass on every matrix version, including 3.14.
- [x] ACC-004: AGENTS.md (version-policy line, gate line, CI bullet, multi-version command, pre-approval line) and README (default-version mention, version badge/matrix list) name 3.14 as the default and include it in the supported matrix.
- [x] ACC-005: `pyproject.toml` trove classifiers include `Programming Language :: Python :: 3.14` and `requires-python` stays `>=3.11`.

### Scope

#### Included

- The `.python-version` pin for the default Python version.
- The CI test matrix in `.github/workflows/ci.yml`.
- The `python-version` pins in all three Python-pinned build jobs of `.github/workflows/publish.yml` (publish-to-testpypi, publish-to-pypi, create-github-release; 3.11 to 3.14).
- The `pyproject.toml` trove classifiers (`requires-python` unchanged).
- AGENTS.md and README wording, including matrix lists and the badge.
- The CHANGELOG.md `[Unreleased]` entry.
- A `uv.lock` refresh only if 3.14 verification fails.

#### Explicitly Out Of Scope

- Changing the package manager (uv stays).
- Unrelated tool defaults.
- Dropping support for older Python versions (`requires-python` stays `>=3.11`).

### Design Notes

Keep `requires-python = ">=3.11"` so existing 3.11-3.13 consumers keep working; 3.14 becomes the dev default and a CI matrix member only. The tracked `uv.lock` already declares `requires-python = ">=3.11"` and carries `python_full_version >= '3.14'` resolution markers, so a refresh is expected to be unnecessary: Task 100.120 verifies first and runs `uv lock` only if verification fails.

### Task List

#### Phase 100: Bump the default

- [x] Task 100.100: Update `.python-version` to 3.14.
- [x] Task 100.110: Add the `Programming Language :: Python :: 3.14` trove classifier to `pyproject.toml`; keep `requires-python = ">=3.11"`.
- [x] Task 100.120: Verify `uv sync --frozen --python 3.14 --all-extras` and `uv run --frozen python --version` on 3.14; run `uv lock` only if verification fails.

#### Phase 110: CI and gates

- [x] Task 110.100: Add 3.14 to the CI test matrix in `.github/workflows/ci.yml`.
- [x] Task 110.110: Run ruff format/check, pylint (advisory), and the unittest suite locally on every matrix version (3.11, 3.12, 3.13, 3.14) before approval; CI already runs these gates per matrix entry.
- [x] Task 110.120: Update the `python-version` pin in all three Python-pinned build jobs of `.github/workflows/publish.yml` (publish-to-testpypi, publish-to-pypi, create-github-release) from 3.11 to 3.14.

#### Phase 120: Docs and close-out

- [x] Task 120.100: Update AGENTS.md (version-policy line, gate line, CI bullet, multi-version command, pre-approval line) and README (default-version mention, version badge/matrix list) to name 3.14 as the default and include it in the supported matrix.
- [x] Task 120.110: Verify the acceptance criteria and link/close GitHub issue #4.
- [x] Task 120.120: Add a CHANGELOG.md `[Unreleased]` entry recording the 3.14 dev default and the extended CI matrix.

## Progress

### Current Status

**As of 2026-12-27**: Done - PR #5 merged into dev (d49c680). All acceptance criteria (ACC-001..ACC-005) verified and ticked; GitHub issue #4 closed in Phase 120. Feature closed.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27 11:54:13.923Z - PR #5 merged; feature closed

- PR #5 merged into dev (d49c680); the branch was CI-green and mergeable-clean before the merge.
- Feature status set to done. All acceptance criteria verified and ticked (ACC-002 via the PR #5 CI runs); GitHub issue #4 was closed in Phase 120.
- PR #5 link added under Related PRs / Commits.

#### 2026-12-27 10:54:32.242Z - CI green on PR #5; acceptance-criteria record refreshed

- PR #5 CI runs (push and pull_request) completed successfully: `build (3.11)`, `build (3.12)`, `build (3.13)`, `build (3.14)` all pass; ACC-002 verified (CI green with 3.14 in the matrix; the per-entry install step `uv sync --frozen --python 3.14 --all-extras` succeeded).
- Ticked ACC-001 through ACC-005; Phase 120's "ACC-002 pending" record is closed.
- Aligned plan text with the recorded publish.yml decision (second-review finding D4): Scope Included and Task 110.120 now name all three Python-pinned build jobs instead of "both build jobs"; the decision itself is unchanged (see Decisions Made).
- Maintainer-approved follow-up in progress: CONTRIBUTING.md contributor prerequisites move from 3.13 to 3.14 (separate commit); second-review finding D2 (stale CI-matrix claim in a docs/txt design note) declined by the maintainer.

#### 2026-12-27 10:38:05.409Z - Phase 120: Docs and close-out

- Task 120.100: updated AGENTS.md at all five version-policy locations - Project Shape Python bullet (now "3.11-3.14 tested in CI; local dev defaults to 3.14 via `.python-version`"), Common Tasks gate bullet (3.11/3.12/3.13/3.14), Testing CI bullet (Python 3.11, 3.12, 3.13, 3.14), multi-version `--python` note (3.11/3.12/3.13/3.14), Important Gotchas pre-approval bullet (3.11, 3.12, 3.13, 3.14) - and README.md (version badge now `python-3.11 | 3.12 | 3.13 | 3.14`; added a default-version note to the Development section: "Local development uses Python 3.14 by default (pinned via `.python-version`); `requires-python` remains `>=3.11`"). Grep confirmed no stale 3.13-as-default or 3.11/3.12/3.13-only matrix phrasings remain in either file; supported-floor 3.13 mentions kept where they denote matrix membership (ACC-004).
- Task 120.110: acceptance-criteria verification - ACC-001: `uv run --frozen python --version` reports Python 3.14.11. ACC-003: default-version gate re-run green (ruff format --check: 86 files already formatted; ruff check: All checks passed!; unittest: Ran 97 tests, OK on 3.14.11); the Phase 110 per-version results (3.11.15/3.12.13/3.13.13/3.14.11, all OK) remain valid because `git diff` since 3ac89cd shows only Markdown changes. ACC-004: the doc edits above. ACC-005: `Programming Language :: Python :: 3.14` classifier present (pyproject.toml:53) and `requires-python = ">=3.11"` unchanged (pyproject.toml:10). ACC-002: NOT locally verifiable - recorded as pending the PR's CI run. GitHub issue #4 was already linked in Related PRs / Commits; closed it via `gh issue close 4` (2026-12-27T10:37:59Z) with a comment naming the implementation branch `feat-4-make-v3-14-the-default-python-version-of-this-repo` and noting the PR follows. No merge performed.
- Task 120.120: added a `### Changed` bullet under CHANGELOG.md `## [Unreleased]` (Keep a Changelog style matching the file's existing sections) recording that the default development Python is now 3.14 (`.python-version`) and the CI test matrix now covers Python 3.11, 3.12, 3.13, and 3.14, with `requires-python` staying `>=3.11`. No new dated release section created.

#### 2026-12-27 10:35:12.426Z - Phase 110: CI and gates

- Task 110.100: added `"3.14"` to the CI test matrix in `.github/workflows/ci.yml`; the matrix line now reads `python-version: ["3.11", "3.12", "3.13", "3.14"]` (existing quoting style kept). YAML parse verified.
- Task 110.110: per-version local gates, each mirroring a CI matrix entry (`uv sync --frozen --python <v> --all-extras` first, then the gate commands):
  - 3.11.15: `ruff format --check` (86 files already formatted), `ruff check` (All checks passed!), unittest (Ran 97 tests, OK).
  - 3.12.13: `ruff format --check` (86 files already formatted), `ruff check` (All checks passed!), unittest (Ran 97 tests, OK).
  - 3.13.13: `ruff format --check` (86 files already formatted), `ruff check` (All checks passed!), unittest (Ran 97 tests, OK).
  - 3.14.11: `ruff format --check` (86 files already formatted), `ruff check` (All checks passed!), unittest (Ran 97 tests, OK).
- pylint advisory (`uv run --frozen pylint $(git ls-files '*.py')`, pylint 4.0.6 on Python 3.14.11): rated 9.64/10, exit code 28 - pre-existing style/refactor findings only (long lines in `server.py` docstrings, the intentional side-effect import, duplicate-code, cyclic-import). No findings attributable to this phase (YAML-only changes). Advisory only; CI runs pylint with `|| true`.
- Task 110.120: moved the python pins in `.github/workflows/publish.yml` from 3.11 to 3.14. Scope clarification (orchestrator decision, see Decisions Made): the plan said "both build jobs", but the file has three jobs with a 3.11 pin - publish-to-testpypi, publish-to-pypi, and create-github-release (all three run `uv build`); all three moved, in both pin locations (the setup-python `python-version` key and the `uv sync --frozen --all-extras --python` flag). The publish-to-mcp-registry job has no python pin. Both workflow files verified by PyYAML parse (`uvx --with pyyaml`; PyYAML is not part of the frozen project environment).

#### 2026-12-27 10:09:47.542Z - Phase 100: Bump the default

- Task 100.100: `.python-version` updated from 3.13 to 3.14.
- Task 100.110: added the `Programming Language :: Python :: 3.14` trove classifier to `pyproject.toml`; `requires-python` remains `>=3.11` (ACC-005 half satisfied).
- Task 100.120: verify-first passed - `uv sync --frozen --python 3.14 --all-extras` succeeded on CPython 3.14.11 (83 packages installed) and `uv run --frozen python --version` reports `Python 3.14.11` (ACC-001 evidence); no `uv.lock` refresh was needed.
- Gate evidence: `ruff format --check` (86 files already formatted), `ruff check` (All checks passed!), and unittest (Ran 97 tests, OK) all pass on 3.14.

#### 2026-12-27 10:04:34.468Z - Revised after feat-refiner review

- Split REQ-003 into REQ-003 (trove classifiers) and REQ-005 (docs) for a 1:1 REQ-to-ACC mapping.
- Made Task 100.110 concrete (named classifier addition) and Task 100.120 verify-first (`uv sync --frozen` cannot refresh `uv.lock`; `uv lock` only on failure).
- Expanded Task 120.100 to cover every AGENTS.md version-policy location and the README badge/matrix list.
- Added Task 110.120 (publish.yml build pins 3.11 to 3.14) and Task 120.120 (CHANGELOG `[Unreleased]` entry).
- Clarified Task 110.110 as the local per-version gate runs.
- Recorded the expected lock outcome in Design Notes.

#### 2026-12-27 09:46:29.235Z - Created

Feature drafted from GitHub issue #4 ("Make v3.14 the default Python version of this repo"). All mandatory and selected optional sections were confirmed with the maintainer during drafting. Status: planning.

### Decisions Made

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27 10:35:12.426Z - publish.yml pin scope: all three pinned jobs move to 3.14

Task 110.120 said "both build jobs", but `.github/workflows/publish.yml` has three jobs with a python-version 3.11 pin: publish-to-testpypi, publish-to-pypi, and create-github-release (all three run `uv build`; publish-to-mcp-registry has no pin). Orchestrator decision during Phase 110: move all three jobs to 3.14, in both pin locations (the setup-python `python-version` key and the `uv sync --python` flag), so the GitHub Release artifacts are built with the same Python as the PyPI/TestPyPI artifacts.

#### 2026-12-27 10:04:34.468Z - Refinement scope decisions

- CHANGELOG.md: add an `[Unreleased]` entry (in scope, Task 120.120).
- `.github/workflows/publish.yml`: move the `python-version` pin in both build jobs from 3.11 to 3.14 (Task 110.120).
- Split REQ-003 into REQ-003 (trove classifiers) and REQ-005 (docs).

Decided with the maintainer after the feat-refiner review.

#### 2026-12-27 09:46:29.235Z - Keep the Python >=3.11 support floor

`requires-python` stays `>=3.11`; Python 3.14 becomes the dev default and a CI matrix member, not a new supported floor. Rationale: existing 3.11-3.13 consumers keep working. Decided during drafting.

### Related PRs / Commits

- [Issue #4](https://github.com/dfch/biz.dfch.AsdSte100Mcp/issues/4): tracking issue for this feature.
- [PR #5](https://github.com/dfch/biz.dfch.AsdSte100Mcp/pull/5): implementation PR for this feature; merged into dev (d49c680).
