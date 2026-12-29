---
classification: null
created: '2026-12-29T22:23:05.804+01:00'
id: feat-26-ste100-reviewer
status: planning
type: feat
updated: '2026-12-29T22:23:05.804+01:00'
version: 1.0.0
---

# Feature: ASD-STE100 reviewer (agent + skill + command) and /ste100-rewrite command (harness bundle 4 -> 8)

## Plan

### Overview

The harness bundle (`asdste100://harness-bundle`) carries 4 files: `agent/ste100-rewrite.md`, `command/release.md`, `skill/release-process/SKILL.md`, `skill/ste100-rewrite/SKILL.md`. The ASD-STE100 content is rewrite-oriented: the `ste100-rewrite` skill has a CHECK mode, but it reports only violations (rule ID, offending text, compliant rewrite) and gives no evidence for conformant usage. No command exists to start an STE100 rewrite manually; the skill depends on trigger words and defaults to pragmatic mode.

This feature adds an **ASD-STE100 Reviewer** (skill + read-only subagent + command) that reports which parts of a text or document do and do not conform to ASD-STE100 Issue 9 and why, citing rules for permitted and rejected word usage and for kept, broken, and not-applicable rules. It also adds a **`/ste100-rewrite` command** to start a rewrite manually. The bundle grows 4 -> 8 files. Tracking issue: #26.

### Requirements

