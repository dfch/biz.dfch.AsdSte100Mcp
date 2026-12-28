---
classification: null
created: '2026-12-28T12:10:51.277+01:00'
id: feat-16-publish-wait-approval-gate
status: done
type: feat
updated: '2026-12-28T21:02:52.645+01:00'
version: 1.0.0
---

# Feature: publish-wait: surface the environment approval gate instead of a silent 45-minute timeout

## Plan

### Overview

The `publish-wait` stage of `scripts/release.sh` waits for the `publish.yml` publication run that a release tag starts. During the v3.1.0 release (2026-12-27) this stage surfaced an operational gap: the `pypi` GitHub environment carries a `required_reviewers` protection rule, and GitHub parks a job that targets such an environment in status `waiting` until a required reviewer approves the deployment. The shared `wait_for_run()` helper polls only `status` and `conclusion`, so a `waiting` run is indistinguishable from slow CI: the stage polled for the full 45-minute `PUBLISH_TIMEOUT_MIN` and then died with a generic timeout message — no hint that a human approval was pending, which environment, which reviewer, or where to approve. Recovery was manual, and the diagnosis had to be reconstructed by hand.

This feature makes `publish-wait` (and the shared `wait_for_run()` helper) detect and surface the environment approval gate: while waiting, and in the timeout message, it reports the pending environment(s), the required reviewer(s), whether the authenticated user can approve, and the approval location. Hard scope limit: detection and surfacing only — the script never auto-approves a pending deployment, because the required-reviewer gate is a human judgment point for production publication. Tracks GitHub issue #16.

### Requirements

