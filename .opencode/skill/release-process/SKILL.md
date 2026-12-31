---
name: release-process
description: >
  Release knowledge for biz-dfch-asdste100mcp: the release SOP, the staged
  scripts/release.sh, and the /release OpenCode command. Use whenever a task
  touches cutting, bumping, or publishing a release ("release 3.2.0", "cut a
  release", "bump the version", "ship it", "/release"), what a release stage
  or gate does or means (precheck, merge gate, publish-wait, release-notes),
  triaging a failed or stalled release run, or "how do I release this repo" —
  even when the user does not name the SOP or the script. This skill orients;
  the SOP (docs/sop/en/ae/) is the normative procedure and scripts/release.sh
  the mechanics — it never replaces either.
license: AGPL-3.0-or-later
compatibility: opencode claude-code cursor codex gemini-cli goose
metadata:
  version: 1.1.0
---

# Release Process — Orientation for biz-dfch-asdste100mcp

This skill orients you in the repository's release machinery. A release is an
irreversible public action — pushing the tag starts publication to TestPyPI,
PyPI, a GitHub Release, and the MCP Registry — so the machinery surrounds
every step with gates and keeps every stage idempotent. When a release topic
comes up, your job is to know which artifact owns which question, run the
stages in order, stop at the gates, and never work around a failure.

## The four artifacts — who owns what

| Artifact | Path | Role |
|---|---|---|
| Release SOP | `docs/sop/en/ae/aefccaf9-f2f9-4dfd-a340-2366dd644fa0-perform-a-release-of-biz-dfch-asdste100mcp.md` | The normative procedure — single source of truth. Where the SOP and any projection disagree, the SOP wins and the projection gets corrected. |
| Release script | `scripts/release.sh` | The deterministic mechanics: idempotent stages, `--dry-run` support. Its header comment is the stage table of record. |
| `/release` command | `.opencode/command/release.md` | The user-invoked driver: parses the input, runs the stages in order, handles the agent-judgment steps (version confirmation, changelog curation, merge gate, failure triage). |
| This skill | `.opencode/skill/release-process/SKILL.md` | Model-invoked knowledge: when to use the procedure, what the stages and gates mean, how to triage failures. It never replaces the SOP or the script. |

When the user invokes `/release`, follow the command — it is the procedural
entry point. When a release question arises without the command (what does a
stage do, why did a run fail, how do I release this repo), this skill
orients you; for the procedure itself, the SOP still wins.

## Stage semantics

Run stages from the repo root: `bash scripts/release.sh <stage> [version]`.
Only `resolve` and `all` accept bump keywords (`patch`/`minor`/`major`); every
other stage takes the full resolved version. Every stage is idempotent —
after a remediation, re-run the failed stage instead of skipping ahead.

The table's **Mutates** column answers one question: does the stage change
anything — local files, remote refs, or GitHub resources? Only `resolve`,
`publish-wait`, and `status` are pure reads; `precheck` stays report-only
unless its branch cleanup runs.

| Stage | Mutates | What it does |
|---|---|---|
| `resolve` | no | Computes the target version from a spec. |
| `precheck` | report-only (branch cleanup deletes refs unless `--dry-run`) | Fail-fast checks: fast-forward invariant, dev CI green, tag absent, lockfile in sync; ends with the feat closeout gate (every feat shipped in the release window must be `status: done`) and the previous-release branch cleanup (each deletion proven by a merged PR). |
| `bump` | yes | Version bump in `pyproject.toml` plus `uv lock` — the lockfile pins the root package version, so the two always move together. |
| `changelog` | yes | Moves `[Unreleased]` into a dated section and maintains the compare links mechanically — never hand-edit them. |
| `commit-push` | yes | Commits exactly the three release files, pushes `dev`, waits for dev CI. |
| `pr-create` | yes | Opens the `dev` → `main` release PR and waits for its checks. |
| `pr-merge` | yes | Waits for green checks, then merges locally `--ff-only` and pushes `main` — a plain `gh pr merge --merge` was observed to create merge commits, so the local ff-only merge with SHA assertions is the hardened path. |
| `tag-push` | yes | Tags `vX.Y.Z` on `main`, pushes the tag — publication starts here and the release is irreversible — then switches back to `dev`. |
| `publish-wait` | no | Waits for the four `publish.yml` jobs (TestPyPI → PyPI → GitHub Release ∥ MCP Registry). |
| `release-notes` | yes (remote only) | Verifies the release carries the sdist and the wheel, then sets the GitHub Release notes via `gh api`. |
| `status` | no | Read-only: where does this release stand? Your first call after any failure. |
| `all` | yes | The whole chain with a TTY merge gate; requires a pre-curated `[Unreleased]`. |

## Gates — what each one means and who decides

- **Version confirmation** (after `resolve`): a surprising number (for example
  `major` on a `0.x` version) needs the maintainer's explicit acknowledgement.
  Never guess a version.
- **Precheck gates**: the feat closeout gate names each offending feat when a
  shipped feat is not `status: done` — the remediation is to close it out on
  `dev`, commit, and re-run. The branch cleanup runs only after the closeout
  gate passes, so a gate failure mutates no branch.
- **Changelog curation OK**: the only direct file edit inside a `/release`
  run. Show the finished section and wait for the OK; an empty `[Unreleased]`
  means stop and ask what to document.
- **Merge gate**: after `pr-create` is green, present the PR and the changelog
  section; only an explicit go-ahead runs `pr-merge`. Never merge a red PR.
  The go-ahead is a reply, not a click: ask the maintainer not to merge the
  PR on GitHub — every GitHub merge method breaks the fast-forward invariant,
  and no repository rule can prevent it (see the SOP, Step 6).
- **Publication approval**: the `pypi` environment carries a
  required-reviewer protection rule, so "Publish to PyPI" can sit in status
  `waiting` with zero steps executed while TestPyPI is already green. That is
  not a failure: a required reviewer approves the pending deployment (the run
  page's "Review deployments", or the GitHub pending-deployments API), then
  `publish-wait` is re-run — it is idempotent. The v3.1.0 run hit exactly
  this; issue #16 tracks hardening `publish-wait` to surface the gate instead
  of timing out silently.

## Failure triage

On any non-zero exit: stop immediately. Run `status <version>` to locate the
failed stage. If a CI run failed, fetch its log (`gh run view <id>
--log-failed`). Report the diagnosis with the run and PR URLs verbatim, and
wait for the maintainer's direction.

Never: auto-retry, skip a failed stage, perform release steps outside the
script, hand-edit the compare links, or merge a red PR.

Known situations, recorded so you do not re-diagnose them from scratch:

- **`publish-wait` timeout with a `waiting` job**: check for pending
  deployments (the approval gate above) before treating it as a real failure.
- **`pr-merge` reports the PR "already closed"**: expected — pushing the
  ff-merged `main` auto-closes the PR, and the race-hardened close helper
  handles it.
- **The release PR was merged on GitHub** (`main` is a `Merge pull request`
  commit; `precheck`/`pr-merge` stop because `main` is not an ancestor of
  `dev`; `status` reports "no open PR; main behind dev"): follow the SOP's
  Step 6 repair — verify `main` and `dev` have the same content, reset
  `main` to the merge commit's first parent with a lease, then `pr-create`
  and `pr-merge` again. It force-pushes `main`: get the maintainer's
  approval first.
- **Deeper incident patterns**: the SOP's More Information lists the
  incident-hardened patterns kept from the SpecMgr release runs (the local
  `--ff-only` merge, pending-vs-failing check parsing, the race-hardened PR
  close, the same-tag rerun remedy). When a failure does not match the
  known situations above, read the SOP before improvising.

## Invariants — why the gates exist

- The release commit touches exactly three files: `pyproject.toml`,
  `uv.lock`, and `CHANGELOG.md`, as `chore(release): bump version to vX.Y.Z`.
- Fast-forward invariant: `main` is always an ancestor of `dev`; `pr-merge`
  asserts it before and after merging.
- Publication is irreversible after the tag push — everything before it is
  re-runnable, which is why every stage is idempotent.
- The SOP wins: where the script or the command and the SOP disagree, the
  projection gets corrected, not the SOP.

## Pointers

- Stage table of record: the header comment of `scripts/release.sh`.
- Normative procedure and incident history: the SOP — its Updates section
  carries the activation record and the v3.1.0 approval-gate incident.
- Driver script for agent runs: `.opencode/command/release.md`.
- Repo conventions: AGENTS.md — "Release process", "Cut a release",
  "CI/Release Workflow".
- Tests: `tests/test_release_sh.py` (fake-`gh` shim, no network) — run it
  after any change to the script.
- Tracking: issue #14 (this skill), issue #16 (publish-wait approval-gate
  hardening).
