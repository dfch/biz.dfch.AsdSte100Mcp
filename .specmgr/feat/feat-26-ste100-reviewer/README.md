---
classification: null
created: '2026-12-29T22:23:05.804+01:00'
id: feat-26-ste100-reviewer
status: planning
type: feat
updated: '2026-12-29T22:46:19.780+01:00'
version: 1.0.0
---

# Feature: ASD-STE100 reviewer (agent + skill + command) and /ste100-rewrite command (harness bundle 4 -> 8)

## Plan

### Overview

The harness bundle (`asdste100://harness-bundle`) carries 4 files: `agent/ste100-rewrite.md`, `command/release.md`, `skill/release-process/SKILL.md`, `skill/ste100-rewrite/SKILL.md`. The ASD-STE100 content is rewrite-oriented: the `ste100-rewrite` skill has a CHECK mode, but it reports only violations (rule ID, offending text, compliant rewrite) and gives no evidence for conformant usage. No command exists to start an STE100 rewrite manually; the skill depends on trigger words and defaults to pragmatic mode.

This feature adds an **ASD-STE100 Reviewer** (skill + read-only subagent + command) that reports which parts of a text or document do and do not conform to ASD-STE100 Issue 9 and why, citing rules for permitted and rejected word usage and for kept, broken, and not-applicable rules. It also adds a **`/ste100-rewrite` command** to start a rewrite manually. The rewrite skill, command, and agent accept the review of a previous agent as input, so review -> rewrite -> review is a closed loop. The bundle grows 4 -> 8 files. Tracking issue: #26.

### Requirements

