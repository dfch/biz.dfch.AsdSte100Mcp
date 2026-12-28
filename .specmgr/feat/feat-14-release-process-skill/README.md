---
classification: null
created: '2026-12-28T00:01:50.599+01:00'
id: feat-14-release-process-skill
status: done
type: feat
updated: '2026-12-28T11:03:15.353+01:00'
version: 1.0.0
---

# Feature: Release-process skill: pair the /release command with a model-invoked skill (harness bundle 3 -> 4)

## Plan

### Overview

feat-10-release-process (issue #10, PR #13, merged `c1acba2`) delivered the release machinery — the normative SOP, the staged `scripts/release.sh`, and the `/release` command — but the release knowledge is reachable only through the user-invoked command. This feature adds a `release-process` **skill** (`.opencode/skill/release-process/SKILL.md`) paired with that command, following the skill+command pair precedent in `biz.dfch.SpecMgr` (`refine-feature`, `repair`, `review-feature`, `translation-status` each exist as both). Division of labor: the SOP is the normative procedure; the command is the user-invoked driver; the skill is the model-invoked knowledge — when to use the release procedure, stage semantics, gate meanings, failure triage, pointers to the SOP and script — which the agent can discover and load autonomously. Tracking issue: #14.

### Requirements

- REQ-001: A skill exists at `.opencode/skill/release-process/SKILL.md` with a trigger-quality `description` field — the skill's discovery surface. Pass criterion: the description covers the enumerated trigger scenarios — cutting/bumping/publishing a release; what a release stage or gate means; release-failure triage; "how do I release this repo" — verified via the `skill-creator` evals or an explicit scenario checklist.
- REQ-002: The skill covers when to use the release procedure, stage semantics, gate meanings, and failure triage, and cross-references the `/release` command, the release SOP, and `scripts/release.sh` without duplicating the SOP's normative text ("SOP wins" extends to both projections).
- REQ-003: The harness bundle carries 4 files after regeneration (`uv run --frozen asdste100-mcp harness-bundle`); the file-count pin in `tests/test_harness_bundle.py` (`test_file_count_pin`) is updated in the same commit; the `asdste100-harness-bundle` pre-commit hook, the CI parity step, and the test suite are green.
- REQ-004: README "Installing the harness files", AGENTS.md "Release process", and the CHANGELOG are synced to the four-file bundle: the CHANGELOG `[Unreleased]` section is empty, so a new entry is added there (the released `[3.1.0]` section must not be edited).
- REQ-005: Repo conventions hold: the implementation branch is named exactly `feat-14-release-process-skill` (the folder id), the plan follows the feat-numbering convention, gates are green (ruff format/check, unittest on Python 3.11–3.14, harness-bundle parity; pylint advisory), the PR targets `dev`, and the feat is closed out to `status: done` after the merge.

### Acceptance Criteria

- [x] ACC-001: `.opencode/skill/release-process/SKILL.md` exists with a trigger-quality `description` covering the enumerated trigger scenarios (cutting/bumping/publishing a release; stage/gate semantics; release-failure triage; "how do I release this repo"), verified via the `skill-creator` evals or an explicit scenario checklist; the body cross-references the command, the SOP, and `scripts/release.sh` and contains no duplication of the SOP's normative text.
- [x] ACC-002: The regenerated bundle carries 4 files; the count pin is updated in the same commit; the pre-commit hook, the CI parity step, and the test suite are all green.
- [x] ACC-003: The README "Installing the harness files", AGENTS.md "Release process", and the CHANGELOG each reflect the four-file bundle; the CHANGELOG change is a new `[Unreleased]` entry, not an edit of the released `[3.1.0]` section.
- [x] ACC-004: All gates green (ruff format/check, unittest on Python 3.11–3.14, harness-bundle parity; pylint advisory); the PR's CI is green on all four legs.
- [x] ACC-005: After the merge, the feat is closed out to `status: done` and issue #14 is closed.
- [x] ACC-006: The implementation branch is named exactly `feat-14-release-process-skill` and the PR targets `dev`.

### Scope

#### Included

- Draft `.opencode/skill/release-process/SKILL.md` — a trigger-quality `description` field; consider the `skill-creator` skill for drafting/optimizing it (evals included).
- Regenerate the harness bundle (3 -> 4 files) and update the file-count pin in the same commit.
- Sync README "Installing the harness files", AGENTS.md "Release process", and the CHANGELOG `[Unreleased]`.
- feat conventions: branch `feat-14-release-process-skill`, plan per feat-numbering, PR into `dev`, review, closeout.

#### Explicitly Out Of Scope

- Changes to the release SOP, `scripts/release.sh`, or the `/release` command text — the skill must not rewrite the machinery; the `publish-wait` approval-gate hardening is tracked separately in issue #16.
- Changes to the bundle generator (`src/biz/dfch/asdste100mcp/harness_bundle.py`) or the `asdste100://harness-bundle` resource.
- Cutting the release that carries the skill — it rides v3.2.0 or the next feature batch, not this feat.
- The existing `ste100-rewrite` skill and subagent (content unchanged).

### Dependencies

#### Depends On

- FEAT feat-10-release-process: the release machinery (SOP + `scripts/release.sh` + `/release` command) this skill complements (done).
- SOP aefccaf9-f2f9-4dfd-a340-2366dd644fa0: the normative release procedure the skill points to (active).

#### Blocks

- The next release carrying the skill — checkable artifact: the CHANGELOG `[Unreleased]` entry added by Task 130.120 moves into a dated section of that release (v3.2.0 or the next feature batch).

### Design Notes

The division of labor, per issue #14:

- Normative procedure — the SOP doc: single source of truth; the "SOP wins" rule extends to both projections.
- User-invoked driver — command `/release` (exists): parse input, run `scripts/release.sh` stages in order, stop at the maintainer gates.
- Model-invoked knowledge — skill `release-process` (new): when to use the release procedure, stage semantics, gate meanings, failure triage, pointers to the SOP/script — the agent can discover and load it autonomously.

Precedent: in `biz.dfch.SpecMgr`, `refine-feature`, `repair`, `review-feature`, and `translation-status` each exist as a skill+command pair. The skill's `description` field is its discovery surface; consider the `skill-creator` skill for drafting/optimizing it (evals included).

Count-pin trap: the bundle grows 3 -> 4 files. `test_file_count_pin` (`tests/test_harness_bundle.py`) asserts an exact ordered path list plus an "exactly 3" docstring — the pin edit inserts `skill/release-process/SKILL.md` at its sorted position (before `skill/ste100-rewrite/SKILL.md`) and updates the docstring/count, in the same commit as the regenerated bundle; the `asdste100-harness-bundle` pre-commit hook, the CI parity step, and the pin test all enforce it (AGENTS.md, "Harness bundle").

### Task List

#### Phase 100: Preparation

- [x] Task 100.100: Create the implementation branch `feat-14-release-process-skill` from `dev` — named exactly like this feat's folder id (the SpecMgr feat-167 attribution lesson per issue #14; the release SOP carries the branch-naming guidance anonymized in its Step 2 closeout-gate text, not in its Definitions).
- [x] Task 100.110: Commit this feat plan (`.specmgr/feat/feat-14-release-process-skill/README.md`) on the branch.
- [x] Task 100.120: Reconcile the feat-10 repair state — push `baff630` to `origin/dev`, rebase this branch onto `dev` (plan commit replayed), discard the worktree's uncommitted feat-10 copy (content identical to `baff630`). Completed 2026-12-28 during refine adoption.

#### Phase 110: Skill draft

- [x] Task 110.100: Draft `.opencode/skill/release-process/SKILL.md` — trigger-quality `description` (discovery surface) against the REQ-001 trigger-scenario criterion; content: when to use the release procedure, stage semantics, gate meanings, failure triage, pointers to the SOP/script/command; consider the `skill-creator` skill for drafting/optimizing the description (evals included).
- [x] Task 110.110: Verify the skill cross-references the command, the SOP, and `scripts/release.sh` without duplicating the SOP's normative text.

#### Phase 120: Bundle and pin

- [x] Task 120.100: Regenerate the harness bundle (`uv run --frozen asdste100-mcp harness-bundle`) — 3 -> 4 files.
- [x] Task 120.110: Update the pin in `tests/test_harness_bundle.py` (`test_file_count_pin`) in the same commit as the regenerated bundle: insert `skill/release-process/SKILL.md` at its sorted position in the asserted ordered path list (before `skill/ste100-rewrite/SKILL.md`) and update the "exactly 3" docstring/count to 4.
- [x] Task 120.120: Confirm the `asdste100-harness-bundle` pre-commit hook passes on the staged tree (no bundle drift). Prerequisite: a fresh clone has no hooks installed — run `uv run --frozen --all-extras pre-commit install` first, or verify equivalently via the suite's drift pin plus manual regeneration and the CI parity step.

#### Phase 130: Doc sync

- [x] Task 130.100: README "Installing the harness files" — the "What gets installed." paragraph is stale (lists only the two `ste100-rewrite` files, omitting `command/release.md` from feat-10); restore the full enumeration of all four bundle files, adding the release-process skill here.
- [x] Task 130.110: AGENTS.md "Release process" — mention the skill (and the bundle file count where the text pins it).
- [x] Task 130.120: CHANGELOG — add a new `[Unreleased]` entry (release-process skill; the bundle now carries four files). `[Unreleased]` is currently empty; the released `[3.1.0]` section must not be edited.

#### Phase 140: Gates and closeout

- [x] Task 140.100: Run the gates: ruff format/check, unittest on Python 3.11–3.14 (including the release-script suite and the harness-bundle tests), pylint advisory.
- [x] Task 140.110: Open the PR into `dev`; review; address findings.
- [x] Task 140.120: Closeout: set this feat to `status: done` after the merge and close issue #14.

## Progress

### Current Status

**As of 2026-12-28**: **Done** — closed out after the PR #17 merge (`a36eabe`). The `release-process` skill (harness bundle 3 -> 4), the doc syncs, and this plan are on `dev`; both review passes clean; issue #14 auto-closed. The merged branch awaits the next release's precheck branch-cleanup.

### Updates

<!-- Ordering gate: this feat was gated on the v3.1.0 release (issue #14); the gate is satisfied: v3.1.0 shipped 2026-12-27. -->

#### 2026-12-28 11:02:47.118+01:00 - Closed out after PR #17 merge

PR #17 merged into `dev` as `a36eabe` (merge commit, per the feature-PR precedent); issue #14 auto-closed via the PR body's `Closes #14` (ACC-005 satisfied). Both review passes are clean: the first pass's single inconsistency was fixed in `f4a0ca9` before the merge; the second pass (an independent `feat-reviewer` run) returned 0 errors / 0 gaps / 0 discrepancies, re-verified the gates, the pins, the PR CI legs, and the SOP-primacy scan (0 verbatim lines), and confirmed the count-pin commit discipline and the code-verified stage table. Disposition of its two improvements: I1 adopted here — the branch's bookkeeping commits (`ee3617a`, `b14f23d`, `4b1b24c`, `672aa2b`) are now recorded under Related PRs / Commits; I2 deferred — the `[Unreleased]` entry keeps its issue citation, since the next release's changelog curation (SOP step 3) normalizes entries. Task 140.120 ticked, ACC-001–006 ticked, status `progress` -> `done`. Cleanup: the session moved back to the main checkout, the pre-commit hook was reinstalled from the main checkout's `.venv`, and the feat-14 worktree was removed; the merged branch (local + origin) is left for the next release's precheck branch-cleanup, per repo convention (the feat-10 precedent).

#### 2026-12-28 06:45:19.361+01:00 - Review pass applied; stage-table fix

The read-only `feat-reviewer` pass over the branch diff (Task 140.110's review step) returned PASS on ACC-001/002/003/004/006, ACC-005 N/A pre-merge, and clean plan conformance (ticks match reality; no out-of-scope leakage — the diff touches exactly 7 files; the skill directory holds only `SKILL.md`; the bundle is deterministic and sorted; the generator's `INSTRUCTIONS` wording is not stale by the new file). One inconsistency was found and fixed (`f4a0ca9`): the stage table's Mutates column marked `release-notes` "no" although the stage writes remote state (it sets the GitHub Release notes via `gh api`), while `pr-create` — also a remote write — was marked "yes". `release-notes` now reads "yes (remote only)" and the table gained a column definition: Mutates = changes local files, remote refs, or GitHub resources; only `resolve`, `publish-wait`, and `status` are pure reads; `precheck` stays report-only unless its branch cleanup runs. The bundle was regenerated in the same commit; the count pin is unchanged (still 4 files). The reviewer re-verified the gates (ruff clean, 271 tests OK on 3.11–3.14, pylint 9.70/10 with no new findings) and PR #17's CI (green on all four legs). Plan bookkeeping refreshed per the review's gap note: Current Status updated, PR #17 recorded under Related PRs / Commits, Tasks 140.100/140.110 ticked.

#### 2026-12-28 06:37:11.861+01:00 - Phases 110–130 done: skill, bundle, doc sync

Phase 110 (Tasks 110.100/110.110): drafted `.opencode/skill/release-process/SKILL.md` — frontmatter follows the `ste100-rewrite` precedent (`name`, folded `description`, `license`, `compatibility`, `metadata.version`). The `description` was checked against the REQ-001 trigger-scenario checklist: cutting/bumping/publishing a release (covered), stage/gate semantics (covered), release-failure triage (covered), "how do I release this repo" (covered) — the checklist route, not full `skill-creator` evals, per the REQ-001 pass criterion's alternative; the skill directory deliberately holds only `SKILL.md` because the harness bundle globs every `*.md` under `.opencode/skill/` recursively (eval scaffolding must not ride in the tree). Task 110.110 verified by read-through: the skill cross-references the command, the SOP, and `scripts/release.sh`, and its stage/gate summaries are the skill's own words with pointers — no duplication of the SOP's normative text. Phase 120 (Tasks 120.100/120.110/120.120): pre-commit hooks installed in the shared git dir; bundle regenerated — 4 files, `skill/release-process/SKILL.md` at its sorted position; `test_file_count_pin` updated (ordered path list, test docstring, module docstring); skill + bundle + pin committed together as `b88f794` with the `asdste100-harness-bundle` hook green on that commit. Phase 130 (Tasks 130.100/130.110/130.120): README "What gets installed." restored to the full four-file enumeration (stale since feat-10 — it omitted `command/release.md`), AGENTS.md "Release process" gained the skill bullet and the count pin moved 3 -> 4, CHANGELOG gained the new `[Unreleased]` entry (`ed92d0f`; the released `[3.1.0]` section untouched). Harness-bundle suite: 22 tests OK; ruff format/check green.

#### 2026-12-28 06:35:11.302+01:00 - Refine pass adopted; Phase 100 done

The `refine-feature` pass on this plan returned 1 error, 4 gaps, 4 discrepancies, 4 improvements, and 5 positives; every finding was adopted. The content fixes landed in `830acf1` (D1 changelog wording, D2 feat-167 citation, D3 More Information, G2 ACC-006, G3 trigger-scenario pass criterion, G4 pre-commit prerequisite, I1 pin wording, I2 README staleness, I3 `FEAT`/`SOP` reference tags, I4 Blocks artifact), and `list_references` now resolves both dependency edges (feat-10, SOP — the SOP edge only after its parse repair). The error (E1) — the SOP failing specmgr parsing because activation commit `4fe70f7` wrote timestamps without the mandatory `.SSS` milliseconds — was repaired independently on `dev` (`38b1b6f`), keeping this feat's Out Of Scope intact. G1 reconciliation completed: `baff630` pushed to `origin/dev`, this branch rebased onto `dev` (plan commit replayed), the worktree's uncommitted feat-10 copy discarded (Task 100.120). Phase 100 done: Tasks 100.100/100.110 ticked, status `planning` -> `progress`. Next: Phase 110 (the SKILL.md draft).

#### 2026-12-28 00:01:17.952+01:00 - Created

Plan drafted from issue #14 after the ordering precondition was satisfied (v3.1.0 shipped end to end on 2026-12-27: release commit `0294b34`, PR #15; the SOP was activated in `4fe70f7`). Status `planning`; no implementation yet. Branch and work follow the plan's Phase 100.

### Decisions Made

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27 16:48:09.000+01:00 - The skill rides a later release

Recorded when issue #14 was created: the skill is not an immediate follow-up release of v3.1.0 — it ships with v3.2.0 or the next feature batch, so v3.1.0 stays the machinery's first pure consumer run.

#### 2026-12-27 14:38:03.964+01:00 - Branch named exactly like the feat folder id

Adopted from issue #14 (the SpecMgr feat-167 attribution lesson — issue #14's wording cites the release SOP's Definitions; the refine pass verified the SOP instead carries the branch-naming guidance anonymized in its Step 2 closeout-gate text): the implementation branch is named exactly like the feat folder id (`feat-14-release-process-skill`), so commits and PRs attribute to the feat unambiguously.

### Related PRs / Commits

- Issue #14: tracking issue for this feature (closed 2026-12-28, auto-closed by PR #17's `Closes #14`).
- PR #13 / merge commit `c1acba2`: feat-10-release-process — the machinery this skill complements; the source pattern.
- PR #15 / release commit `0294b34`: the v3.1.0 release that satisfied this feat's ordering precondition.
- Commit `4fe70f7`: the release SOP activated after v3.1.0.
- Commit `baff630`: the feat-10 plan parse repair (raw `<v>` token wrapped in a code span) on `dev`.
- Commit `38b1b6f`: the SOP activation-timestamp repair (missing `.SSS` milliseconds; refine finding E1) on `dev`.
- Commit `ee3617a`: this feat plan, committed on the implementation branch (rebased onto `38b1b6f`).
- Commit `830acf1`: refine-feature findings adopted into this plan.
- Commit `b14f23d`: Phase 100 bookkeeping (tasks ticked, status `progress`).
- Commit `b88f794`: the release-process skill + regenerated harness bundle (4 files) + count pin, in one commit.
- Commit `ed92d0f`: README/AGENTS.md/CHANGELOG synced to the skill (four-file enumeration, count pin 4, new `[Unreleased]` entry).
- Commit `4b1b24c`: Phases 110–130 bookkeeping.
- Commit `f4a0ca9`: the review-pass stage-table fix (`release-notes` mutation semantics + column definition), bundle regenerated in the same commit.
- Commit `672aa2b`: review-pass bookkeeping (Tasks 140.100/140.110 ticked).
- PR #17: the implementation PR (`feat-14-release-process-skill` -> `dev`), merged as `a36eabe`; its body carried `Closes #14`.

### More Information

- SpecMgr precedent: `biz.dfch.SpecMgr/.opencode/{command,skill}/` (the skill+command pairs: `refine-feature`, `repair`, `review-feature`, `translation-status`).
- AGENTS.md sections: "Harness bundle" (count-pin trap), "Release process", "Cut a release".
- feat-10 plan: `.specmgr/feat/feat-10-release-process/README.md` — repaired 2026-12-28 (`baff630` on `dev`): a raw HTML `<v>` token at raw line 148 failed specmgr parsing; wrapped in a code span, the document parses (`status: done`).
