---
classification: null
created: '2026-12-29T22:23:05.804+01:00'
id: feat-26-ste100-reviewer
status: planning
type: feat
updated: '2026-12-29T22:59:11.618+01:00'
version: 1.0.0
---

# Feature: ASD-STE100 reviewer (agent + skill + command) and /ste100-rewrite command (harness bundle 4 -> 8)

## Plan

### Overview

The harness bundle (`asdste100://harness-bundle`) carries 4 files: `agent/ste100-rewrite.md`, `command/release.md`, `skill/release-process/SKILL.md`, `skill/ste100-rewrite/SKILL.md`. The ASD-STE100 content is rewrite-oriented: the `ste100-rewrite` skill has a CHECK mode, but it reports only violations (rule ID, offending text, compliant rewrite) and gives no evidence for conformant usage. No command exists to start an STE100 rewrite manually; the skill depends on trigger words and defaults to pragmatic mode.

This feature adds an **ASD-STE100 Reviewer** (skill + read-only subagent + command) that reports which parts of a text or document do and do not conform to ASD-STE100 Issue 9 and why, citing rules for permitted and rejected word usage and for kept, broken, and not-applicable rules. It also adds a **`/ste100-rewrite` command** to start a rewrite manually. The rewrite skill, command, and agent accept the review of a previous agent as input, so review -> rewrite -> review is a closed loop. The bundle grows 4 -> 8 files. Tracking issue: #26.

### Requirements