- REQ-001: While the waited-on run's status is `waiting` and it has pending deployments, `publish-wait` prints a prominent notice within one poll interval; per pending environment it names the environment, the required reviewer(s) — user logins or team slugs, since the endpoint's `reviewers[]` entries are typed `User | Team` — `current_user_can_approve` for the authenticated user, the approval URL (the run's "Review deployments" page), and the fact that `publish-wait` is idempotent and can be re-run after approval.
- REQ-002: The pending-deployment notice prints once per pending environment (or on state change), never on every poll.
- REQ-003: On timeout with a pending deployment still outstanding, the failure message names the pending environment(s) and the approval URL and states the remedy ("approve, then re-run `publish-wait <version>`"); the existing generic timeout text remains for non-gate timeouts.
- REQ-004: The script never approves, rejects, or otherwise mutates a pending deployment — no auto-approve path exists.
- REQ-005: Detection uses `gh api` against the pending-deployments REST endpoint (`GET /repos/{owner}/{repo}/actions/runs/{run_id}/pending_deployments`), keeping call sites gh-version-agnostic — no `gh run` subcommand dependency.
- REQ-006: With no pending deployments, behavior is unchanged: the normal fast path and the `all` chain produce byte-identical output.
- REQ-007: SOP step 8 (publication wait), including its failure text, and the `publish-wait` header comment in `scripts/release.sh`, document the approval-gate behavior and the manual approval remedy; where the SOP and the script could disagree, the SOP is updated in the same PR.
- REQ-008: Tests with the fake-`gh` shim (no network) cover the three cases — guidance printed and wait resumed after approval, gate-timeout die message, no-pending-deployments regression — and the suite is green on Python 3.11, 3.12, 3.13, and 3.14.
- REQ-009: A failing pending-deployments query never aborts the wait: detection is fail-open — a failed query is treated as no pending deployments and degrades silently (the `2>/dev/null || true` pattern the script's other `gh api` call sites use), and the timeout re-query falls back to the generic timeout text.

### Acceptance Criteria

- [x] ACC-001: A `publish-wait` run against a run with pending deployments prints the pending environment(s), the reviewers (user logins or team slugs), `current_user_can_approve`, and the approval URL within one poll interval, and the wait continues without aborting.
- [x] ACC-002: The notice prints once per pending environment and re-prints only on state change; repeated polls observing the same pending deployment produce no duplicate output.
- [x] ACC-003: A timeout with the gate still pending produces a die message naming the pending environment(s), the approval URL, and the idempotent re-run remedy; non-gate timeouts keep the generic text.
- [x] ACC-004: The script contains no code path that approves, rejects, or otherwise mutates a pending deployment (no mutating call to the pending-deployments endpoint), verified mechanically — a test asserts `scripts/release.sh` contains no `POST`/`--method` call against that endpoint — and confirmed by diff review.
- [x] ACC-005: Detection runs through `gh api` only (the endpoint is part of the REST API surface `gh api` reaches); no new `gh run` subcommand or minimum-gh-version dependency is introduced.
- [x] ACC-006: With no pending deployments, the fast path and the `all` chain output byte-identically to the pre-change behavior, covered by the regression test.
- [x] ACC-007: SOP step 8 (including its failure text) documents the approval gate and the manual approval remedy, the `publish-wait` header comment is updated, and the SOP changes land in the same PR as the script change.
- [x] ACC-008: The fake-`gh` shim suite covers guidance+resume, the gate-timeout message, and the no-pending regression, and is green on Python 3.11, 3.12, 3.13, and 3.14.
- [x] ACC-009: A failing pending-deployments query (403/404/transient `gh api` error) never aborts the wait: detection degrades silently to the no-pending-deployments path, and a failed timeout re-query produces the generic timeout text.

### Scope

#### Included

- `scripts/release.sh`: pending-deployment detection plus the prominent notice in `wait_for_run()` (or a small helper next to it); the gate-aware timeout message; the updated `publish-wait` header comment.
- `tests/test_release_sh.py`: the fake-`gh` shim serves the `pending_deployments` endpoint; three cases — (a) waiting run + pending deployment → guidance printed, wait continues, approval → success; (b) timeout with the gate still pending → die message names environment + URL + remedy; (c) regression: no pending deployments → existing behavior untouched.
- Docs: SOP step 8 (publication wait) and its failure text — the approval-gate behavior and the manual approval remedy (`GET`/`POST .../actions/runs/{run_id}/pending_deployments`); the SOP wins where the script disagrees.

#### Explicitly Out Of Scope

- Any auto-approval or other mutation of a pending deployment (hard limit — the required-reviewer gate is a human judgment point for production publication).
- The maintainer-side approval API call (`POST .../pending_deployments`) as an automated step — documented for the operator, not implemented.
- Changes to `publish.yml` or the GitHub environment protection rules themselves — the gate stays as configured.
- The `.opencode/` harness tree (agents/commands/skills) — including the `/release` command's failure-triage text and the `release-process` skill — is explicitly excluded: no harness-tree change and no bundle regeneration in this feature. Rationale: keeping the diff to script + tests + SOP keeps the publication-gate change independently reviewable and verifiable. The `release-process` skill's "Publication approval" paragraph (`SKILL.md:83-89`) and tracking note (`:136`) reference issue #16 and go stale on merge; their cleanup is recorded as a separate follow-up. Mechanical note for any future harness edit: a content-only edit to an already-bundled file requires bundle regeneration (the drift hook and the CI parity step fail on any content diff) but does not change the file-count pin asserted by `test_file_count_pin`; the pin changes only if the bundled file set changes.

### Dependencies

#### Depends On

- FEAT feat-10-release-process: the release machinery (SOP + staged release script + `/release` command) this feature hardens — status: done.
- SOP aefccaf9-f2f9-4dfd-a340-2366dd644fa0: the normative release procedure this feature amends (step 8 failure text); its Updates section ("Activated", 2026-12-27) records the v3.1.0 approval-gate incident and names this hardening a candidate follow-up — status: active. Where the SOP and the script could disagree, the SOP wins.

### Design Notes

Detection point: inside `wait_for_run()`'s poll loop, while the run status is `waiting`, call `gh api repos/{owner}/{repo}/actions/runs/{run_id}/pending_deployments` — the same `gh api` call-site pattern `release-notes` already uses, so no `gh run` subcommand and no specific gh version is required. A non-empty response is formatted into a prominent notice: per pending environment — environment name, reviewers (user logins or team slugs; `reviewers[]` is typed `User | Team`), `current_user_can_approve`, the run URL (GitHub's "Review deployments" approval page), and the note that `publish-wait` is idempotent and can be re-run after approval.

Emit control: remember the pending-environment set last printed for the run; print on first sighting and whenever the set changes, never on every poll.

Timeout path: before `wait_for_run()` dies on timeout, re-query pending deployments once; if any are still outstanding, compose the gate-aware message (pending environment(s) + approval URL + "approve, then re-run `publish-wait <version>`"), otherwise fall back to the existing generic text.

Fail-open detection: the pending-deployments query is wrapped in the script's established fail-open pattern (`2>/dev/null || true`); a failed query is treated as no pending deployments — silent degradation to the pre-feature behavior — and a failed timeout re-query falls back to the generic text. Detection must not become a new failure mode during the very scenario this feature hardens.

The no-pending-deployment path never prints anything extra, keeping the normal fast path — and the `all` chain built on it — byte-identical.

### Task List

#### Phase 100: Detection and surfacing (scripts/release.sh)

- [x] Task 100.100: Create the implementation branch named exactly `feat-16-publish-wait-approval-gate` from `dev` (branch named like the folder id — the SpecMgr feat-167 attribution lesson).
- [x] Task 100.110: Add pending-deployment detection to `wait_for_run()` (or a small helper next to it): while the run status is `waiting`, query the pending-deployments endpoint; on a non-empty list print the prominent notice (environment, reviewers — user logins or team slugs — `current_user_can_approve`, approval URL, idempotent re-run note) once per environment and on state change.
- [x] Task 100.120: Make the timeout message gate-aware: with a pending deployment still outstanding, name the environment(s) plus the approval URL plus the "approve, then re-run `publish-wait <version>`" remedy; keep the generic timeout text for non-gate timeouts.
- [x] Task 100.130: Update the `publish-wait` header comment in `scripts/release.sh`; verify the no-pending-deployment fast path and the `all` chain output are byte-identical.
- [x] Task 100.140: Implement fail-open detection: a failing pending-deployments query degrades silently (treated as no pending deployments; never `die`), and a failing timeout re-query falls back to the generic timeout text.

#### Phase 110: Tests

- [x] Task 110.100: Extend the fake-`gh` shim in `tests/test_release_sh.py` to serve the `pending_deployments` endpoint (no network).
- [x] Task 110.110: Add test case (a): waiting run + pending deployment → guidance printed, wait continues, approval → success.
- [x] Task 110.120: Add test case (b): timeout with the gate still pending → die message names environment + URL + remedy.
- [x] Task 110.130: Add test case (c), regression: no pending deployments → existing behavior untouched.
- [x] Task 110.140: Run the release-script suite on Python 3.11, 3.12, 3.13, and 3.14.
- [x] Task 110.150: Add the mechanical no-mutation guard: assert `scripts/release.sh` contains no `POST`/`--method` call against the pending-deployments endpoint (the hard scope limit is test-verifiable, not diff-review-only).

#### Phase 120: Docs and closeout

- [x] Task 120.100: Update SOP step 8 (approval-gate behavior; the manual approval remedy; the failure text), in the same PR as the script change.
- [x] Task 120.110: All gates green: ruff format/check, unittest on Python 3.11–3.14, pylint advisory.
- [x] Task 120.120: Open the PR into `dev`, review, merge; close out this feature to `status: done`; close issue #16.

## Progress

### Current Status

**As of 2026-12-28**: **Done** — closed out after the PR #18 merge (`180eb44`). The approval-gate detection and surfacing (`scripts/release.sh`), its 14 approval-gate tests, the SOP step-8 documentation, the CHANGELOG entry, and this plan are on `dev`; the plan refine pass, the implementation review, and the adoption re-review all clean; all gates green (299 tests on Python 3.11–3.14); issue #16 auto-closed. The merged branch awaits the next release's precheck branch-cleanup.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-28T20:02:47.156Z - Closed out after PR #18 merge

PR #18 merged into `dev` (merge commit `180eb44`, 2026-12-28T20:01:51Z); issue #16 auto-closed by the PR's `Closes #16` footer (20:01:52Z). Closeout per task 120.120: ACC-001…ACC-009 verified — the implementation review, the adoption re-review, and the CI matrix on all four Python versions — and ticked at closeout per the feat-10/feat-14 precedent; task 120.120 ticked; frontmatter status `review` → `done`. The feature delivered the plan in full, with the Decisions Made hard limit (detection and surfacing only, never auto-approve) holding through every review pass. Remaining follow-up (recorded as out of scope): the `release-process` skill's stale issue-#16 paragraph (`SKILL.md:83-89`, `:136`) cleanup — a separate follow-up per the Explicitly Out Of Scope note. The merged branch awaits the next release's precheck branch-cleanup.

#### 2026-12-28T19:48:00.755Z - Re-review adoption: changelog entry; parser-contract comment; frontmatter resync

The adoption delta (`1ca57c0`..`6f0c8d9`) was re-reviewed (feat-reviewer): verdict CLEAN, no errors — the script fix, both new tests including the mutation checks, the SOP fix (verified against the live GitHub REST docs), and the plan entry all verified; the four adjacent `IFS=$'\t' read` sites were independently audited safe. Residuals adopted: (1) `CHANGELOG.md` — an `[Unreleased] → Added` entry for the approval-gate feature, appended after the feat-14 `release-process` entry (the section's precedent). (2) The producer's 3-field TSV contract stated in the `print_approval_gate_notice` parser comment — `pending_deployments_tsv`'s jq emits `@tsv` of a fixed 3-element array (exactly two raw tabs per line, tabs within field values escaped, environment name never null via the `// "unknown"` fallback, `yes`/`no` can-approve), so the parameter-expansion parsing never sees a malformed line; comment-only change, no executable line touched. (3) The frontmatter `updated` is resynced via the specmgr update tool so it pairs with this newest Updates entry — the orchestrator performs the resync after these edits; this entry records the resync as following. Gates: ruff format/check green; full suite green — 299 tests OK.

#### 2026-12-28T17:57:05.264Z - Review adoption: SOP remedy fix; multi-env + empty-reviewers tests; notice TSV-parsing fix

Post-implementation review adoption for this PR (issue #16 / feat-16, PR #18), in three parts. (1) SOP: the step-8 manual approval remedy text corrected — the operator's `POST .../pending_deployments` call needs `comment` as well as `environment_ids` and `state: approved`; the GitHub REST endpoint requires all three body parameters, so an operator who omits `comment` gets HTTP 422. The SOP frontmatter `updated` is bumped (status stays `active`) and its Updates section records the correction; the document re-parses as a valid `sop`. (2) Tests: two gap tests added to `ReleaseShApprovalGateTestCase` (`tests/test_release_sh.py`) — the multi-environment pending response (the notice renders one block per environment and prints exactly once for the unchanged set; the wait resumes to success after approval; the 0-minute-timeout die joins the environment names with ", " plus the approval URL and the re-run remedy) and the empty/missing reviewers response (the `<none reported>` placeholder renders for both the empty-array and the absent-key shapes; the wait proceeds without aborting) — strengthening ACC-001/ACC-003's plural wording beyond the plan's specified single-environment cases. (3) Bug found and fixed: the empty-reviewers test exposed a genuine bug in Phase 100's `print_approval_gate_notice` — its `IFS=$'\t' read` TSV parsing collapsed runs of tabs (TAB is IFS whitespace), so an empty reviewers field did not survive and the `<none reported>` placeholder was unreachable while the can-approve value shifted into the reviewers field; the parsing now extracts the fields by parameter expansion (empty fields preserved — the idiom `wait_for_run` already uses for its own TSV lines), the output for non-empty fields is byte-identical, and nothing else in the script changed. Gates: ruff format/check green; full suite green on the default Python — 299 tests OK (both new tests pass unmodified against the fixed script).

#### 2026-12-28T17:21:07.746Z - Implementation complete — status review, PR #18

Implementation complete: Phase 100 (`8afd36d`), Phase 110 (`e8d8c75`), Phase 120 (`35111e7`); all gates green (ruff format/check; 297 tests OK on Python 3.11–3.14; pylint advisory, zero E/F findings). Feature status set to `review` (`dea8101`). PR #18 opened into `dev` (not merged): https://github.com/dfch/biz.dfch.AsdSte100Mcp/pull/18 — the SOP change and the script/test changes land in the same PR per REQ-007/ACC-007. Remaining closeout (review, merge, `status: done`, issue #16 closure — the PR's "Closes #16" fires on merge) awaits the user.

#### 2026-12-28T17:18:53.635Z - Phase 120: SOP step-8 approval-gate documentation; gates green

Task 120.100: the release SOP's step 8 now documents the approval gate — the `pypi` environment's `required_reviewers` rule (`testpypi` has none), the pending-deployments query (`GET /repos/{owner}/{repo}/actions/runs/{run_id}/pending_deployments` via `gh api`) and the approval notice (pending environment(s), required reviewers, `current_user_can_approve`, approval URL, idempotent re-run), the once-per-pending-set emit control, fail-open detection, the gate-aware timeout message, and the detection-only hard limit — plus a **Manual approval remedy** paragraph for the operator (inspect via the GET, approve in the GitHub UI "Review deployments" page or via the operator's `POST .../pending_deployments` with `environment_ids`/`state: approved` — never called by the script — then re-run the idempotent `publish-wait`). The step's failure text now names the approval gate as a cause of a `waiting` state or a timeout. The SOP frontmatter `updated` is bumped (status stays `active`; no other field changed) and a dated Updates entry records the change (issue #16 / feat-16, same-PR requirement); the document re-parses as a valid `sop` via the specmgr parse tool (frontmatter + all sections intact). Task 120.110 gates: `ruff format --check` (110 files) and `ruff check` green; full suite green on Python 3.11 (297 tests), 3.12 (297), 3.13 (297), 3.14 (297); pylint advisory 9.72/10 — 69 pre-existing C/R/W messages, zero E/F findings (no Python code changed in this phase). Task 120.120 (closeout: PR into `dev`, merge, `status: done`, issue #16 closure) remains open — pending orchestrator/user action per the phase scope override.

#### 2026-12-28T17:08:27.235Z - Phase 110: approval-gate test coverage landed

`tests/test_release_sh.py` (+384/−1, the only file changed): the fake-`gh` shim's `gh api` branch now serves the pending-deployments endpoint from per-call state-dir fixtures — `pending_<runid>_<k>.json` for call k, then `pending_<runid>_last.json`, defaulting to the empty array (the nothing-pending baseline); `pending_<runid>_rc`/`_rc_from` fail the call for the fail-open cases — so tests flip a run from waiting+pending to approved, or fail the endpoint from a chosen call on, with no network. New `ReleaseShApprovalGateTestCase` (12 tests) pins: ACC-001 end-to-end through `stage_publish_wait` (waiting run + pending deployment → notice with environment/reviewer/can-approve/URL/hint, wait continues, approval → success, and the stage's armed hint reaches the notice); ACC-002 emit control (notice once, silent across an unchanged poll, reprinted once on a set change — team slug + can-approve flip); ACC-003 gate-timeout die (environment(s) + URL + "approve, then re-run" remedy) with the generic text kept for no-pending timeouts and for the no-hint dev-CI caller, which makes zero pending-deployments calls (call-log pinned); ACC-006 regression — the completed-run fast path byte-identical (exact stdout pin) and gate-unarmed waits never query the endpoint; ACC-009 fail-open — a failing query, a garbage body, and a failed timeout re-query all degrade silently (the wait proceeds; the re-query failure keeps the generic die text); the wrapped `{pending_deployments: [...]}` response normalizes identically; and the ACC-004 mechanical no-mutation guard (no `--method`/`-X`/POST/PUT/PATCH/DELETE on or within 3 lines above any `pending_deployments` mention — a backslash-continued call header — and exactly one bare-GET `gh api` call site for the endpoint, its `2>/dev/null || true` pattern pinned with it). Timeout cases use a 0-minute timeout (the poll budget is exhausted after the first status poll); every `gh run view` counts as a view, the url fetch included. Gates: ruff format/check green; full suite green on Python 3.11 (297 tests), 3.12 (297), 3.13 (297), 3.14 (297). No script change in this phase; no script bug found.

#### 2026-12-28T16:49:02.660Z - Phase 100: approval-gate detection and surfacing implemented

`scripts/release.sh`: `pending_deployments_tsv()` (fail-open, GET-only `gh api` query + standalone-jq normalization of the pending-deployments endpoint response) and `print_approval_gate_notice()` added next to `wait_for_run()`; `wait_for_run()` takes an optional 4th argument (the gate re-run hint) that arms the detection — while the run is `waiting`, the notice prints once per pending set / state change, and a timeout with the gate still outstanding dies gate-aware (environment(s) + approval URL + "approve, then re-run"); `stage_publish_wait` arms it with `scripts/release.sh publish-wait <version>`, every other caller stays pre-gate (byte-identical). The `publish-wait` stage-list header documents the gate. `usage()` is now keyed on the bump-keyword note's text instead of the pinned `sed -n '2,51p'` range — the header growth had re-created the silent-truncation failure mode that `test_help_prints_full_usage` pins (the old `2,38p` lesson). Verification: fake-`gh` harness (old-vs-new) — wait fast path, `stage_publish_wait` fast path, no-hint waiting, empty/garbage/failing-query timeouts byte-identical (call logs included where the old script made no detection call); notice printed once / twice-on-set-change / gate-aware timeout die verified; full suite green (271 tests, Python 3.14).

#### 2026-12-28T11:21:16.451Z - Plan refined after review

Plan review pass applied: reference citations tagged (`FEAT ` / `SOP `) so the reference graph resolves both edges (E1); the SOP citation moved to Depends On and the now-empty Related Decisions section dropped (D2); fail-open detection added (REQ-009 / ACC-009 / Task 100.140 + Design Notes) so a failing pending-deployments query never aborts the wait (G1); the harness tree explicitly excluded from scope — `/release` command and `release-process` skill untouched, the skill's stale issue-#16 paragraph recorded as a separate follow-up, REQ-007 narrowed to SOP step 8 + script header (G2/D1); count-pin wording corrected — a content-only harness edit requires regeneration but no pin change (D3); reviewer wording now covers `User | Team` reviewer types (I1); mechanical no-mutation guard added (Task 110.150, ACC-004) (I2).

#### 2026-12-28T11:08:28.413Z - Created

Feature drafted from GitHub issue #16 ("publish-wait: surface the environment approval gate instead of a silent 45-minute timeout"). Planning status; no implementation started. Scope locked to detection and surfacing only — the script never auto-approves a pending deployment.

### Decisions Made

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-28T17:18:53.635Z - Failure-text update confined to SOP step 8; Safety section unchanged

Task 120.100's failure-text scope ("Step 8 or the Safety section … that says a failed/timed-out job stops the release") resolves to Step 8 only. The SOP's publication-wait failure guidance is the Step 8 "Any failed job stops the release" paragraph — the update extends it in place to the `waiting`/timeout case, keeping the original failed-job and same-tag-rerun guidance intact. The Safety and Precautions section has no failure text about the publication wait: its transient-publication-failure bullet governs re-running FAILED jobs on the same tag — a different state from the `waiting` approval gate — so it is unchanged, and the approval-gate remedy lives entirely in Step 8. The SOP Updates entry uses the document's own local-offset timestamp style (`+01:00`), matching the frontmatter `updated` value — the same pairing the Created/Activated entries use.

#### 2026-12-28T17:08:27.235Z - Approval-gate test design: per-call fixture protocol and line-window no-mutation guard

Two test-design decisions: (1) the shim serves the pending-deployments endpoint from a per-call fixture sequence (`pending_<runid>_<k>.json` → `pending_<runid>_last.json` → the empty-array default; `pending_<runid>_rc`/`_rc_from` for the fail-open failures) rather than one static body — a static body cannot express the pending → approved transition (case (a)) nor a failure that begins only at the timeout re-query (ACC-009's re-query half), and the sequence mirrors the suite's existing `run_<id>_flip` / `pr_checks_<n>` per-call mechanics; because every `gh run view` counts as a view in the shim (the url fetch included), the waiting-run fixtures account for that fetch explicitly. (2) The ACC-004 no-mutation guard is a line-window scan, not a whole-file ban on `--method`: for every line mentioning `pending_deployments`, neither that line nor the 3 lines above it may contain a mutating token (`--method`, `-X`, POST/PUT/PATCH/DELETE) — the window catches same-line and backslash-continued-split mutations alike (verified against mutated copies of the script) — and exactly one bare-GET `gh api` call site may target the endpoint; the window keeps the guard clear of the file's legitimate `gh api --method PATCH` release-notes call, so it stays a pure script-content pin with no false-positive maintenance.

#### 2026-12-28T16:49:02.660Z - Gate detection keyed to an optional wait_for_run remedy hint

`wait_for_run()` is shared (the dev-CI waits included), so the approval-gate behavior is armed by an optional 4th argument — the publish-wait re-run hint — defaulting to empty: with it empty (every non-publish caller) the pre-gate code path runs unchanged (no pending-deployments query at all, generic timeout text), which is how REQ-006's byte-identical output for the fast path and the `all` chain is guaranteed structurally rather than only by testing. The hint doubles as the remedy text of the gate-aware timeout message, keeping the publish-specific wording ("approve, then re-run ...") from leaking into other callers' timeout messages.

#### 2026-12-28T11:08:28.413Z - Detection-only hard scope limit

The required-reviewer gate is a human judgment point for production publication, so the script detects and surfaces pending environment approvals but never approves, rejects, or otherwise mutates a pending deployment. The maintainer-side approval API call (`POST .../pending_deployments`) is documented for the operator, not implemented as an automated step.

### Related PRs / Commits

- PR #18 / merge commit `180eb44`: https://github.com/dfch/biz.dfch.AsdSte100Mcp/pull/18 — the implementation PR into `dev` (Phases 100–120 + review adoptions); merged 2026-12-28.
- Issue #16 (tracking): https://github.com/dfch/biz.dfch.AsdSte100Mcp/issues/16 — closed 2026-12-28, auto-closed by PR #18's `Closes #16`.
- PR #15: the v3.1.0 release PR (ff-only merged); its `publish-wait` run surfaced the approval-gate incident.
- Release commit `0294b34` (dev) and tag `v3.1.0`: the first release executed end to end under the release SOP.

### More Information

- Incident publish run: https://github.com/dfch/biz.dfch.AsdSte100Mcp/actions/runs/52149942979 (v3.1.0); release page: https://github.com/dfch/biz.dfch.AsdSte100Mcp/releases/tag/v3.1.0
- GitHub REST: "Get pending deployments for a workflow run" (`GET /repos/{owner}/{repo}/actions/runs/{run_id}/pending_deployments`) and "Review pending deployments for a workflow run" (`POST .../pending_deployments`, body `environment_ids`/`state`/`comment`; required reviewers only) — the POST is documented for operators and never called by the script.
- Precedent: feat-10-release-process (issue #10, PR #13) — the machinery this feature hardens; the incident-hardened release patterns originate in the SpecMgr v0.15.0–v0.36.0 release runs.