- REQ-001: A skill exists at `.opencode/skill/ste100-review/SKILL.md` with a trigger-quality `description` (review/check/audit/"does this conform to STE100" scenarios, clearly distinct from the `ste100-rewrite` skill's rewrite triggers). It defines the review method and the report contract and does not rewrite the text.
- REQ-002: The review report gives, for each word or term in scope, a verdict with its rule citation: permitted (approved dictionary word with matching part of speech and meaning, R1.1-R1.3; technical noun or technical verb, R1.5/R1.6/R1.12, with justification) or rejected (rejected dictionary word with its MCP alternatives; approved word used with a wrong part of speech or meaning; technical noun used as a verb, R1.7; technical verb used as a noun, R1.13; ...), or unresolved (human review).
- REQ-003: The review report gives a verdict for each of the 53 numbered rules (`type_ == "rule"` from `rules_overview`): kept (with evidence), broken (location, reason, suggested fix), or not applicable (reason). GR-* recommendations are listed separately and labeled "recommendation", never "rule". Only rule IDs from the MCP-cached ruleset are cited.
- REQ-004: A read-only subagent exists at `.opencode/agent/ste100-review.md` (`mode: subagent`, `edit: deny`, `bash: deny`) that runs the review in an isolated context (large documents, batch reviews). It references the `ste100-review` skill for the method instead of duplicating it, following the `ste100-rewrite` agent pattern.
- REQ-005: A command exists at `.opencode/command/ste100-review.md` that accepts inline text or a file path via `$ARGUMENTS` and runs the review.
- REQ-006: A command exists at `.opencode/command/ste100-rewrite.md` that accepts inline text or a file path via `$ARGUMENTS`, runs the `ste100-rewrite` skill (strict mode by default), and asks before it writes back to a file.
- REQ-007: The `ste100-rewrite` skill's CHECK mode defers to the reviewer (one check format); the cross-references in the `ste100-rewrite` skill and agent are updated.
- REQ-008: The harness bundle carries 8 files after regeneration (`uv run --frozen asdste100-mcp harness-bundle`); `test_file_count_pin` in `tests/test_harness_bundle.py` is updated in the same commit; the `asdste100-harness-bundle` pre-commit hook, the CI parity step, and the test suite are green.
- REQ-009: README "Installing the harness files", AGENTS.md (Harness bundle / count pin mentions), and the CHANGELOG `[Unreleased]` section are synced to the eight-file bundle.
- REQ-010: Repo conventions hold: branch named exactly `feat-26-ste100-reviewer`; plan per the feat-numbering convention; gates green (ruff format/check, unittest on Python 3.11-3.14, harness-bundle parity; pylint advisory); PR into `dev`; feat closed out to `status: done` after the merge.

### Acceptance Criteria

- [ ] ACC-001: for REQ-001 -- `.opencode/skill/ste100-review/SKILL.md` exists; its `description` covers the review trigger scenarios and does not overlap the `ste100-rewrite` rewrite triggers (scenario checklist or `skill-creator` evals).
- [ ] ACC-002: for REQ-002/REQ-003 -- a review of a sample text (fixture) shows permitted and rejected word verdicts with rule citations, and a 53-rule matrix with kept/broken/not-applicable verdicts; GR-* items are listed separately; no cited rule ID is outside the `type_ == "rule"` set.
- [ ] ACC-003: for REQ-004 -- `.opencode/agent/ste100-review.md` exists with `mode: subagent`, `edit: deny`, `bash: deny` and references the skill instead of duplicating it.
- [ ] ACC-004: for REQ-005/REQ-006 -- `/ste100-review` and `/ste100-rewrite` work with inline text and with a file path; `/ste100-rewrite` does not write to a file without confirmation.
- [ ] ACC-005: for REQ-007 -- the `ste100-rewrite` skill's CHECK mode points to the reviewer; cross-references are consistent.
- [ ] ACC-006: for REQ-008 -- the bundle carries 8 files; the count pin is updated in the same commit; the pre-commit hook, the CI parity step, and the test suite are green.
- [ ] ACC-007: for REQ-009 -- README, AGENTS.md, and CHANGELOG `[Unreleased]` reflect the eight-file bundle.
- [ ] ACC-008: for REQ-010 -- all gates green; PR CI green on all four legs; PR targets `dev`; feat closed out and issue #26 closed after the merge.

### Scope

#### Included

- New skill `ste100-review`, new subagent `ste100-review`, new commands `ste100-review` and `ste100-rewrite`.
- CHECK-mode deferral and cross-reference updates in the `ste100-rewrite` skill and agent.
- Bundle regeneration (4 -> 8) and the count pin in the same commit.
- README, AGENTS.md, CHANGELOG sync.

#### Explicitly Out Of Scope

- Changes to the MCP server code, tools, resources, the bundle generator, or the `asdste100://harness-bundle` resource.
- Changes to the rewrite method of the `ste100-rewrite` skill/agent beyond the CHECK-mode deferral and cross-references.
- An automated (code) STE100 checker; the reviewer is prompt + MCP-tool based.
- Cutting a release.

### Dependencies

#### Depends On

- FEAT feat-3-agent-harness-bundle: the harness bundle mechanism and the `ste100-rewrite` skill + agent (done).
- FEAT feat-14-release-process-skill: precedent for a skill + command pair and the count-pin update (done).

### Design Notes

Reuse, do not duplicate:

- `ste100-rewrite` skill: rule catalog, Rule ID Discipline, part-of-speech rulings, untouchables, text classification, error handling.
- `ste100-rewrite` agent: Phase 1 (context loading) and Phase 2a-2c (classification, vocabulary scan, segmentation); the reviewer drops Phase 3 (rewrite loop).
- MCP tools: `rules_overview(type_="rule", brief=False)` for the 53-rule matrix; `rules_examples(id_=...)` for rule text to justify verdicts; `word_find_many` (25 terms per call; not used by the existing skill/agent) for a full-document vocabulary scan; `word_find`/`word_fuzzy` as fallback.
- `.opencode/command/release.md` as the command format template.

Open questions for refinement:

- Where does the shared method live: the reviewer skill only (agent references it), or a split between skill (method) and agent (tool-orchestration sequence) as in `ste100-rewrite`?
- Word-table granularity: every token, unique terms only, or only content words (exclude articles/untouchables)? Report size for large documents.
- Evidence for "kept" rules: one example per rule, or per passage? How to keep the report readable.
- Does `/ste100-review` run in the main session or delegate to the subagent (`agent:`/`subtask: true` in OpenCode command frontmatter), and when?
- `/ste100-rewrite`: flag for pragmatic mode; optional post-rewrite review via the reviewer.
- Output: report in chat only, or optionally written to a file?
- How to verify ACC-002 (manual fixture review vs. recorded walkthrough as in feat-3).
- Claude Code compatibility of commands/agents (plural directory names, permission model) as covered by the bundle install protocol.

### Related Decisions

- None yet.

### Task List

#### Phase 100: Reviewer skill

- [ ] Task 100.100: Draft `.opencode/skill/ste100-review/SKILL.md` -- frontmatter per the `ste100-rewrite` precedent (`name`, `description`, `license`, `compatibility`, `metadata.version`), review method, report contract (word verdicts, 53-rule matrix, GR-* section, unresolved issues).
- [ ] Task 100.110: Verify the `description` against the trigger-scenario checklist and against overlap with the `ste100-rewrite` triggers.

#### Phase 110: Reviewer subagent

- [ ] Task 110.100: Draft `.opencode/agent/ste100-review.md` (`mode: subagent`, `edit: deny`, `bash: deny`), tool-orchestration sequence, references to the skill.

#### Phase 120: Commands

- [ ] Task 120.100: Draft `.opencode/command/ste100-review.md` (inline text or file path).
- [ ] Task 120.110: Draft `.opencode/command/ste100-rewrite.md` (inline text or file path, strict default, confirm before write-back).

#### Phase 130: ste100-rewrite alignment

- [ ] Task 130.100: Make the `ste100-rewrite` skill's CHECK mode defer to the reviewer; update cross-references in the `ste100-rewrite` skill and agent.

#### Phase 140: Bundle and count pin

- [ ] Task 140.100: Regenerate the harness bundle (4 -> 8 files).
- [ ] Task 140.110: Update `test_file_count_pin` (ordered path list, docstrings, count) in the same commit as the regenerated bundle.

#### Phase 150: Docs and verification

- [ ] Task 150.100: Sync README "Installing the harness files", AGENTS.md, CHANGELOG `[Unreleased]`.
- [ ] Task 150.110: Run a sample review and a sample rewrite (inline text and file path) and record the evidence.
- [ ] Task 150.120: Run the gates (ruff format/check, unittest 3.11-3.14, bundle parity; pylint advisory).

## Progress

### Current Status

**As of 2026-12-29**: Plan created from issue #26; in refinement. Implementation has not started.

### Blockers

- None.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-29 22:22:36.983+01:00 - Created

Plan created from issue #26 on branch `feat-26-ste100-reviewer` (worktree). Refinement comes before implementation.

### Decisions Made

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-29 22:22:36.983+01:00 - Reviewer subagent in scope now

The reviewer subagent ships in this feature, not as a later follow-up (user decision).

### Related PRs / Commits

- Issue #26.

### More Information

None.
