---
classification: null
created: '2026-12-27T13:00:23.468+01:00'
id: feat-7-doc-nits
status: planning
type: feat
updated: '2026-12-27T13:06:20.528+01:00'
version: 1.0.0
---

# Feature: Doc nits

## Plan

### Overview

Pre-existing documentation and CI nits surfaced during feat-4 (Python 3.14 default, PR #5) and are tracked in GitHub issue #7 ("docs nits"). None of them are blocking, and each can be fixed independently. This feature exists to collect and close those nits: a CHANGELOG claim that a git-history check shows was accurate at release and needs at most a clarifying annotation, an unclosed code fence in CONTRIBUTING.md, and a duplicate CI trigger configuration.

### Requirements

- REQ-001: The CHANGELOG.md `[0.2.0]` claim that Python 3.14 was supported and CI-tested must not be removed or contradicted -- it was accurate at release (the `v0.2.0` tag's CI matrix is `["3.11", "3.12", "3.13", "3.14"]`, added in 55afbea on 2026-08-01); the only permitted change is an annotation recording that 3.14 was removed the next day (fa08285, 2026-08-02) and re-added in PR #5 (2026-12-27).
- REQ-002: The `bash` code fence opened in the venv-setup block of CONTRIBUTING.md must be closed, so the rendered documentation does not show an unclosed code block.
- REQ-003: The workflow triggers in .github/workflows/ci.yml must be adjusted so a push to an open PR does not produce two concurrent "Lint and Test" runs -- either by limiting push runs to the integration branches (`dev`, `main`) or by adding a `concurrency` group whose key normalizes across both event types (a push run carries `refs/heads/<branch>`, a pull_request run carries `refs/pull/N/merge`, so a plain `github.ref` group cancels nothing).

### Acceptance Criteria

- [ ] ACC-001: CHANGELOG.md `[0.2.0]` still carries the 3.14 claim, or carries it with a timeline annotation (added in 55afbea at `v0.2.0`; removed in fa08285 on 2026-08-02; re-added in PR #5 on 2026-12-27); no edit removes or contradicts the released claim.
- [ ] ACC-002: CONTRIBUTING.md renders with all code fences balanced; the venv-setup block is closed.
- [ ] ACC-003: A push to an open PR no longer produces two concurrently effective "Lint and Test" runs -- exactly one run is triggered (push restriction) or the duplicate is cancelled (concurrency group) -- verified via the workflow configuration and observed on a real PR.

### Scope

#### Included

- The `[0.2.0]` section of CHANGELOG.md (the Python 3.14 CI claim at line 186).
- The venv-setup code fence in CONTRIBUTING.md (the file ends inside an unclosed `bash` block).
- The trigger configuration of .github/workflows/ci.yml (`on: [push, pull_request]`).

#### Explicitly Out Of Scope

- Code, test, or behavior changes beyond the three nits.
- New features or documentation rewrites.
- Other pre-existing documentation issues not listed in GitHub issue #7.

### Dependencies

#### Depends On

- FEAT feat-4-make-v3-14-the-default-python-version-of-this-repo (done): the nits surfaced during its implementation (PR #5).

#### Blocks

- None.

### Design Notes

Two fix choices are deliberately left open:

- CHANGELOG.md: keep the verified-accurate `[0.2.0]` line and optionally annotate the timeline (3.14 added in 55afbea at `v0.2.0`; removed in fa08285 on 2026-08-02; re-added in PR #5 on 2026-12-27) or leave it unchanged. Removing the claim is not an option -- it would falsify the released changelog.
- ci.yml: limit push runs to the integration branches (`dev`, `main` -- the repo's branch strategy) or add a `concurrency` group. Exact savings differ: push restriction halves runs (one instead of two); a concurrency group saves a variable amount (cancelled runs consume partial minutes, and a group key that does not normalize across `refs/heads/<branch>` (push) and `refs/pull/N/merge` (pull_request) cancels nothing).

### Task List

#### Phase 100: Fix nits

- [ ] Task 100.100: Annotate the CHANGELOG.md `[0.2.0]` 3.14 claim with the verified timeline (added in 55afbea at `v0.2.0`; removed in fa08285 on 2026-08-02; re-added in PR #5 on 2026-12-27), or record the decision to leave it unchanged.
- [ ] Task 100.110: Close the unclosed `bash` code fence in the CONTRIBUTING.md venv-setup block.
- [ ] Task 100.120: Adjust the .github/workflows/ci.yml triggers (push runs restricted to `dev`/`main`, or a `concurrency` group whose key normalizes across push and pull_request refs) to remove duplicate "Lint and Test" runs on open PRs.

#### Phase 110: Close-out

- [ ] Task 110.100: Verify the acceptance criteria, tick them off, record a Progress update, close GitHub issue #7, and move the feature status out of `planning`.

## Progress

### Current Status

**As of 2026-12-27**: Planning -- the three nits from GitHub issue #7 are verified against the repository and git history (nit 1's premise was corrected during refinement); no fixes started yet.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27 12:05:46.526Z - Refinement: nit 1 premise corrected, plan hardened

A refine-feature pass plus an independent git-history check found that nit 1's premise (from the original issue #7 body) was false: commit 55afbea (2026-08-01) added the `[0.2.0]` CHANGELOG line and Python 3.14 to the CI matrix together, and the `v0.2.0` tag contains that commit with matrix `["3.11", "3.12", "3.13", "3.14"]` -- the claim was accurate at release. 3.14 was removed the next day by fa08285 (2026-08-02, breaking) and re-added only in PR #5 (2026-12-27). REQ-001/ACC-001/Task 100.100 were reframed accordingly: the released claim is never removed; annotating the timeline is optional. Also applied from the refinement: a close-out phase (110), the requirement that a concurrency group key normalize across push/pull_request refs, the named integration branches (`dev`, `main`), ACC-003 reworded to fit both remedies, and a machine-readable FEAT reference for the feat-4 dependency.

#### 2026-12-27 12:01:04.612Z - Issue body trimmed to a brief pointer

GitHub issue #7 was reduced to a brief description that points to this plan. The full details (the three nits, the proposed remedies, requirements, acceptance criteria, scope, and tasks) live in this plan only; this plan is the source of truth.

#### 2026-12-27 11:58:40.210Z - Created

Feature drafted from GitHub issue #7 ("docs nits", https://github.com/dfch/biz.dfch.AsdSte100Mcp/issues/7). The three nits were verified against the repository on 2026-12-27: CHANGELOG.md line 186 (the 0.2.0 section claims 3.14 CI coverage), CONTRIBUTING.md (the file ends at line 57 inside an unclosed `bash` fence), and .github/workflows/ci.yml line 3 (`on: [push, pull_request]`).

### Related PRs / Commits

- [Issue #7](https://github.com/dfch/biz.dfch.AsdSte100Mcp/issues/7): tracking issue for these nits.
- [PR #5](https://github.com/dfch/biz.dfch.AsdSte100Mcp/pull/5): the feat-4 change that re-added Python 3.14 to CI (2026-12-27; context for nit 1).

### More Information

GitHub issue #7 (https://github.com/dfch/biz.dfch.AsdSte100Mcp/issues/7) is the tracking issue; its body carries only a brief description pointing to this plan. This plan is the source of truth for the three nits, their requirements, acceptance criteria, scope, and tasks. Each nit can be fixed independently.
