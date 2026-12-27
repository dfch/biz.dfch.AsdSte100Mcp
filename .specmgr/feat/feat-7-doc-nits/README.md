---
classification: null
created: '2026-12-27T13:00:23.468+01:00'
id: feat-7-doc-nits
status: planning
type: feat
updated: '2026-12-27T13:17:21.604+01:00'
version: 1.0.0
---

# Feature: Doc nits

## Plan

### Overview

Pre-existing documentation and CI nits surfaced during feat-4 (Python 3.14 default, PR #5) and are tracked in GitHub issue #7 ("docs nits"). None of them are blocking, and each can be fixed independently. This feature exists to collect and close those nits: an unclosed code fence in CONTRIBUTING.md and a duplicate CI trigger configuration. A third nit -- the CHANGELOG.md `[0.2.0]` Python 3.14 claim -- was dropped on 2026-12-27 after git history verified it accurate at release (see Updates).

### Requirements

- REQ-002: The `bash` code fence opened in the venv-setup block of CONTRIBUTING.md must be closed, so the rendered documentation does not show an unclosed code block.
- REQ-003: The workflow triggers in .github/workflows/ci.yml must be adjusted so a push to an open PR does not produce two concurrent "Lint and Test" runs -- either by limiting push runs to the integration branches (`dev`, `main`) or by adding a `concurrency` group whose key normalizes across both event types (a push run carries `refs/heads/<branch>`, a pull_request run carries `refs/pull/N/merge`, so a plain `github.ref` group cancels nothing).

### Acceptance Criteria

- [ ] ACC-002: CONTRIBUTING.md renders with all code fences balanced; the venv-setup block is closed.
- [ ] ACC-003: A push to an open PR no longer produces two concurrently effective "Lint and Test" runs -- exactly one run is triggered (push restriction) or the duplicate is cancelled (concurrency group) -- verified via the workflow configuration and observed on a real PR.

### Scope

#### Included

- The venv-setup code fence in CONTRIBUTING.md (the file ends inside an unclosed `bash` block).
- The trigger configuration of .github/workflows/ci.yml (`on: [push, pull_request]`).

#### Explicitly Out Of Scope

- Code, test, or behavior changes beyond the nits in scope.
- New features or documentation rewrites.
- Other pre-existing documentation issues not listed in GitHub issue #7.
- The CHANGELOG.md `[0.2.0]` Python 3.14 claim -- verified accurate at release (the `v0.2.0` tag's CI matrix includes 3.14); nit 1 was dropped from scope on 2026-12-27.

### Dependencies

#### Depends On

- FEAT feat-4-make-v3-14-the-default-python-version-of-this-repo (done): the nits surfaced during its implementation (PR #5).

#### Blocks

- None.

### Design Notes

One fix choice remains open:

- ci.yml: limit push runs to the integration branches (`dev`, `main` -- the repo's branch strategy) or add a `concurrency` group. Exact savings differ: push restriction halves runs (one instead of two); a concurrency group saves a variable amount (cancelled runs consume partial minutes, and a group key that does not normalize across `refs/heads/<branch>` (push) and `refs/pull/N/merge` (pull_request) cancels nothing).

The CHANGELOG.md nit was dropped on 2026-12-27: git history verified the `[0.2.0]` claim accurate at release (55afbea added the line and the 3.14 matrix entry together; tag `v0.2.0` contains that commit; fa08285 removed 3.14 the next day; PR #5 re-added it on 2026-12-27), so there is nothing to fix. REQ-001, ACC-001, and Task 100.100 were removed; their numbers are left as gaps per the numbering convention.

### Task List

#### Phase 100: Fix nits

- [x] Task 100.110: Close the unclosed `bash` code fence in the CONTRIBUTING.md venv-setup block.
- [x] Task 100.120: Adjust the .github/workflows/ci.yml triggers (push runs restricted to `dev`/`main`, or a `concurrency` group whose key normalizes across push and pull_request refs) to remove duplicate "Lint and Test" runs on open PRs.

#### Phase 110: Close-out

- [ ] Task 110.100: Verify the acceptance criteria, tick them off, record a Progress update, close GitHub issue #7, and move the feature status out of `planning`.

## Progress

### Current Status

**As of 2026-12-27**: Phase 100 (fix nits) complete -- both nits fixed (CONTRIBUTING.md fence closed; ci.yml push triggers restricted to `dev`/`main` plus a normalized `concurrency` group); all phase gates green. Phase 110 (close-out) pending.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27 12:20:27.459Z - Phase 100 complete: both nits fixed

Task 100.110: closed the unclosed `bash` fence in CONTRIBUTING.md -- the closing ``` is now the file's final line (fence-marker count is even: 2). Task 100.120: applied BOTH remedies to .github/workflows/ci.yml per the binding user decision -- (1) push runs restricted to the integration branches (`on: push: branches: [dev, main]`, with the unfiltered `pull_request:` trigger kept), and (2) a workflow-level `concurrency` group `${{ github.workflow }}-${{ github.head_ref || github.ref_name }}` with `cancel-in-progress: true`, whose key normalizes across push (`refs/heads/<branch>`) and pull_request (`refs/pull/N/merge`) refs as REQ-003 requires. The jobs block is untouched (single `build` job, 8 steps). Gate evidence: `grep -c '^```' CONTRIBUTING.md` = 2 with the tail inspected (bash block closed); ci.yml parsed with `uv run --frozen --with pyyaml` (pyyaml absent from the frozen env) -- both triggers, the concurrency key, and the jobs structure verified by assertions; `uv run --frozen ruff format --check` (96 files already formatted), `uv run --frozen ruff check` (All checks passed), `uv run --frozen python -m unittest discover -v -s tests -t . -p "test_*.py"` (Ran 128 tests, OK); pylint advisory 9.73/10, no regression vs. previous run. The multi-version matrix (3.11--3.14) was not run locally -- CI covers it.

#### 2026-12-27 12:17:15.895Z - Nit 1 dropped; scope reduced to two nits

Git history verified that the CHANGELOG.md `[0.2.0]` claim was accurate at release (55afbea added the line and the 3.14 CI-matrix entry together; tag `v0.2.0` contains that commit; fa08285 removed 3.14 the next day; PR #5 re-added it on 2026-12-27), so there is nothing to fix. Per user decision, nit 1 was dropped: REQ-001, ACC-001, and Task 100.100 removed (numbers left as gaps per the numbering convention), the CHANGELOG claim moved to Explicitly Out Of Scope, and the feature now tracks the CONTRIBUTING.md fence and the ci.yml trigger configuration.

#### 2026-12-27 12:05:46.526Z - Refinement: nit 1 premise corrected, plan hardened

A refine-feature pass plus an independent git-history check found that nit 1's premise (from the original issue #7 body) was false: commit 55afbea (2026-08-01) added the `[0.2.0]` CHANGELOG line and Python 3.14 to the CI matrix together, and the `v0.2.0` tag contains that commit with matrix `["3.11", "3.12", "3.13", "3.14"]` -- the claim was accurate at release. 3.14 was removed the next day by fa08285 (2026-08-02, breaking) and re-added only in PR #5 (2026-12-27). REQ-001/ACC-001/Task 100.100 were reframed accordingly: the released claim is never removed; annotating the timeline is optional. Also applied from the refinement: a close-out phase (110), the requirement that a concurrency group key normalize across push/pull_request refs, the named integration branches (`dev`, `main`), ACC-003 reworded to fit both remedies, and a machine-readable FEAT reference for the feat-4 dependency.

#### 2026-12-27 12:01:04.612Z - Issue body trimmed to a brief pointer

GitHub issue #7 was reduced to a brief description that points to this plan. The full details (the three nits, the proposed remedies, requirements, acceptance criteria, scope, and tasks) live in this plan only; this plan is the source of truth.

#### 2026-12-27 11:58:40.210Z - Created

Feature drafted from GitHub issue #7 ("docs nits", https://github.com/dfch/biz.dfch.AsdSte100Mcp/issues/7). The three nits were verified against the repository on 2026-12-27: CHANGELOG.md line 186 (the 0.2.0 section claims 3.14 CI coverage), CONTRIBUTING.md (the file ends at line 57 inside an unclosed `bash` fence), and .github/workflows/ci.yml line 3 (`on: [push, pull_request]`).

### Decisions Made

#### 2026-12-27 12:20:27.459Z - Task 100.120: apply both remedies to the ci.yml triggers

The user chose BOTH remedies for REQ-003 instead of picking one: push runs are restricted to the integration branches (`dev`, `main`) AND a workflow-level `concurrency` group with a normalized key is added. Rationale: the push restriction halves the runs on open PRs (one instead of two); the concurrency group additionally cancels a stale run when a newer push or PR update lands, and its key (`github.head_ref || github.ref_name`) normalizes across `refs/heads/<branch>` (push) and `refs/pull/N/merge` (pull_request) -- a plain `github.ref` key would not collide across the two event types and would cancel nothing.

### Related PRs / Commits

- [Issue #7](https://github.com/dfch/biz.dfch.AsdSte100Mcp/issues/7): tracking issue for these nits.
- [PR #5](https://github.com/dfch/biz.dfch.AsdSte100Mcp/pull/5): the feat-4 change during which the nits surfaced (2026-12-27).
- c9b8851: initial feat-7-doc-nits plan commit (branch `feat-7-doc-nits`).

### More Information

GitHub issue #7 (https://github.com/dfch/biz.dfch.AsdSte100Mcp/issues/7) is the tracking issue; its body carries only a brief description pointing to this plan. This plan is the source of truth for the nits in scope (two, after nit 1 was dropped as a verified non-issue), their requirements, acceptance criteria, scope, and tasks. Each nit can be fixed independently.