- REQ-001: A skill exists at `.opencode/skill/ste100-review/SKILL.md` with a trigger-quality `description` (review/check/audit/"does this conform to STE100"/"is this STE" scenarios, clearly distinct from the `ste100-rewrite` skill's rewrite triggers). It defines the review method and the report contract and does not rewrite the text.
- REQ-002: The review report gives, for each word or term in scope, a verdict with its rule citation: permitted (approved dictionary word with matching part of speech, meaning, and approved form, R1.1-R1.4; technical noun or technical verb, R1.5/R1.6/R1.8/R1.12, with justification), rejected (rejected dictionary word with its MCP alternatives; approved word with a wrong part of speech, meaning, or form; technical noun used as a verb, R1.7; technical verb used as a noun, R1.13; ...), or unresolved (human review, with `word_fuzzy`/`word_synonym` suggestions). Lookup rules:
  - Each token is reduced to its base form before lookup; exact-headword lookup (`word_find`/`word_find_many`) does not match inflections (`removed`, `valves` return nothing). The inflected form is checked against the matched entry's `spellings` (R1.4 evidence).
  - Source precedence: `STE100:9` dictionary entries decide R1.1-R1.4. An approved entry from another source (e.g. `RFC:2119`, `GOOGLE:2026`, `CPRE:EN-202608`, `EARS:2011`; `type_` TN/TV) counts only as R1.5/R1.6/R1.8/R1.12 justification, never as an override of a rejected `STE100:9` entry (e.g. `should` stays rejected). The report shows `source` (and `category` for TN/TV) for every verdict.
  - Every in-scope word gets a verdict: the reviewer overrides the "~100 words, flagged words only" lookup limit of the `ste100-rewrite` Phase 2b and bounds the cost with `word_find_many` (25 terms per call) over de-duplicated base forms.
- REQ-003: The review report gives a verdict for each rule that `rules_overview(type_="rule")` returns (53 with the built-in ruleset; the list is read live, not hard-coded, because `--rules-file` and `ASDSTE100_MCP_USE_STE100_RULES` change it): kept (with evidence), broken (location, reason, suggested fix), or not applicable (reason). Specifics:
  - The `*.0` information blocks (R4.0, R6.0, R7.0, R8.0; `type_ == "information"`) never get a verdict.
  - GR-1 to GR-8 are listed separately as followed / not followed and labeled "recommendation", never "rule"; GR-0 (section introduction) is not listed.
  - "Not applicable" for text-type rules is decided per passage type: R5.x only for procedural passages, R6.x only for descriptive passages, R7.x only where safety instructions are present.
  - Each rule has a fixed scope: document-level (e.g. R1.11, R4.3, R6.4-R6.6, R9.4) or per-sentence/per-passage (e.g. R5.1, R6.3, R8.1); the report contract lists the scope per rule.
  - Verdicts cite the rule `name` from `rules_overview` (and `rules_examples` where needed), not the paraphrased rule catalog in the `ste100-rewrite` skill. Only rule IDs from the MCP-cached ruleset are cited.
- REQ-004: A read-only subagent exists at `.opencode/agent/ste100-review.md` (`mode: subagent`, `edit: deny`, `bash: deny`) that runs the review in an isolated context (large documents, batch reviews). It holds only the tool-orchestration sequence and references the `ste100-review` skill for the method. It loads the skill through the harness skill tool, or uses the skill text passed in the caller's prompt; if neither is available, it states that and stops instead of improvising a method.
- REQ-005: A command exists at `.opencode/command/ste100-review.md` that accepts inline text or a file path via `$ARGUMENTS`. It delegates to the `ste100-review` subagent by default (`agent: ste100-review`, `subtask: true`); if the subagent is not installed, it runs the `ste100-review` skill in the main session.
- REQ-006: A command exists at `.opencode/command/ste100-rewrite.md` that accepts inline text or a file path via `$ARGUMENTS` and runs the `ste100-rewrite` skill in the main session (never through the read-only `ste100-rewrite` subagent, which cannot write back). Strict mode is the default, a deliberate override of the skill's "when in doubt, use pragmatic" rule because the user asked for STE100 explicitly; `--pragmatic` selects pragmatic mode. `--review` hands the result to `ste100-review` after the rewrite. It shows a diff and asks before it writes back to a file.
- REQ-007: The `ste100-rewrite` skill's CHECK mode defers to the `ste100-review` skill and keeps a short fallback ("if `ste100-review` is not available, list violations as before"), so the skill stays self-sufficient for partial or hand-ported installs. Cross-references in the `ste100-rewrite` skill and agent are updated:
  - the skill's strict-mode trigger "explicitly requests an audit" is reworded so it no longer overlaps the reviewer triggers;
  - the agent's `description` ("compliance rewrites and audits") no longer claims audits;
  - the two stale references to `ste100-agent.md` point to `agent/ste100-rewrite.md`;
  - the MCP tool lists name `word_find_many`;
  - the Phase 2b reuse note matches REQ-002 (base form, source precedence).
- REQ-008: The harness bundle carries 8 files after regeneration (`uv run --frozen asdste100-mcp harness-bundle`); `tests/test_harness_bundle.py` is updated in the same commit (module docstring, `test_file_count_pin` docstring, and the sorted 8-path list); the `asdste100-harness-bundle` pre-commit hook, the CI parity step, and the test suite are green. No tooling, eval, or fixture file lives under `.opencode/` (the generator bundles every `*.md` under `.opencode/skill/` recursively).
- REQ-009: Docs are synced to the eight-file bundle:
  - README "Installing the harness files": the "What gets installed" list, and the "Manual / Claude Code path" paragraph extended to `.claude/commands/` and `.claude/skills/` (OpenCode-only frontmatter `mode`, `permission`, `agent`, `subtask` is translated by hand);
  - AGENTS.md: the `/release` bullet's "count pin 4" becomes 8, and the "Harness bundle" section gets a bullet that lists the ste100 harness content (both skills, both agents, both commands);
  - CHANGELOG `[Unreleased]`: `### Added` (reviewer skill, reviewer subagent, `/ste100-review`, `/ste100-rewrite`, review input for rewrite) and `### Changed` (CHECK-mode deferral).
- REQ-010: Repo conventions hold: branch named exactly `feat-26-ste100-reviewer`; plan per the feat-numbering convention; gates green (ruff format/check, unittest on Python 3.11-3.14, harness-bundle parity; pylint advisory); PR into `dev`; a `feat-reviewer` pass; feat closed out to `status: done` after the merge; issue #26 closed.
- REQ-011: The `ste100-rewrite` skill, the `ste100-rewrite` agent, and the `/ste100-rewrite` command accept the review of a previous agent as input (a `ste100-review` report, or a free-form review from another agent):
  - Input: the command takes `--review <path>` or uses a review earlier in the conversation; the agent takes the review in the caller's prompt; the skill documents both.
  - The review is evidence, not authority: each finding is re-checked against the text and the MCP data before it is acted on (it can be stale, wrong, or produced by another model).
  - Staleness: if the review's text fingerprint (REQ-012) does not match the input text, the rewrite says so and re-checks every finding; findings whose quoted span is no longer in the text are reported as "not reproducible".
  - Output: a disposition table with one row per review finding ID: fixed, kept-with-reason (the finding is wrong or not applicable), or not reproducible. Then the usual rewrite output and self-check.
  - A free-form review without finding IDs is accepted best-effort: the rewrite assigns its own IDs and quotes the finding text.
- REQ-012: The review report is consumable by the rewrite (REQ-011): every broken-rule and rejected/unresolved-word finding carries a stable finding ID, the rule ID, the quoted span, and the location (passage/sentence index); the report header carries the text fingerprint (sha256 of the reviewed text when the reviewer can compute it, otherwise the first and last sentence plus the word count) and the ruleset size.

### Acceptance Criteria

- [ ] ACC-001: for REQ-001 -- `.opencode/skill/ste100-review/SKILL.md` exists; its `description` routes these phrases to `ste100-review`: review, check, audit, "does this conform", "is this STE"; and leaves these with `ste100-rewrite`: rewrite, de-slop, make readable (checklist recorded).
- [ ] ACC-002: for REQ-002/REQ-003 -- a recorded review walkthrough under `tests/fixtures/ste100-review/` over a fixed sample text that contains at least: `check` used as a verb, `removed`, `should`, a technical noun, a sentence over 20 words, a passive, and a semicolon. The walkthrough shows: `removed` permitted via REMOVE + `spellings` (R1.4); `check` (verb) and `should` rejected with `STE100:9` as source; one rule-matrix row per entry `rules_overview(type_="rule")` returns (53 with the built-in ruleset); no `*.0` verdict; GR-1 to GR-8 separate; every cited ID is in the `type_ == "rule"` set.
- [ ] ACC-003: for REQ-004 -- `.opencode/agent/ste100-review.md` exists with `mode: subagent`, `edit: deny`, `bash: deny`, references the skill instead of duplicating it, and states the skill-unavailable behavior.
- [ ] ACC-004: for REQ-005/REQ-006 -- `/ste100-review` and `/ste100-rewrite` work with inline text and with a file path; `/ste100-review` delegates to the subagent; `/ste100-rewrite` defaults to strict, honors `--pragmatic` and `--review`, and does not write to a file without confirmation.
- [ ] ACC-005: for REQ-007 -- the CHECK mode points to the reviewer and keeps the fallback; each listed cross-reference fix is present; no rewrite trigger overlaps the ACC-001 review phrases.
- [ ] ACC-006: for REQ-008 -- the bundle carries 8 files; the test docstrings and the 8-path list are updated in the same commit; the pre-commit hook, the CI parity step, and the test suite are green; `git ls-files .opencode/` lists exactly the 8 bundled files.
- [ ] ACC-007: for REQ-009 -- README (both paragraphs), AGENTS.md (count and content bullet), and CHANGELOG `[Unreleased]` (`Added` + `Changed`) reflect the eight-file bundle.
- [ ] ACC-008: for REQ-010 -- all gates green; PR CI green on all four legs; PR targets `dev`; `feat-reviewer` pass done; feat closed out and issue #26 closed after the merge.
- [ ] ACC-009: for REQ-011 -- a recorded walkthrough under `tests/fixtures/ste100-review/` feeds the ACC-002 review into `/ste100-rewrite --review`: the disposition table has one row per finding ID; at least one deliberately wrong finding (added by hand to the review) is kept-with-reason; a review of a changed text triggers the staleness note; a free-form review is accepted best-effort.
- [ ] ACC-010: for REQ-012 -- the ACC-002 report carries the fingerprint, the ruleset size, and a finding ID, rule ID, quoted span, and location for every broken-rule and rejected/unresolved-word finding.

### Scope

#### Included

- New skill `ste100-review`, new subagent `ste100-review`, new commands `ste100-review` and `ste100-rewrite`.
- Review-as-input for the `ste100-rewrite` skill, agent, and command (REQ-011), and the consumable report contract (REQ-012).
- CHECK-mode deferral (with fallback) and cross-reference updates in the `ste100-rewrite` skill and agent.
- Bundle regeneration (4 -> 8) and the test pin in the same commit.
- README, AGENTS.md, CHANGELOG sync.
- Walkthrough fixtures under `tests/fixtures/ste100-review/`.

#### Explicitly Out Of Scope

- Changes to the MCP server code, tools, resources, the bundle generator and its INSTRUCTIONS, or the `asdste100://harness-bundle` resource.
- Changes to the rewrite method of the `ste100-rewrite` skill/agent beyond REQ-007 and REQ-011.
- An automated (code) STE100 checker; the reviewer is prompt + MCP-tool based.
- Updating the sha256 values in the feat-3 walkthrough fixture `tests/fixtures/harness-bundle/e2e-install-walkthrough.md`: it is a dated record, not a test, and stays as-is on purpose although Phase 130 changes both `ste100-rewrite` files.
- Cutting a release.

### Dependencies

#### Depends On

- FEAT feat-3-agent-harness-bundle: the harness bundle mechanism and the `ste100-rewrite` skill + agent (done).
- FEAT feat-14-release-process-skill: precedent for a skill + command pair and the count-pin update (done).

### Design Notes

Reuse, do not duplicate:

- `ste100-rewrite` skill: Rule ID Discipline, part-of-speech rulings, untouchables, text classification, error handling. Its rule catalog is a paraphrase and serves only as working guidance (REQ-003).
- `ste100-rewrite` agent: Phase 1 (context loading) and Phase 2a-2c (classification, vocabulary scan, segmentation), with the REQ-002 changes (base form, source precedence, no ~100-word limit); the reviewer drops Phase 3 (rewrite loop).
- MCP tools: `rules_overview(type_="rule", brief=False)` for the rule matrix; `rules_examples(id_=...)` for rule text; `word_find_many` for the vocabulary scan; `word_find`, `word_fuzzy`, `word_synonym` for single lookups and suggestions.
- `.opencode/command/release.md` as the command format template.
- TXT f2adf7d9-20f1-4695-bb70-2416b1f02169 (ASD-STE100 rewrite skill: design rationale and trade-offs) for the skill/agent split.

Resolved questions (from refinement, 2026-12-29):

1. Method location: split like `ste100-rewrite`. The skill holds the method, the report contract, source precedence, and the base-form step; the agent holds only the tool-call order and points to the skill.
2. Word table: one row per unique (base form, part of speech, meaning) of content words, with its occurrences. Function words are confirmed in batch and shown as counts, plus any rejected ones. Untouchables are excluded. Rejected and unresolved rows are always listed in full. For large documents, permitted rows collapse to a count per rule, with an optional full table.
3. Evidence for kept rules: one representative example per kept rule at document level. For rules kept by absence (e.g. R8.1 semicolons, contractions), state what was checked ("0 semicolons in N sentences"). For length rules (R5.1, R6.3), give the measured maximum and average per passage type.
4. `/ste100-review` delegates to the subagent by default and falls back to the skill in the main session (REQ-005).
5. `/ste100-rewrite` runs in the main session, strict by default, with `--pragmatic` and `--review` (REQ-006).
6. Output: chat by default. An optional output path is written only by the main session and only after confirmation (the subagent cannot edit).
7. ACC-002/ACC-009 verification: recorded walkthroughs under `tests/fixtures/ste100-review/`, following the feat-3 fixture precedent.
8. Claude Code: no install-protocol change; the README manual-port paragraph covers commands and skills (REQ-009).

Review-as-input (REQ-011/REQ-012): the reviewer's output is untrusted model output for the rewrite. The rewrite re-checks each finding against the text and the MCP data, and reports a disposition per finding ID, so a wrong or stale finding cannot silently change the text.

### Related Decisions

- TXT f2adf7d9-20f1-4695-bb70-2416b1f02169: ASD-STE100 rewrite skill design rationale (skill/agent split precedent).

### Task List

#### Phase 100: Reviewer skill

- [ ] Task 100.100: Draft `.opencode/skill/ste100-review/SKILL.md` -- frontmatter per the `ste100-rewrite` precedent (`name`, `description`, `license`, `compatibility`, `metadata.version`), review method (base-form step, source precedence, full-scope `word_find_many` scan, per-passage-type applicability), report contract (word table, live rule matrix with scope per rule, GR-1 to GR-8 section, unresolved issues, finding IDs, fingerprint).
- [ ] Task 100.110: Verify the `description` against the ACC-001 phrase checklist; no eval scaffolding under `.opencode/`.

#### Phase 110: Reviewer subagent

- [ ] Task 110.100: Draft `.opencode/agent/ste100-review.md` (`mode: subagent`, `edit: deny`, `bash: deny`), tool-orchestration sequence, skill loading and skill-unavailable behavior.

#### Phase 120: Commands

- [ ] Task 120.100: Draft `.opencode/command/ste100-review.md` (inline text or file path, subagent delegation with main-session fallback).
- [ ] Task 120.110: Draft `.opencode/command/ste100-rewrite.md` (inline text or file path, main session, strict default, `--pragmatic`, `--review`, `--review <path>` input, diff + confirm before write-back).

#### Phase 130: ste100-rewrite alignment

- [ ] Task 130.100: Make the `ste100-rewrite` skill's CHECK mode defer to the reviewer with the fallback; apply the REQ-007 cross-reference fixes in the skill and agent.
- [ ] Task 130.110: Add review-as-input (REQ-011) to the `ste100-rewrite` skill: input forms, re-check, staleness, disposition table, free-form reviews.
- [ ] Task 130.120: Add review-as-input (REQ-011) to the `ste100-rewrite` agent (review in the caller's prompt; disposition table in its report).

#### Phase 140: Bundle and test pin

- [ ] Task 140.100: Regenerate the harness bundle (4 -> 8 files).
- [ ] Task 140.110: In the same commit, update `tests/test_harness_bundle.py`: the module docstring, the `test_file_count_pin` docstring, and the sorted path list `agent/ste100-review.md`, `agent/ste100-rewrite.md`, `command/release.md`, `command/ste100-review.md`, `command/ste100-rewrite.md`, `skill/release-process/SKILL.md`, `skill/ste100-review/SKILL.md`, `skill/ste100-rewrite/SKILL.md`.

#### Phase 150: Docs and verification

- [ ] Task 150.100: Sync README (What gets installed; Manual / Claude Code path), AGENTS.md (count 8; ste100 harness content bullet), CHANGELOG `[Unreleased]` (`Added`, `Changed`).
- [ ] Task 150.110: Record the review walkthrough (ACC-002, ACC-010) under `tests/fixtures/ste100-review/`.
- [ ] Task 150.115: Record the review-as-input rewrite walkthrough (ACC-009) under `tests/fixtures/ste100-review/`.
- [ ] Task 150.120: Run the gates (ruff format/check, unittest 3.11-3.14, bundle parity; pylint advisory).

#### Phase 160: PR, review, closeout

- [ ] Task 160.100: Push the branch and open the PR into `dev`; CI green on all four legs.
- [ ] Task 160.110: Run a `feat-reviewer` pass and address its findings.
- [ ] Task 160.120: After the merge, close out the feat to `status: done` and close issue #26.

## Progress

### Current Status

**As of 2026-12-29**: Plan refined (refinement findings E1-E3, G1-G8, D1-D5, I1-I6 applied; open questions resolved) and extended with review-as-input for the rewrite (REQ-011/REQ-012). Implementation has not started.

### Blockers

- None.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-29 22:45:10.400+01:00 - Refinement applied

Applied the `feat-refiner` findings: base-form lookup and R1.4 (E1), source precedence (E2), no ~100-word limit (E3), the full REQ-007 cross-reference list (G1), CHECK fallback (G2), Phase 160 and issue closure (G3), no fixtures under `.opencode/` (G4), GR-0 / `*.0` / per-passage-type applicability (G5), rule scope (G6), Claude Code manual-port docs (G7), CHANGELOG categories (G8), exact AGENTS.md places (D1), live rule count (D2), strict-default override (D3), MCP rule text over the catalog (D4), feat-3 fixture left as-is (D5), and I1-I6. The open questions became resolved questions in Design Notes. Added REQ-011/REQ-012 (rewrite accepts a previous agent's review; consumable report contract) with ACC-009/ACC-010 and Tasks 130.110, 130.120, 150.115 (user request).

#### 2026-12-29 22:22:36.983+01:00 - Created

Plan created from issue #26 on branch `feat-26-ste100-reviewer` (worktree). Refinement comes before implementation.

### Decisions Made

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-29 22:45:10.400+01:00 - Rewrite accepts a previous agent's review

The `ste100-rewrite` skill, agent, and command accept a review from a previous agent as input (user decision). The review is evidence, not authority: each finding is re-checked and gets a disposition. The reviewer's report carries stable finding IDs and a text fingerprint so the rewrite can consume it.

#### 2026-12-29 22:45:10.400+01:00 - Refinement findings and open questions adopted

All refinement findings and the recommended answers to the eight open questions are adopted (user decision); see Design Notes, "Resolved questions".

#### 2026-12-29 22:22:36.983+01:00 - Reviewer subagent in scope now

The reviewer subagent ships in this feature, not as a later follow-up (user decision).

### Related PRs / Commits

- Issue #26.
- 2b748b8: initial plan.

### More Information

None.
