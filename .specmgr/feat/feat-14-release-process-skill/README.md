---
classification: null
created: '2026-12-28T00:01:50.599+01:00'
id: feat-14-release-process-skill
status: planning
type: feat
updated: '2026-12-28T00:01:50.599+01:00'
version: 1.0.0
---

# Feature: Release-process skill: pair the /release command with a model-invoked skill (harness bundle 3 -> 4)

## Plan

### Overview

feat-10-release-process (issue #10, PR #13, merged `c1acba2`) delivered the release machinery — the normative SOP, the staged `scripts/release.sh`, and the `/release` command — but the release knowledge is reachable only through the user-invoked command. This feature adds a `release-process` **skill** (`.opencode/skill/release-process/SKILL.md`) paired with that command, following the skill+command pair precedent in `biz.dfch.SpecMgr` (`refine-feature`, `repair`, `review-feature`, `translation-status` each exist as both). Division of labor: the SOP is the normative procedure; the command is the user-invoked driver; the skill is the model-invoked knowledge — when to use the release procedure, stage semantics, gate meanings, failure triage, pointers to the SOP and script — which the agent can discover and load autonomously. Tracking issue: #14.

### Requirements

- REQ-001: A skill exists at `.opencode/skill/release-process/SKILL.md` with a trigger-quality `description` field — the skill's discovery surface.
- REQ-002: The skill covers when to use the release procedure, stage semantics, gate meanings, and failure triage, and cross-references the `/release` command, the release SOP, and `scripts/release.sh` without duplicating the SOP's normative text ("SOP wins" extends to both projections).
- REQ-003: The harness bundle carries 4 files after regeneration (`uv run --frozen asdste100-mcp harness-bundle`); the file-count pin in `tests/test_harness_bundle.py` (`test_file_count_pin`) is updated in the same commit; the `asdste100-harness-bundle` pre-commit hook, the CI parity step, and the test suite are green.
- REQ-004: README "Installing the harness files", AGENTS.md "Release process", and the CHANGELOG `[Unreleased]` release-machinery entry are synced to the four-file bundle.
- REQ-005: Repo conventions hold: the implementation branch is named exactly `feat-14-release-process-skill` (the folder id), the plan follows the feat-numbering convention, gates are green (ruff format/check, unittest on Python 3.11–3.14, harness-bundle parity; pylint advisory), the PR targets `dev`, and the feat is closed out to `status: done` after the merge.

### Acceptance Criteria

- [ ] ACC-001: `.opencode/skill/release-process/SKILL.md` exists with a trigger-quality `description`; the body cross-references the command, the SOP, and `scripts/release.sh` and contains no duplication of the SOP's normative text.
- [ ] ACC-002: The regenerated bundle carries 4 files; the count pin is updated in the same commit; the pre-commit hook, the CI parity step, and the test suite are all green.
- [ ] ACC-003: The README "Installing the harness files", AGENTS.md "Release process", and the CHANGELOG entry each reflect the four-file bundle.
- [ ] ACC-004: All gates green (ruff format/check, unittest on Python 3.11–3.14, harness-bundle parity; pylint advisory); the PR's CI is green on all four legs.
- [ ] ACC-005: After the merge, the feat is closed out to `status: done` and issue #14 is closed.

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

- feat-10-release-process (done): the release machinery (SOP + `scripts/release.sh` + `/release` command) this skill complements.
- Release SOP `aefccaf9-f2f9-4dfd-a340-2366dd644fa0` (active): the normative procedure the skill points to.

#### Blocks

- The next release carrying the skill (v3.2.0 or the next feature batch): the skill ships with it.

### Design Notes

The division of labor, per issue #14:

- Normative procedure — the SOP doc: single source of truth; the "SOP wins" rule extends to both projections.
- User-invoked driver — command `/release` (exists): parse input, run `scripts/release.sh` stages in order, stop at the maintainer gates.
- Model-invoked knowledge — skill `release-process` (new): when to use the release procedure, stage semantics, gate meanings, failure triage, pointers to the SOP/script — the agent can discover and load it autonomously.

Precedent: in `biz.dfch.SpecMgr`, `refine-feature`, `repair`, `review-feature`, and `translation-status` each exist as a skill+command pair. The skill's `description` field is its discovery surface; consider the `skill-creator` skill for drafting/optimizing it (evals included).

Count-pin trap: the bundle grows 3 -> 4 files; the pin in `tests/test_harness_bundle.py` must be updated in the same commit — the `asdste100-harness-bundle` pre-commit hook, the CI parity step, and the pin test all enforce it (AGENTS.md, "Harness bundle").

### Task List

#### Phase 100: Preparation

- [ ] Task 100.100: Create the implementation branch `feat-14-release-process-skill` from `dev` — named exactly like this feat's folder id (the SpecMgr feat-167 attribution lesson recorded in the release SOP's Definitions).
- [ ] Task 100.110: Commit this feat plan (`.specmgr/feat/feat-14-release-process-skill/README.md`) on the branch.