- REQ-001: A skill exists at `.opencode/skill/ste100-review/SKILL.md` with a trigger-quality `description` (review/check/audit/"does this conform to STE100"/"is this STE" scenarios, clearly distinct from the `ste100-rewrite` skill's rewrite triggers). It defines the review method and the report contract and does not rewrite the text.
- REQ-002: The review report gives, for each word or term in scope, a verdict with its rule citation: permitted (approved ASD-STE100 dictionary word with matching part of speech, meaning, and approved form, R1.1-R1.4; technical noun or technical verb, R1.5/R1.6/R1.8/R1.12, with justification), rejected (rejected ASD-STE100 word with its MCP alternatives; approved word with a wrong part of speech, meaning, or form; technical noun used as a verb, R1.7; technical verb used as a noun, R1.13; ...), or unresolved (human review, with `word_fuzzy`/`word_synonym` suggestions). Word findings use the REQ-012 finding format. Lookup rules:
  - Each token is reduced to its base form before lookup; exact-headword lookup (`word_find`/`word_find_many`) does not match inflections. The inflected form is checked against the matched entry's `spellings` (R1.4 evidence).
  - Vocabulary-agnostic: the reviewer does not know which vocabularies are loaded, and the skill/agent/command text names no specific vocabulary, word list, or source other than ASD-STE100 Issue 9. Every entry whose `source` is not ASD-STE100 Issue 9 is a technical word (technical noun or technical verb).
  - Precedence by meaning: ASD-STE100 Issue 9 entries decide R1.1-R1.4. An approved technical-word entry is a valid R1.5/R1.6/R1.12 justification only when its meaning (and any usage note on the entry) matches the usage in the text; it never makes a rejected ASD-STE100 word acceptable in the ASD-STE100 sense. A technical-word entry that is itself rejected is reported as an informational note, not as a rule verdict.
  - The report shows the `source` for every verdict.
  - Every in-scope word gets a verdict: the reviewer overrides the "~100 words, flagged words only" lookup limit of the `ste100-rewrite` Step 2b and bounds the cost with `word_find_many` (25 terms per call) over de-duplicated base forms.
- REQ-003: The review report gives a verdict for each rule that `rules_overview(type_="rule")` returns (53 with the built-in ruleset; the list is read live, not hard-coded, because `--rules-file` and `ASDSTE100_MCP_USE_STE100_RULES` change it): kept (with evidence), broken (one REQ-012 finding per occurrence), or not applicable (reason). Specifics:
  - The `*.0` information blocks (`type_ == "information"`) never get a verdict.
  - GR-1 to GR-8 are listed separately as followed / not followed and labeled "recommendation", never "rule"; each not-followed item is a REQ-012 finding; GR-0 (section introduction) is not listed.
  - "Not applicable" for text-type rules is decided per passage type: R5.x only for procedural passages, R6.x only for descriptive passages, R7.x only where safety instructions are present.
  - The report contract states, per rule, the unit that is checked (sentence, paragraph, passage, or document) and gives one verdict per rule for the whole document (e.g. R6.6 is checked per paragraph, one verdict; R9.4 is checked across the document).
  - Verdicts cite the rule `name` from `rules_overview` (and `rules_examples` where needed), not the paraphrased rule catalog in the `ste100-rewrite` skill. Only rule IDs from the MCP-cached ruleset are cited.
- REQ-004: A read-only subagent exists at `.opencode/agent/ste100-review.md` (`mode: subagent`, `edit: deny`, `bash: deny`) that runs the review in an isolated context (large documents, batch reviews). It holds only the tool-orchestration sequence (`rules_overview`, `rules_examples`, `word_find_many`, `word_find`, `word_fuzzy`, `word_synonym`) and references the `ste100-review` skill for the method. It loads the skill through the harness skill tool, or uses the skill text passed in the caller's prompt; if neither is available, it states that and stops instead of improvising a method. It returns the full report verbatim, never a summary (the rewrite needs the finding IDs and quoted spans).
- REQ-005: A command exists at `.opencode/command/ste100-review.md` that accepts inline text or a file path via `$ARGUMENTS`. It delegates to the `ste100-review` subagent by default (`agent: ste100-review`, `subtask: true`); if the subagent is not installed, it runs the `ste100-review` skill in the main session. The report goes to chat; the command offers to save it to a file, and the main session writes the file only after confirmation.
- REQ-006: A command exists at `.opencode/command/ste100-rewrite.md` that accepts inline text or a file path via `$ARGUMENTS` and runs the `ste100-rewrite` skill in the main session (never through the read-only `ste100-rewrite` subagent, which cannot write back). Flags:
  - strict mode is the default, a deliberate override of the skill's "when in doubt, use pragmatic" rule because the user asked for STE100 explicitly; `--pragmatic` selects pragmatic mode;
  - `--review-input <path>` reads a review as input (REQ-011); review input forces strict mode, because the re-check needs the MCP data and rule IDs;
  - `--then-review` hands the result to `ste100-review` after the rewrite.

  It shows a diff and asks before it writes back to a file.
- REQ-007: The `ste100-rewrite` skill's CHECK mode defers to the `ste100-review` skill and keeps a short fallback ("if `ste100-review` is not available, list violations as before"), so the skill stays self-sufficient for partial or hand-ported installs. The `ste100-rewrite` skill and agent are aligned:
  - Step 2b (vocabulary scan) in both the skill and the agent uses the REQ-002 lookup rules (base form, vocabulary-agnostic technical words, precedence by meaning), so a rewrite re-check agrees with the reviewer. The ~100-word limit stays for the rewrite's own scan; words named in review findings are always looked up.
  - Every "audit" wording moves to the reviewer: the strict-mode trigger "explicitly requests an audit" (SKILL.md "Two Modes"), "strict-mode audits delegated" (SKILL.md intro), "audits, certification preparation" (SKILL.md "Two Modes"), and the agent `description` ("compliance rewrites and audits"). The rewrite's internal "self-check pass" is not a trigger phrase and stays.
  - The two stale references to `ste100-agent.md` point to `agent/ste100-rewrite.md`.
  - The MCP tool lists name `word_find_many`.
- REQ-008: The harness bundle carries 8 files after regeneration (`uv run --frozen asdste100-mcp harness-bundle`); `tests/test_harness_bundle.py` is updated in the same commit (module docstring, `test_file_count_pin` docstring, and the sorted 8-path list); the `asdste100-harness-bundle` pre-commit hook, the CI parity step, and the test suite are green. No tooling, eval, or fixture file lives under `.opencode/` (the generator bundles every `*.md` under `.opencode/skill/` recursively).
- REQ-009: Docs are synced to the eight-file bundle:
  - README "Installing the harness files": the "What gets installed" list, and the "Manual / Claude Code path" paragraph extended to `.claude/commands/` and `.claude/skills/` (OpenCode-only frontmatter `mode`, `permission`, `agent`, `subtask` is translated by hand);
  - AGENTS.md: the `/release` bullet's "count pin 4" becomes 8, and the "Harness bundle" section gets a bullet that lists the ste100 harness content (both skills, both agents, both commands);
  - CHANGELOG `[Unreleased]`: `### Added` (reviewer skill, reviewer subagent, `/ste100-review`, `/ste100-rewrite`, review input for rewrite) and `### Changed` (CHECK-mode deferral, Step 2b alignment).
- REQ-010: Repo conventions hold: branch named exactly `feat-26-ste100-reviewer`; plan per the feat-numbering convention; gates green (ruff format/check, unittest on Python 3.11-3.14, harness-bundle parity; pylint advisory); PR into `dev`; a `feat-reviewer` pass; feat closed out to `status: done` after the merge; issue #26 closed.
- REQ-011: The `ste100-rewrite` skill, the `ste100-rewrite` agent, and the `/ste100-rewrite` command accept the review of a previous agent as input (a `ste100-review` report, or a free-form review from another agent):
  - Input: the command takes `--review-input <path>` or uses a review earlier in the conversation; the agent gets the original text (inline or as a readable path) and the review in the caller's prompt; the skill documents both.
  - The review is evidence, not authority: every finding is re-checked against the current text and the MCP data before it is acted on. A finding whose quoted span is not in the text is "not reproducible"; a finding whose rule ID is not in the local `rules_overview(type_="rule")` set fails the re-check and is "kept-with-reason".
  - Output: a disposition table with one row per finding ID: fixed, kept-with-reason (the finding is wrong or not applicable), not reproducible, or deferred to human (unresolved words and choices that need a human). Then the usual rewrite output and self-check.
  - A free-form review without finding IDs is accepted best-effort: the rewrite assigns its own IDs and quotes the finding text.
- REQ-012: One finding format, used by REQ-002, REQ-003, and REQ-011: finding ID, rule or recommendation ID, quoted span, location (passage/sentence), reason, and fix or MCP alternatives. Finding IDs are unique and unchanged within one report (format `W-NNN` for words, `R-NNN` for rules, `G-NNN` for recommendations); they are not stable across separate review runs. The quoted span is the anchor; the location is a hint only, because the rewrite can segment sentences differently.

### Acceptance Criteria

- [ ] ACC-001: for REQ-001 -- `.opencode/skill/ste100-review/SKILL.md` exists; its `description` routes these phrases to `ste100-review`: review, check, audit, "does this conform", "is this STE"; and leaves these with `ste100-rewrite`: rewrite, de-slop, make readable. The checklist is recorded in `tests/fixtures/ste100-review/trigger-checklist.md`.
- [ ] ACC-002: for REQ-002/REQ-003 -- a recorded review walkthrough under `tests/fixtures/ste100-review/` over a fixed sample text that contains at least: an approved verb in an inflected form, a word whose ASD-STE100 verb is rejected while its noun is approved (used as a verb), a word whose ASD-STE100 entry is rejected and that also has an approved technical-word entry in another meaning, a technical noun, a word inside a code block, a sentence over 20 words, a passive, and a semicolon. The walkthrough shows: the inflected verb permitted via `spellings` (R1.4); the rejected words rejected with their `source`; the technical-word entry used only when the meaning matches; one rule-matrix row per entry `rules_overview(type_="rule")` returns (53 with the built-in ruleset); no `*.0` verdict; GR-1 to GR-8 separate; every ID cited in a rule verdict or rule finding is in the `type_ == "rule"` set. The skill, agent, and command texts name no vocabulary source other than ASD-STE100 Issue 9.
- [ ] ACC-003: for REQ-004 -- `.opencode/agent/ste100-review.md` exists with `mode: subagent`, `edit: deny`, `bash: deny`, references the skill instead of duplicating it, states the skill-unavailable behavior, and requires the full report verbatim.
- [ ] ACC-004: for REQ-005/REQ-006 -- a recorded walkthrough under `tests/fixtures/ste100-review/` shows: `/ste100-review` and `/ste100-rewrite` with inline text and with a file path; `/ste100-review` delegating to the subagent, and its fallback when the subagent is not installed (tested, not assumed); the save-to-file offer; `/ste100-rewrite` strict by default, `--pragmatic`, `--review-input` forcing strict, `--then-review`, and the diff before a confirmed write-back.
- [ ] ACC-005: for REQ-007 -- the CHECK mode points to the reviewer and keeps the fallback; Step 2b in the rewrite skill and agent follows the REQ-002 lookup rules; each listed "audit" wording and cross-reference fix is present; no rewrite trigger overlaps the ACC-001 review phrases.
- [ ] ACC-006: for REQ-008 -- the bundle carries 8 files; the test docstrings and the 8-path list are updated in the same commit; the pre-commit hook, the CI parity step, and the test suite are green; `git ls-files .opencode/` lists exactly the 8 bundled files.
- [ ] ACC-007: for REQ-009 -- README (both paragraphs), AGENTS.md (count and content bullet), and CHANGELOG `[Unreleased]` (`Added` + `Changed`) reflect the eight-file bundle.
- [ ] ACC-008: for REQ-010 -- all gates green; PR CI green on all four legs; PR targets `dev`; `feat-reviewer` pass done; feat closed out and issue #26 closed after the merge.
- [ ] ACC-009: for REQ-011 -- a recorded walkthrough under `tests/fixtures/ste100-review/` feeds the ACC-002 review into `/ste100-rewrite --review-input` and, separately, into the `ste100-rewrite` agent (text + review in the prompt). Each shows one disposition row per finding ID. A finding added by hand that flags the word inside the code block is kept-with-reason (untouchables). A finding whose quoted span was edited out of the text is not reproducible. An unresolved word is deferred to human. A free-form review gets one row per finding with a rewrite-assigned ID and the quoted finding text.
- [ ] ACC-010: for REQ-012 -- every finding in the ACC-002 report has an ID in the `W-`/`R-`/`G-` format, unique within the report, plus the rule or recommendation ID, quoted span, location, reason, and fix or alternatives.

### Scope

#### Included

- New skill `ste100-review`, new subagent `ste100-review`, new commands `ste100-review` and `ste100-rewrite`.
- Review-as-input for the `ste100-rewrite` skill, agent, and command (REQ-011), and the shared finding format (REQ-012).
- CHECK-mode deferral (with fallback), Step 2b alignment, "audit" wording, and cross-reference updates in the `ste100-rewrite` skill and agent (REQ-007).
- Bundle regeneration (4 -> 8) and the test pin in the same commit.
- README, AGENTS.md, CHANGELOG sync.
- Walkthrough fixtures and the trigger checklist under `tests/fixtures/ste100-review/`.

#### Explicitly Out Of Scope

- Changes to the MCP server code, tools, resources, the bundle generator and its INSTRUCTIONS, or the `asdste100://harness-bundle` resource.
- Changes to the rewrite method of the `ste100-rewrite` skill/agent beyond REQ-007 and REQ-011.
- Naming or depending on specific loaded vocabularies, word lists, or sources other than ASD-STE100 Issue 9 in the skill/agent/command texts.
- A text fingerprint (hash or word count) or a document-level staleness check: the quoted span per finding plus the mandatory re-check (REQ-011) cover a stale review.
- An automated (code) STE100 checker; the reviewer is prompt + MCP-tool based.
- Updating the TXT f2adf7d9-20f1-4695-bb70-2416b1f02169 (its "audits" wording and the `ste100-agent.md` name): it is a design rationale record.
- Updating the sha256 values in the feat-3 walkthrough fixture `tests/fixtures/harness-bundle/e2e-install-walkthrough.md`: it is a dated record, not a test, and stays as-is on purpose although Phase 130 changes both `ste100-rewrite` files.
- Cutting a release.

### Dependencies

#### Depends On

- FEAT feat-3-agent-harness-bundle: the harness bundle mechanism and the `ste100-rewrite` skill + agent (done).
- FEAT feat-14-release-process-skill: precedent for a skill + command pair and the count-pin update (done).

### Design Notes

Reuse, do not duplicate:

- `ste100-rewrite` skill: Rule ID Discipline, part-of-speech rulings, untouchables, text classification, error handling. Its rule catalog is a paraphrase and serves only as working guidance (REQ-003).
- `ste100-rewrite` agent: Phase 1 (context loading) and Phase 2a-2c (classification, vocabulary scan, segmentation), with the REQ-002 changes (base form, vocabulary-agnostic technical words, precedence by meaning, no ~100-word limit); the reviewer drops Phase 3 (rewrite loop).
- MCP tools: `rules_overview(type_="rule", brief=False)` for the rule matrix; `rules_examples(id_=...)` for rule text; `word_find_many` for the vocabulary scan; `word_find`, `word_fuzzy`, `word_synonym` for single lookups and suggestions.
- `.opencode/command/release.md` as the command format template. No command in the repo uses `agent:`/`subtask:` yet; the fallback is verified in ACC-004.
- TXT f2adf7d9-20f1-4695-bb70-2416b1f02169 (ASD-STE100 rewrite skill: design rationale and trade-offs) for the skill/agent split.

Vocabulary-agnostic design (REQ-002): the vocabularies loaded into the MCP server are deployment-specific (`--file`, `ASDSTE100_MCP_USE_STE100_TECHNICAL_WORDS`). The skill/agent/command texts therefore state rules, not word lists: ASD-STE100 Issue 9 entries are the dictionary; every other entry is a technical word whose meaning and usage note decide whether it justifies a use under R1.5/R1.6/R1.12. Test fixtures may use concrete words, because they record a run against a known data set.

Resolved questions (from refinement, 2026-12-29):

1. Method location: split like `ste100-rewrite`. The skill holds the method, the report contract, the lookup rules, and the base-form step; the agent holds only the tool-call order and points to the skill.
2. Word table: one row per unique (base form, part of speech, meaning) of content words, with its occurrences. Function words are confirmed in batch and shown as counts, plus any rejected ones. Untouchables are excluded. Rejected and unresolved rows are always listed in full. For large documents, permitted rows collapse to a count per rule, with an optional full table.
3. Evidence for kept rules: one representative example per kept rule. For rules kept by absence (e.g. R8.1 semicolons, contractions), state what was checked ("0 semicolons in N sentences"). For length rules (R5.1, R6.3), give the measured maximum and average per passage type.
4. `/ste100-review` delegates to the subagent by default and falls back to the skill in the main session (REQ-005).
5. `/ste100-rewrite` runs in the main session, strict by default, with `--pragmatic`, `--review-input`, and `--then-review` (REQ-006).
6. Output: chat by default; the main session writes a file only after confirmation (REQ-005, REQ-006).
7. Verification: recorded walkthroughs under `tests/fixtures/ste100-review/`, following the feat-3 fixture precedent.
8. Claude Code: no install-protocol change; the README manual-port paragraph covers commands and skills (REQ-009).

Review-as-input (REQ-011/REQ-012): the reviewer's output is untrusted model output for the rewrite. The rewrite re-checks each finding against the text and the MCP data, and reports a disposition per finding ID, so a wrong or stale finding cannot silently change the text. The quoted span is the anchor; no fingerprint is needed.

### Related Decisions

- TXT f2adf7d9-20f1-4695-bb70-2416b1f02169: ASD-STE100 rewrite skill design rationale (skill/agent split precedent).

### Task List

#### Phase 100: Reviewer skill

- [ ] Task 100.100: Draft `.opencode/skill/ste100-review/SKILL.md` -- frontmatter per the `ste100-rewrite` precedent (`name`, `description`, `license`, `compatibility`, `metadata.version`), review method (base-form step, vocabulary-agnostic lookup rules, full-scope `word_find_many` scan, per-passage-type applicability, checked unit per rule), report contract (word table, live rule matrix, GR-1 to GR-8 section, unresolved issues, REQ-012 finding format).
- [ ] Task 100.110: Verify the `description` against the ACC-001 phrase checklist and record it in `tests/fixtures/ste100-review/trigger-checklist.md`; no eval scaffolding under `.opencode/`.

#### Phase 110: Reviewer subagent

- [ ] Task 110.100: Draft `.opencode/agent/ste100-review.md` (`mode: subagent`, `edit: deny`, `bash: deny`), tool-orchestration sequence (`rules_overview`, `rules_examples`, `word_find_many`, `word_find`, `word_fuzzy`, `word_synonym`), skill loading and skill-unavailable behavior, full report verbatim.

#### Phase 120: Commands

- [ ] Task 120.100: Draft `.opencode/command/ste100-review.md` (inline text or file path, subagent delegation with main-session fallback, save-to-file offer with confirmation).
- [ ] Task 120.110: Draft `.opencode/command/ste100-rewrite.md` (inline text or file path, main session, strict default, `--pragmatic`, `--review-input <path>` forcing strict, `--then-review`, diff + confirm before write-back).

#### Phase 130: ste100-rewrite alignment

- [ ] Task 130.100: Make the `ste100-rewrite` skill's CHECK mode defer to the reviewer with the fallback; move the "audit" wording; fix the `ste100-agent.md` references and the tool lists in the skill and agent.
- [ ] Task 130.105: Align Step 2b in the `ste100-rewrite` skill and agent with the REQ-002 lookup rules (base form, vocabulary-agnostic technical words, precedence by meaning; review-finding words always looked up).
- [ ] Task 130.110: Add review-as-input (REQ-011) to the `ste100-rewrite` skill: input forms, re-check, dispositions, free-form reviews.
- [ ] Task 130.120: Add review-as-input (REQ-011) to the `ste100-rewrite` agent (text + review in the caller's prompt; disposition table in its report).

#### Phase 140: Bundle and test pin

- [ ] Task 140.100: Regenerate the harness bundle (4 -> 8 files).
- [ ] Task 140.110: In the same commit, update `tests/test_harness_bundle.py`: the module docstring, the `test_file_count_pin` docstring, and the sorted path list `agent/ste100-review.md`, `agent/ste100-rewrite.md`, `command/release.md`, `command/ste100-review.md`, `command/ste100-rewrite.md`, `skill/release-process/SKILL.md`, `skill/ste100-review/SKILL.md`, `skill/ste100-rewrite/SKILL.md`.

#### Phase 150: Docs and verification

- [ ] Task 150.100: Sync README (What gets installed; Manual / Claude Code path), AGENTS.md (count 8; ste100 harness content bullet), CHANGELOG `[Unreleased]` (`Added`, `Changed`).
- [ ] Task 150.105: Record the command walkthrough (ACC-004) under `tests/fixtures/ste100-review/`.
- [ ] Task 150.110: Record the review walkthrough (ACC-002, ACC-010) under `tests/fixtures/ste100-review/`.
- [ ] Task 150.115: Record the review-as-input rewrite walkthrough, command and agent paths (ACC-009), under `tests/fixtures/ste100-review/`.
- [ ] Task 150.120: Run the gates (ruff format/check, unittest 3.11-3.14, bundle parity; pylint advisory).

#### Phase 160: PR, review, closeout

- [ ] Task 160.100: Push the branch and open the PR into `dev`; CI green on all four legs.
- [ ] Task 160.110: Run a `feat-reviewer` pass and address its findings.
- [ ] Task 160.120: After the merge, close out the feat to `status: done` and close issue #26.

## Progress

### Current Status

**As of 2026-12-29**: Plan refined twice (first-pass and second-pass findings applied; open questions resolved). Review-as-input for the rewrite is specified without a text fingerprint; the lookup rules are vocabulary-agnostic. Implementation has not started.

### Blockers

- None.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-29 22:57:53.802+01:00 - Second refinement applied

Applied the second `feat-refiner` pass: separate flags `--review-input`/`--then-review` (E1); text fingerprint and ruleset-size header dropped instead of fixed (E2, G4, G5, D3; user decision); precedence by meaning, vocabulary-agnostic (E3, I5; user decision); review input forces strict (G1); save-to-file offer (G2); agent path in ACC-009 (G3); GR findings and "deferred to human" (G6); full report verbatim (G7); ACC-004 walkthrough with tested fallback (G8); trigger-checklist location (G9); Step 2b alignment as Task 130.105 (D1); ACC-002 citation wording (D2); one finding format (D4); checked unit vs verdict (D5); all "audit" wording (D6); commit list (D7); finding-ID format (I1); I2-I4, I6.

#### 2026-12-29 22:45:10.400+01:00 - Refinement applied

Applied the `feat-refiner` findings: base-form lookup and R1.4 (E1), source precedence (E2), no ~100-word limit (E3), the full REQ-007 cross-reference list (G1), CHECK fallback (G2), Phase 160 and issue closure (G3), no fixtures under `.opencode/` (G4), GR-0 / `*.0` / per-passage-type applicability (G5), rule scope (G6), Claude Code manual-port docs (G7), CHANGELOG categories (G8), exact AGENTS.md places (D1), live rule count (D2), strict-default override (D3), MCP rule text over the catalog (D4), feat-3 fixture left as-is (D5), and I1-I6. The open questions became resolved questions in Design Notes. Added REQ-011/REQ-012 (rewrite accepts a previous agent's review; consumable report contract) with ACC-009/ACC-010 and Tasks 130.110, 130.120, 150.115 (user request).

#### 2026-12-29 22:22:36.983+01:00 - Created

Plan created from issue #26 on branch `feat-26-ste100-reviewer` (worktree). Refinement comes before implementation.

### Decisions Made

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-29 22:57:53.802+01:00 - Vocabulary-agnostic lookup, precedence by meaning

The reviewer and the rewriter do not know which vocabularies are loaded. Every entry whose source is not ASD-STE100 Issue 9 is a technical word; it justifies a use under R1.5/R1.6/R1.12 only when its meaning and usage note match the text, and it never makes a rejected ASD-STE100 word acceptable in the ASD-STE100 sense. The skill/agent/command texts name no other vocabulary (user decision).

#### 2026-12-29 22:57:53.802+01:00 - No text fingerprint

The review carries no hash or word-count fingerprint. The quoted span per finding and the mandatory re-check in the rewrite cover a stale review; a fingerprint added cost without a reliable signal (user decision).

#### 2026-12-29 22:45:10.400+01:00 - Rewrite accepts a previous agent's review

The `ste100-rewrite` skill, agent, and command accept a review from a previous agent as input (user decision). The review is evidence, not authority: each finding is re-checked and gets a disposition. The reviewer's report carries finding IDs and quoted spans so the rewrite can consume it.

#### 2026-12-29 22:45:10.400+01:00 - Refinement findings and open questions adopted

All refinement findings and the recommended answers to the eight open questions are adopted (user decision); see Design Notes, "Resolved questions".

#### 2026-12-29 22:22:36.983+01:00 - Reviewer subagent in scope now

The reviewer subagent ships in this feature, not as a later follow-up (user decision).

### Related PRs / Commits

- Issue #26.
- 2b748b8: initial plan.
- 76eedae: first refinement applied; review input for rewrite added.

### More Information

None.