#### Phase 110: Skill draft

- [ ] Task 110.100: Draft `.opencode/skill/release-process/SKILL.md` — trigger-quality `description` (discovery surface); content: when to use the release procedure, stage semantics, gate meanings, failure triage, pointers to the SOP/script/command; consider the `skill-creator` skill for drafting/optimizing the description (evals included).
- [ ] Task 110.110: Verify the skill cross-references the command, the SOP, and `scripts/release.sh` without duplicating the SOP's normative text.

#### Phase 120: Bundle and pin

- [ ] Task 120.100: Regenerate the harness bundle (`uv run --frozen asdste100-mcp harness-bundle`) — 3 -> 4 files.
- [ ] Task 120.110: Update the file-count pin in `tests/test_harness_bundle.py` (`test_file_count_pin`) in the same commit as the regenerated bundle.
- [ ] Task 120.120: Confirm the `asdste100-harness-bundle` pre-commit hook passes on the staged tree (no bundle drift).

#### Phase 130: Doc sync

- [ ] Task 130.100: README "Installing the harness files" — add the release skill to the "what gets installed" text.
- [ ] Task 130.110: AGENTS.md "Release process" — mention the skill (and the bundle file count where the text pins it).
- [ ] Task 130.120: CHANGELOG `[Unreleased]` — update the release-machinery entry (the bundle now carries four files).

#### Phase 140: Gates and closeout

- [ ] Task 140.100: Run the gates: ruff format/check, unittest on Python 3.11–3.14 (including the release-script suite and the harness-bundle tests), pylint advisory.
- [ ] Task 140.110: Open the PR into `dev`; review; address findings.
- [ ] Task 140.120: Closeout: set this feat to `status: done` after the merge and close issue #14.

## Progress

### Current Status

**As of 2026-12-28**: Planning. Issue #14 is open; its ordering precondition ("do not start before v3.1.0 has shipped") was satisfied when v3.1.0 shipped end to end on 2026-12-27 (release commit `0294b34`, PR #15; the SOP was activated in `4fe70f7`). The plan is drafted from issue #14; no implementation yet.

### Updates

<!-- Ordering gate: this feat was gated on the v3.1.0 release (issue #14); the gate is satisfied: v3.1.0 shipped 2026-12-27. -->

#### 2026-12-28 00:01:17.952+01:00 - Created

Plan drafted from issue #14 after the ordering precondition was satisfied (v3.1.0 shipped end to end on 2026-12-27: release commit `0294b34`, PR #15; the SOP was activated in `4fe70f7`). Status `planning`; no implementation yet. Branch and work follow the plan's Phase 100.

### Decisions Made

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27 16:48:09.000+01:00 - The skill rides a later release

Recorded when issue #14 was created: the skill is not an immediate follow-up release of v3.1.0 — it ships with v3.2.0 or the next feature batch, so v3.1.0 stays the machinery's first pure consumer run.

#### 2026-12-27 14:38:03.964+01:00 - Branch named exactly like the feat folder id

Recorded in the release SOP's Definitions at SOP creation (the SpecMgr feat-167 attribution lesson) and adopted by issue #14: the implementation branch is named exactly like the feat folder id (`feat-14-release-process-skill`), so commits and PRs attribute to the feat unambiguously.

### Related PRs / Commits

- Issue #14: tracking issue for this feature (open).
- PR #13 / merge commit `c1acba2`: feat-10-release-process — the machinery this skill complements; the source pattern.
- PR #15 / release commit `0294b34`: the v3.1.0 release that satisfied this feat's ordering precondition.
- Commit `4fe70f7`: the release SOP activated after v3.1.0.

### More Information

- SpecMgr precedent: `biz.dfch.SpecMgr/.opencode/{command,skill}/` (the skill+command pairs: `refine-feature`, `repair`, `review-feature`, `translation-status`).
- AGENTS.md sections: "Harness bundle" (count-pin trap), "Release process", "Cut a release".
- feat-10 plan: `.specmgr/feat/feat-10-release-process/README.md` — note: this document currently fails specmgr parsing (a raw HTML `<v>` token at line 138, per `list_feat`); it may need a repair before specmgr tools can traverse it as a reference.
