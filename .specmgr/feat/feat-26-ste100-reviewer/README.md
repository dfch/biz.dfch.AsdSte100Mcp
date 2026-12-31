---
classification: null
created: '2026-12-29T22:23:05.804+01:00'
id: feat-26-ste100-reviewer
status: done
type: feat
updated: '2026-12-31T11:08:54.774+01:00'
version: 1.0.0
---

# Feature: ASD-STE100 reviewer (agent + skill + command) and /ste100-rewrite command (harness bundle 4 -> 8)

## Plan

### Overview

The harness bundle (`asdste100://harness-bundle`) carries 4 files: `agent/ste100-rewrite.md`, `command/release.md`, `skill/release-process/SKILL.md`, `skill/ste100-rewrite/SKILL.md`. The ASD-STE100 content is rewrite-oriented: the `ste100-rewrite` skill has a CHECK mode, but it reports only violations (rule ID, offending text, compliant rewrite) and gives no evidence for conformant usage. No command exists to start an STE100 rewrite manually; the skill depends on trigger words and defaults to pragmatic mode.

This feature adds an **ASD-STE100 Reviewer** (skill + read-only subagent + command) that reports which parts of a text or document do and do not conform to ASD-STE100 Issue 9 and why, citing rules for permitted and rejected word usage and for kept, broken, and not-applicable rules. It also adds a **`/ste100-rewrite` command** to start a rewrite manually. The rewrite skill, command, and agent accept the review of a previous agent as input, so review -> rewrite -> review is a closed loop. The bundle grows 4 -> 8 files. Tracking issue: #26.

### Requirements

- REQ-001: A skill exists at `.opencode/skill/ste100-review/SKILL.md` with a trigger-quality `description` (review/check/audit/"does this conform to STE100"/"is this STE" scenarios, clearly distinct from the `ste100-rewrite` skill's rewrite triggers). It defines the review method and the report contract and does not rewrite the text. Its `metadata.version` starts at 1.0.0.
- REQ-002: The review report gives, for each word or term in scope, a verdict with its rule citation: permitted (approved dictionary word with matching part of speech, meaning, and approved form, R1.1-R1.4; technical noun, R1.5/R1.6/R1.8; technical verb, R1.12), rejected (rejected dictionary word with its MCP alternatives; approved word with a wrong part of speech, meaning, or form; technical noun used as a verb, R1.7; technical verb used as a noun, R1.13; ...), or unresolved (human review, cited as R1.1, with `word_fuzzy`/`word_synonym` suggestions). Word findings use the REQ-012 finding format. Lookup rules:
  - Each token is reduced to its base form before lookup; exact-headword lookup (`word_find`/`word_find_many`) does not match inflections. The inflected form is checked against the matched entry's `spellings` (R1.4 evidence).
  - Multi-word candidates (verb + particle, noun groups) are looked up as phrases before their single words, because the vocabulary has multi-word headwords and R2.x/R9.3 work on word groups.
  - Dictionary vs technical word: a dictionary entry is an entry with `source == "STE100:9"` and a `type_` that is not `TN`/`TV`. Every other entry is a technical word. The skill/agent/command texts rely on this rule only; they name no vocabulary, word list, source, technical-word type, or category beyond it.
  - The `source` tag is trusted: a custom vocabulary that uses `STE100:9` for its own entries is a deployment error and out of scope. An entry with an empty or `Unknown` source is a technical word.
  - A technical word is a technical noun when its `type_` is a noun type and a technical verb when it is a verb type; any other type cannot justify a use and is reported as an informational note.
  - Precedence by meaning: dictionary entries decide R1.1-R1.4. A technical-word entry is a valid R1.5/R1.6/R1.8 (noun) or R1.12 (verb) justification only when its meaning (and any usage note on the entry) matches the usage in the text and the use fits a technical noun or verb category that the rule data (`rules_examples` for R1.5/R1.12) describes; it never makes a rejected dictionary word acceptable in the dictionary sense. A technical-word entry that is itself rejected is reported as an informational note, not as a rule verdict.
  - A word with no entry at all is permitted as a technical noun (R1.5) when it is used as a noun and fits a technical noun category; otherwise it is unresolved.
  - The report shows the `source` for every verdict.
  - Every in-scope word gets a verdict: the reviewer overrides the "~100 words, flagged words only" lookup limit of the `ste100-rewrite` Step 2b and bounds the cost with `word_find_many` (25 terms per call) over de-duplicated base forms.
- REQ-003: The review report gives a verdict for each rule that `rules_overview(type_="rule")` returns (53 with the built-in ruleset; the list is read live, not hard-coded, because `--rules-file` and `ASDSTE100_MCP_USE_STE100_RULES` change it): kept (with evidence), broken (one REQ-012 finding per occurrence), or not applicable (reason). Specifics:
  - The `*.0` information blocks (`type_ == "information"`) never get a verdict.
  - Recommendations are read live from `rules_overview(type_="recommendation")`, without the section-introduction entry, and listed separately as followed / not followed, labeled "recommendation", never "rule"; each not-followed item is a REQ-012 finding.
  - "Not applicable" for text-type rules is decided per passage type: R5.x only for procedural passages, R6.x only for descriptive passages, R7.x only where safety instructions are present.
  - One verdict per rule for the whole document. The skill gives guidance on the unit each rule is checked on (sentence, paragraph, passage, or document); this is guidance, not a report field.
  - Verdicts cite the rule `name` from `rules_overview` (and `rules_examples` where needed), not the paraphrased rule catalog in the `ste100-rewrite` skill. Only IDs from the MCP-cached ruleset are cited.
- REQ-004: A read-only subagent exists at `.opencode/agent/ste100-review.md` (`mode: subagent`, `edit: deny`, `bash: deny`) that runs the review in an isolated context (large documents, batch reviews). It holds only the tool-orchestration sequence (`rules_overview`, `rules_examples`, `word_find_many`, `word_find`, `word_fuzzy`, `word_synonym`) and references the `ste100-review` skill for the method. It loads the skill through the harness skill tool, or uses the skill text passed in the caller's prompt; if neither is available, it states that and stops instead of improvising a method. It returns the full report verbatim, never a summary (the rewrite needs the finding IDs and quoted spans).
- REQ-005: A command exists at `.opencode/command/ste100-review.md` that accepts inline text or a file path via `$ARGUMENTS`. It has no `agent:`/`subtask:` frontmatter. The command body tells the main session to delegate to the `ste100-review` subagent through the task tool if it is installed, otherwise to load the `ste100-review` skill and run it in the main session. The main session relays the report verbatim to chat, offers to save it to a file, and writes the file only after confirmation.
- REQ-006: A command exists at `.opencode/command/ste100-rewrite.md` that accepts inline text or a file path via `$ARGUMENTS` and runs the `ste100-rewrite` skill in the main session (never through the read-only `ste100-rewrite` subagent, which cannot write back). Flags:
  - strict mode is the default, a deliberate override of the skill's "when in doubt, use pragmatic" rule because the user asked for STE100 explicitly; `--pragmatic` selects pragmatic mode;
  - `--review-input <path>` reads a review as input (REQ-011); review input needs strict mode, because the re-check needs the MCP data and rule IDs, so `--pragmatic` together with `--review-input` is an error that says why.

  It shows a diff and asks before it writes back to a file.
- REQ-007: The `ste100-rewrite` skill's CHECK mode defers to the `ste100-review` skill and keeps a short fallback ("if `ste100-review` is not available, list violations as before"), so the skill stays self-sufficient for partial or hand-ported installs. The skill's `metadata.version` goes from 1.1.0 to 1.2.0. The `ste100-rewrite` skill and agent are aligned:
  - Step 2b (vocabulary scan) in both the skill and the agent uses the REQ-002 lookup rules (base form, multi-word phrases, dictionary vs technical word, precedence by meaning, words with no entry), so a rewrite re-check agrees with the reviewer. The ~100-word limit stays for the rewrite's own scan; words named in review findings are always looked up.
  - Every "audit" wording moves to the reviewer: the strict-mode trigger "explicitly requests an audit" (SKILL.md "Two Modes"), "strict-mode audits delegated" (SKILL.md intro), "audits, certification preparation" (SKILL.md "Two Modes"), and the agent `description` ("compliance rewrites and audits", "a batch audit of many files"). In the rewrite skill's `description`, "a self-check pass" becomes "a mandatory final pass over the draft", so the description contains no review phrase (ACC-005); the "Self-Check" section in the skill body stays.
  - The technical-word rule citations match REQ-002 (R1.5/R1.6/R1.8 nouns, R1.12 verbs).
  - The two stale references to `ste100-agent.md` point to `agent/ste100-rewrite.md`.
  - The MCP tool lists name `word_find_many`.
- REQ-008: The harness bundle carries 8 files after regeneration (`uv run --frozen asdste100-mcp harness-bundle`); every commit that adds or changes a file under `.opencode/` also regenerates the bundle and updates `tests/test_harness_bundle.py` (module docstring, `test_file_count_pin` docstring, and the sorted path list) in the same commit, so the bundle grows 5 -> 6 -> 8 across Phases 100-120 and the `asdste100-harness-bundle` pre-commit hook, the CI parity step, and the test suite are green at every phase end. No tooling, eval, or fixture file lives under `.opencode/` (the generator bundles every `*.md` under `.opencode/skill/` recursively).
- REQ-009: Docs are synced to the eight-file bundle:
  - README "Installing the harness files": the "What gets installed" list, and the "Manual / Claude Code path" paragraph extended to `.claude/commands/` and `.claude/skills/` (OpenCode-only frontmatter `mode` and `permission` is translated by hand);
  - AGENTS.md: the `/release` bullet's "count pin 4" becomes 8, and the "Harness bundle" section gets a bullet that lists the ste100 harness content (both skills, both agents, both commands);
  - CHANGELOG `[Unreleased]`: `### Added` (reviewer skill, reviewer subagent, `/ste100-review`, `/ste100-rewrite`, review input for rewrite) and `### Changed` (CHECK-mode deferral, Step 2b alignment).
- REQ-010: Repo conventions hold: branch named exactly `feat-26-ste100-reviewer`; plan per the feat-numbering convention; gates green (ruff format/check, unittest on Python 3.11-3.14, harness-bundle parity; pylint advisory); PR into `dev`; a `feat-reviewer` pass; feat closed out to `status: done` after the merge; issue #26 closed.
- REQ-011: The `ste100-rewrite` skill, the `ste100-rewrite` agent, and the `/ste100-rewrite` command accept the review of a previous agent as input (a `ste100-review` report, or a free-form review from another agent):
  - Input: the command takes `--review-input <path>` or uses a review earlier in the conversation; the agent gets the original text (inline or as a readable path) and the review in the caller's prompt; the skill documents both.
  - The review is evidence, not authority: every finding is re-checked against the current text and the MCP data before it is acted on. A finding whose quoted span is not in the text is "not reproducible". A `W-`/`R-` finding whose ID is not in the local `rules_overview(type_="rule")` set, or a `G-` finding whose ID is not in the local `rules_overview(type_="recommendation")` set, fails the re-check and is "kept-with-reason".
  - Output: a disposition table with one row per finding ID: fixed, kept-with-reason (the finding is wrong or not applicable), not reproducible, or deferred to human (unresolved words and choices that need a human). Then the usual rewrite output and self-check.
  - A free-form review without finding IDs is accepted best-effort: the rewrite assigns its own IDs and quotes the finding text.
- REQ-012: One finding format, used by REQ-002, REQ-003, and REQ-011: finding ID, rule or recommendation ID, quoted span, location (passage/sentence), reason, and fix or MCP alternatives. Finding IDs are unique and unchanged within one report (format `W-NNN` for words, `R-NNN` for rules, `G-NNN` for recommendations); they are not stable across separate review runs. The quoted span is the anchor; the location is a hint only, because the rewrite can segment sentences differently.

- REQ-013: Technical-word precedence (supersedes the 2026-12-30 06:33 "prefer the approved dictionary word" decision), in the `ste100-review` skill, the `ste100-rewrite` skill, and the `ste100-rewrite` agent, worded the same in all three:
  - Nouns: a technical-noun entry whose meaning and category match the use in the text takes precedence over a rejected dictionary word; the use is permitted (R1.6/R1.8, category per R1.5).
  - Verbs: a technical-verb entry whose meaning and category match the use in the text takes precedence over a rejected dictionary word; the use is permitted (R1.12). If an approved dictionary verb gives the same instruction just as accurately, the reviewer adds an informational note that cites R1.12 and names that verb. The note is not a finding and not a violation, and the rewrite does not change the word because of it.
  - Unchanged: if the meaning, category, or context of the technical entry does not fit the use, the rejected dictionary entry decides (R1.1), and the dictionary alternative is the fix. The meaning of a rejected entry is judged from its alternatives and their examples.

### Acceptance Criteria

- [x] ACC-001: for REQ-001 -- `.opencode/skill/ste100-review/SKILL.md` exists with `metadata.version` 1.0.0; its `description` routes these phrases to `ste100-review`: review, check, audit, "does this conform", "is this STE"; and leaves these with `ste100-rewrite`: rewrite, de-slop, make readable. The checklist is recorded in `tests/fixtures/ste100-review/trigger-checklist.md`.
- [x] ACC-002: for REQ-002/REQ-003 -- a recorded review walkthrough under `tests/fixtures/ste100-review/` records the server configuration (loaded vocabulary files, `ASDSTE100_MCP_*` flags, `asdste100://version` output) and runs over a fixed sample text that contains at least: an approved verb in an inflected form, a multi-word headword, a word whose dictionary verb is rejected while its noun is approved (used as a verb), a rejected dictionary word that also has an approved technical-word entry in another meaning, a technical noun with no entry, a word inside a code block, a sentence over 20 words, a passive, and a semicolon. The configuration loads enough vocabulary to provide these cases. The walkthrough shows: the inflected verb permitted via `spellings` (R1.4); the multi-word headword matched as a phrase; the rejected words rejected with their `source`; the technical-word entry used only when the meaning matches; one rule-matrix row per entry `rules_overview(type_="rule")` returns; no `*.0` verdict; the recommendations section matches `rules_overview(type_="recommendation")` without the introduction entry; every ID cited in a rule verdict or rule finding is in the `type_ == "rule"` set.
- [x] ACC-003: for REQ-004 -- `.opencode/agent/ste100-review.md` exists with `mode: subagent`, `edit: deny`, `bash: deny`, references the skill instead of duplicating it, states the skill-unavailable behavior, and requires the full report verbatim.
- [x] ACC-004: for REQ-005/REQ-006 -- a recorded walkthrough under `tests/fixtures/ste100-review/` shows: `/ste100-review` and `/ste100-rewrite` with inline text and with a file path; `/ste100-review` delegating to the subagent, and its skill fallback when the subagent is not installed; the save-to-file offer made by the main session; `/ste100-rewrite` strict by default, `--pragmatic`, `--review-input`, the error for `--pragmatic --review-input`, and the diff before a confirmed write-back.
- [x] ACC-005: for REQ-007 -- the CHECK mode points to the reviewer and keeps the fallback; the skill is at 1.2.0; Step 2b in the rewrite skill and agent follows the REQ-002 lookup rules; each listed "audit" wording, citation, and cross-reference fix is present; the rewrite skill's `description` contains none of the ACC-001 review phrases (the mode-selection table inside the skill may still name ASD-STE100).
- [x] ACC-006: for REQ-008 -- the bundle carries 8 files; every commit that changes `.opencode/` carries the regenerated bundle and the matching test docstrings and path list; the pre-commit hook, the CI parity step, and the test suite are green; `git ls-files .opencode/` lists exactly the 8 bundled files.
- [x] ACC-007: for REQ-009 -- README (both paragraphs), AGENTS.md (count and content bullet), and CHANGELOG `[Unreleased]` (`Added` + `Changed`) reflect the eight-file bundle.
- [x] ACC-008: for REQ-010 -- all gates green; PR CI green on all four legs; PR targets `dev`; `feat-reviewer` pass done; feat closed out and issue #26 closed after the merge.
- [x] ACC-009: for REQ-011 -- a recorded walkthrough under `tests/fixtures/ste100-review/` feeds the ACC-002 review into `/ste100-rewrite --review-input` and shows one disposition row per finding ID. A finding added by hand that flags the word inside the code block is kept-with-reason (untouchables). A finding whose quoted span was edited out of the text is not reproducible. An unresolved word is deferred to human. A `G-` finding passes the recommendation check. A free-form review gets one row per finding with a rewrite-assigned ID and the quoted finding text. The `ste100-rewrite` agent's review-input section is verified by reading it.
- [x] ACC-010: for REQ-012 -- every finding in the ACC-002 report has an ID in the `W-`/`R-`/`G-` format, unique within the report, plus the rule or recommendation ID, quoted span, location, reason, and fix or alternatives.
- [x] ACC-011: for REQ-002 (vocabulary-agnostic) -- a search of the 6 new or changed skill/agent/command files for source tags (pattern `[A-Z][A-Z0-9]*:[0-9]+`) finds no tag other than `STE100:9`, and a read-through finds no named vocabulary, word list, technical-word type, or category beyond the REQ-002 rule.
- [x] ACC-012: for REQ-013 -- the three texts state the noun, verb, and unchanged rules with the same wording and contain no "prefer the approved dictionary word" rule any more; ACC-011 still holds; a recorded re-run under `tests/fixtures/ste100-review/` of `/ste100-review` on `sample.md` (same server configuration as ACC-002) shows a technical verb with matching meaning and category permitted under R1.12 with the informational R1.12 note when an approved dictionary verb gives the same instruction, and a technical entry with a non-matching meaning still rejected under R1.1; feeding that report into `/ste100-rewrite --review-input` leaves the permitted technical verb unchanged.

### Scope

#### Included

- New skill `ste100-review`, new subagent `ste100-review`, new commands `ste100-review` and `ste100-rewrite`.
- Review-as-input for the `ste100-rewrite` skill, agent, and command (REQ-011), and the shared finding format (REQ-012).
- CHECK-mode deferral (with fallback), Step 2b alignment, "audit" wording, citations, version bump, and cross-reference updates in the `ste100-rewrite` skill and agent (REQ-007).
- Bundle regeneration (4 -> 8) and the test pin in the same commit.
- README, AGENTS.md, CHANGELOG sync.
- Walkthrough fixtures and the trigger checklist under `tests/fixtures/ste100-review/`.
- Technical-word precedence in the reviewer and rewriter texts (REQ-013).

#### Explicitly Out Of Scope

- Changes to the MCP server code, tools, resources, the bundle generator and its INSTRUCTIONS, or the `asdste100://harness-bundle` resource.
- Changes to the rewrite method of the `ste100-rewrite` skill/agent beyond REQ-007, REQ-011, and REQ-013.
- Naming or depending on specific loaded vocabularies, word lists, sources, technical-word types, or categories in the skill/agent/command texts beyond the REQ-002 rule.
- Detecting a custom vocabulary that misuses the `STE100:9` source tag (deployment error).
- A text fingerprint (hash or word count) or a document-level staleness check: the quoted span per finding plus the mandatory re-check (REQ-011) cover a stale review.
- A `--then-review` flag on `/ste100-rewrite`: the user runs `/ste100-review` on the result.
- A recorded walkthrough of the `ste100-rewrite` agent's review-input path (verified by reading, ACC-009).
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
- `ste100-rewrite` agent: Phase 1 (context loading) and Phase 2a-2c (classification, vocabulary scan, segmentation), with the REQ-002 lookup rules and no ~100-word limit; the reviewer drops Phase 3 (rewrite loop).
- MCP tools: `rules_overview(type_="rule", brief=False)` for the rule matrix; `rules_overview(type_="recommendation")` for the recommendations; `rules_examples(id_=...)` for rule text and technical noun/verb categories; `word_find_many` for the vocabulary scan; `word_find`, `word_fuzzy`, `word_synonym` for single lookups and suggestions.
- `.opencode/command/release.md` as the command format template.
- TXT f2adf7d9-20f1-4695-bb70-2416b1f02169 (ASD-STE100 rewrite skill: design rationale and trade-offs) for the skill/agent split.

Vocabulary-agnostic design (REQ-002): which vocabularies the MCP server loads is deployment-specific (`--file`, `ASDSTE100_MCP_FILES`, `ASDSTE100_MCP_USE_STE100`, `ASDSTE100_MCP_USE_STE100_TECHNICAL_WORDS`). The skill/agent/command texts therefore state one rule, not word lists: an entry with `source == "STE100:9"` and a `type_` that is not `TN`/`TV` is a dictionary entry; every other entry is a technical word whose meaning, usage note, and fit to a technical noun or verb category decide whether it justifies a use. Test fixtures may use concrete words, because they record a run against a recorded server configuration.

Resolved questions (from refinement, 2026-12-29):

1. Method location: split like `ste100-rewrite`. The skill holds the method, the report contract, the lookup rules, and the base-form step; the agent holds only the tool-call order and points to the skill.
2. Word table: one row per unique (base form, part of speech, meaning) of content words, with its occurrences. Function words are confirmed in batch and shown as counts, plus any rejected ones. Untouchables are excluded. Rejected and unresolved rows are always listed in full. For large documents, permitted rows collapse to a count per rule, with an optional full table.
3. Evidence for kept rules: one representative example per kept rule. For rules kept by absence (e.g. R8.1 semicolons, R4.2 contractions), state what was checked ("0 semicolons in N sentences"). For length rules (R5.1, R6.3), give the measured maximum and average per passage type.
4. `/ste100-review` delegates from the command body (task tool) when the subagent is installed, otherwise runs the skill in the main session; the main session relays the report and makes the save offer (REQ-005).
5. `/ste100-rewrite` runs in the main session, strict by default, with `--pragmatic` and `--review-input` (mutually exclusive) (REQ-006).
6. Output: chat by default; the main session writes a file only after confirmation (REQ-005, REQ-006).
7. Verification: recorded walkthroughs under `tests/fixtures/ste100-review/`, following the feat-3 fixture precedent.
8. Claude Code: no install-protocol change; the README manual-port paragraph covers commands and skills (REQ-009).

Review-as-input (REQ-011/REQ-012): the reviewer's output is untrusted model output for the rewrite. The rewrite re-checks each finding against the text and the MCP data, and reports a disposition per finding ID, so a wrong or stale finding cannot silently change the text. The quoted span is the anchor; no fingerprint is needed.

### Related Decisions

- TXT f2adf7d9-20f1-4695-bb70-2416b1f02169: ASD-STE100 rewrite skill design rationale (skill/agent split precedent).

### Task List

#### Phase 100: Reviewer skill

- [x] Task 100.100: Draft `.opencode/skill/ste100-review/SKILL.md` -- frontmatter per the `ste100-rewrite` precedent (`name`, `description`, `license`, `compatibility`, `metadata.version` 1.0.0), review method (base-form step, multi-word phrases, REQ-002 lookup rules, full-scope `word_find_many` scan, per-passage-type applicability, checked-unit guidance), report contract (word table, live rule matrix, live recommendations section, unresolved issues, REQ-012 finding format).
- [x] Task 100.110: Verify the `description` against the ACC-001 phrase checklist and record it in `tests/fixtures/ste100-review/trigger-checklist.md`; no eval scaffolding under `.opencode/`.
- [x] Task 100.120: In the same commit as the skill, regenerate the bundle (5 files) and add `skill/ste100-review/SKILL.md` to the `tests/test_harness_bundle.py` path list and docstrings.

#### Phase 110: Reviewer subagent

- [x] Task 110.100: Draft `.opencode/agent/ste100-review.md` (`mode: subagent`, `edit: deny`, `bash: deny`), tool-orchestration sequence (`rules_overview`, `rules_examples`, `word_find_many`, `word_find`, `word_fuzzy`, `word_synonym`), skill loading and skill-unavailable behavior, full report verbatim.
- [x] Task 110.110: In the same commit as the agent, regenerate the bundle (6 files) and add `agent/ste100-review.md` to the test path list and docstrings.

#### Phase 120: Commands

- [x] Task 120.100: Draft `.opencode/command/ste100-review.md` (inline text or file path, no `agent:`/`subtask:` frontmatter, delegation from the body with skill fallback, verbatim relay, save-to-file offer with confirmation).
- [x] Task 120.110: Draft `.opencode/command/ste100-rewrite.md` (inline text or file path, main session, strict default, `--pragmatic`, `--review-input <path>`, error for both together, diff + confirm before write-back).
- [x] Task 120.120: In the same commit as the commands, regenerate the bundle (8 files) and add `command/ste100-review.md` and `command/ste100-rewrite.md` to the test path list and docstrings.

#### Phase 130: ste100-rewrite alignment

- [x] Task 130.100: Make the `ste100-rewrite` skill's CHECK mode defer to the reviewer with the fallback; move the "audit" wording; align the technical-word citations; fix the `ste100-agent.md` references and the tool lists in the skill and agent; bump the skill to 1.2.0.
- [x] Task 130.105: Align Step 2b in the `ste100-rewrite` skill and agent with the REQ-002 lookup rules (base form, multi-word phrases, dictionary vs technical word, precedence by meaning, words with no entry; review-finding words always looked up).
- [x] Task 130.110: Add review-as-input (REQ-011) to the `ste100-rewrite` skill: input forms, re-check (rule and recommendation sets), dispositions, free-form reviews.
- [x] Task 130.120: Add review-as-input (REQ-011) to the `ste100-rewrite` agent (text + review in the caller's prompt; disposition table in its report).
- [x] Task 130.130: Regenerate the bundle (still 8 files) in the same commit as each change to the `ste100-rewrite` skill or agent.

#### Phase 140: Bundle and test pin check

- [x] Task 140.100: Confirm the final bundle: regeneration produces no diff and it carries 8 files.
- [x] Task 140.110: Confirm `tests/test_harness_bundle.py` (module docstring, `test_file_count_pin` docstring) pins exactly the sorted path list `agent/ste100-review.md`, `agent/ste100-rewrite.md`, `command/release.md`, `command/ste100-review.md`, `command/ste100-rewrite.md`, `skill/release-process/SKILL.md`, `skill/ste100-review/SKILL.md`, `skill/ste100-rewrite/SKILL.md`.

#### Phase 150: Docs and verification

- [x] Task 150.100: Sync README (What gets installed; Manual / Claude Code path), AGENTS.md (count 8; ste100 harness content bullet), CHANGELOG `[Unreleased]` (`Added`, `Changed`).
- [x] Task 150.105: Record the command walkthrough (ACC-004) under `tests/fixtures/ste100-review/`.
- [x] Task 150.110: Record the review walkthrough with the server configuration (ACC-002, ACC-010) under `tests/fixtures/ste100-review/`.
- [x] Task 150.115: Record the review-as-input rewrite walkthrough (ACC-009) under `tests/fixtures/ste100-review/`; verify the agent's review-input section by reading it.
- [x] Task 150.118: Run the ACC-011 source-tag search and read-through over the 6 skill/agent/command files.
- [x] Task 150.120: Run the gates (ruff format/check, unittest 3.11-3.14, bundle parity; pylint advisory).

#### Phase 160: PR, review, closeout

- [x] Task 160.100: Push the branch and open the PR into `dev`; CI green on all four legs.
- [x] Task 160.110: Run a `feat-reviewer` pass and address its findings.
- [x] Task 160.120: After the merge, close out the feat to `status: done` and close issue #26.

#### Phase 170: Technical-word precedence

- [x] Task 170.100: Replace the "prefer the approved dictionary word" rule with the REQ-013 noun, verb, and unchanged rules in `.opencode/skill/ste100-review/SKILL.md`, `.opencode/skill/ste100-rewrite/SKILL.md`, and `.opencode/agent/ste100-rewrite.md` (same wording in all three); add the informational R1.12 note to the review skill's report contract and state in the rewrite's Review-Input Procedure that informational notes are not findings and do not change the text. Regenerate the bundle (still 8 files) in the same commit.
- [x] Task 170.110: Update the CHANGELOG `[Unreleased]` entries if they describe the old rule.
- [x] Task 170.120: Record the ACC-012 re-run (review of `sample.md`, then `/ste100-rewrite --review-input` with that report) as a dated section under `tests/fixtures/ste100-review/`; earlier runs stay as the historical record.
- [x] Task 170.130: Run the gates (ruff format/check, unittest 3.11-3.14, bundle parity, ACC-011 source-tag search; pylint advisory).

#### Phase 180: PR, review, closeout (second round)

- [x] Task 180.100: Push the branch and open the PR into `dev`; CI green on all four legs.
- [x] Task 180.110: Run a `feat-reviewer` pass on the Phase 170 changes and address its findings.
- [x] Task 180.120: After the merge, close out the feat to `status: done` (ACC-008) and close issue #26.

## Progress

### Current Status

**As of 2026-12-30**: Phases 100 (reviewer skill, d41ab5d), 110 (reviewer subagent, 4352818), 120 (commands, ebad5c5), 130 (ste100-rewrite alignment, 9c2a8b1), 140 (bundle and test pin check, eeb190a), and 150 (docs and walkthrough fixtures, 121fbe9) are committed. The ACC-009 correction (hardened review-input re-check in the `ste100-rewrite` skill and agent, regenerated bundle, re-run of the review-input walkthrough) is committed (dcb0f05). Implementation is complete: ACC-001 to ACC-007 and ACC-009 to ACC-011 are met. The branch is pushed as PR #28 into `dev` (Task 160.100 open until CI is green on all four legs). The `feat-reviewer` pass is done and all its findings (G1, G2, D1-D4, S1, I1-I4) are applied and committed (Task 160.110, 3aee4e8). The second review pass findings (D1, D2, S1, I1, I2) are applied (not yet committed). ACC-008 stays open until the PR CI, the merge, and the closeout. Next: commit the second-review fixes, push to PR #28, CI green, merge, closeout (Phase 160).

**As of 2026-12-31**: Done. The second-review fixes are committed (13386fe, final implementation head). PR #28 CI at 13386fe is green on all four legs (build 3.11, 3.12, 3.13, 3.14) and CodeQL passed. PR #28 merged into `dev` at 2026-12-31T06:39:43Z (merge commit de98da9). Issue #26 is closed with the PR #28 merge. ACC-001 to ACC-011 are met; Phase 160 is complete. Status is `done`. Follow-ups: issue #27 (`ASDSTE100_MCP_USE_STE100_TECHNICAL_WORDS` has no effect, out of scope); optional: re-run the review walkthrough against the final text (D3/G2 rules) before the next release.

**As of 2026-12-31 (reopened)**: Reopened for Phase 170 (REQ-013, ACC-012): technical nouns and verbs whose meaning and category match the use take precedence over a rejected dictionary word; verbs get an informational R1.12 note when an approved dictionary verb gives the same instruction. Issue #26 reopened; ACC-008 open again. Branch `feat-26-ste100-reviewer` restarted from `dev` (88be4b2, after the PR #29 closeout merge). Next: Phase 170, then Phase 180.

**As of 2026-12-31 08:55**: Phase 170 is implemented except Task 170.120 (not yet committed). The REQ-013 noun, verb, and no-fit rules are in the `ste100-review` skill, the `ste100-rewrite` skill, and the `ste100-rewrite` agent with the same wording; the review skill's report contract has the "Informational notes" list; the rewrite's Review-Input Procedure (skill) and Input/Step 2d (agent) say that informational notes are not findings, get no disposition row, and never change the text. Bundle regenerated (8 files). The CHANGELOG `[Unreleased]` entries do not describe the old rule and are unchanged. Gates are green. Task 170.120 (the ACC-012 re-run) is blocked: the default OpenCode model provider was not reachable (see Blockers). ACC-012 stays open. Next: re-run Task 170.120 when the model endpoint is available, then Phase 180.

**As of 2026-12-31 09:57**: Phase 170 is complete. The REQ-013 text changes are committed (137ebd8). Task 170.120 is done: the ACC-012 re-run is recorded in `tests/fixtures/ste100-review/review-walkthrough.md` and `review-input-walkthrough.md` (sections "Re-run after technical-word precedence (2026-12-31)"; not yet committed). ACC-001 to ACC-007 and ACC-009 to ACC-012 are met; ACC-008 stays open until the second PR, merge, and closeout. Next: commit the fixtures, then Phase 180.

**As of 2026-12-31 (Phase 180)**: Phase 170 is committed (137ebd8, cbd4ce2). PR #30 into `dev` is open; CI at cbd4ce2 is green on build 3.11, 3.12, 3.13, and 3.14, and CodeQL passed (Task 180.100). The `feat-reviewer` findings on the Phase 170 changes (D1-D3, I1-I3) are applied (Task 180.110; not yet committed). ACC-008 stays open. Next: push, CI, merge, closeout (Task 180.120).

**As of 2026-12-31 (closeout 2)**: Done. The Phase 170 review findings are committed (93c9fc3, final implementation head of the second round). PR #30 CI at 93c9fc3 is green on all four legs (build 3.11, 3.12, 3.13, 3.14) and CodeQL passed. PR #30 merged into `dev` at 2026-12-31T10:07:46Z (merge commit 5a4c7d2). Issue #26 is closed with the PR #30 merge. ACC-001 to ACC-012 are met; Phase 180 is complete. Status is `done`. Follow-up: issue #27 (`ASDSTE100_MCP_USE_STE100_TECHNICAL_WORDS` has no effect, out of scope).

### Blockers

- None.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-31 11:08:31.463+01:00 - Closeout (second round)

Closed feat-26-ste100-reviewer a second time and set its status to `done` (Task 180.120, ACC-008).

- Phase 170 review findings (D1-D3, I1-I3) committed as 93c9fc3 (final implementation head of the second round). The same commit has a follow-up that renames two rewriter lines from "informational note" to "note (general Notes:)", aligned with I1.
- PR #30 CI at 93c9fc3: build 3.11, 3.12, 3.13, 3.14 passed; CodeQL passed.
- Review: `feat-reviewer` pass on Phase 170. Verdict: ready to merge, nothing blocking; findings D1-D3 and I1-I3 fixed in 93c9fc3.
- PR #30 (`feat-26-ste100-reviewer` into `dev`, second round: technical-word precedence, REQ-013/ACC-012) merged at 2026-12-31T10:07:46Z.
- Merge commit: `5a4c7d2b8fa0856354a1b779b9a11efe1dfe88f3`.
- Issue #26 closed with the PR #30 merge.
- ACC-001 to ACC-012 are met.
- Follow-up: issue #27 (out of scope).
- Feature closed and status set to `done`.

#### 2026-12-31 10:51:08.619+01:00 - Phase 170 review findings applied (Task 180.110)

The `feat-reviewer` pass on the Phase 170 changes found D1-D3 and I1-I3; the user approved all of them. D1: the R1.1 rejection for a rejected dictionary entry now says "unless a technical-word entry takes precedence" in the review skill's verdict table (see "Precedence by meaning"), the rewrite skill's Step 2b item 8 (see item 6), and the rewrite agent's item 8 (see item 6; it also says "for this part of speech and meaning" now, as the skill does). D2: Scope "Included" names REQ-013, and the out-of-scope line for the rewrite method says "beyond REQ-007, REQ-011, and REQ-013". D3: Task 180.100 ticked (PR #30 into `dev`, CI green on build 3.11/3.12/3.13/3.14 and CodeQL at cbd4ce2); cbd4ce2 and PR #30 added to Related PRs / Commits; Current Status paragraph for Phase 180 added. I1: the review skill no longer uses "informational note" for two things: the R1.12 list is "R1.12 notes" in the report contract and the word-table rules, and Step 4 sends the other notes (technical-word entry of another type, rejected technical-word entry) to the general "Notes:" list; the rewrite skill's Review-Input Procedure and the rewrite agent (Input, Step 2d item 1) say that R1.12 notes and other notes in a review are not findings, get no disposition row, and never change the text. I2: the Technical-verb bullet of the shared REQ-013 rule block now says that R1.12's sentence "use the approved verb" only produces the R1.12 note and is never a reason to reject a technical verb whose meaning and category match; the three blocks are identical after whitespace normalization (script check). I3: the CHANGELOG `[Unreleased]` "precedence by meaning" bullet now states the technical-noun/verb precedence and the R1.12 note. Bundle regenerated (8 files). Gates: ruff format/check green; unittest 305 OK; bundle regeneration twice is stable; the ACC-011 grep finds only `STE100:9`; no "prefer the approved" text is left.

#### 2026-12-31 09:57:13.927+01:00 - ACC-012 re-run recorded (Task 170.120)

After the model endpoint was available again, the re-run used the same method as the earlier walkthroughs: a temporary project with the 8 harness files at 137ebd8, the same `opencode.json` (this branch's server, `ASDSTE100_MCP_USE_ASDSTE100_TECHNICAL_WORDS=true`), a private `opencode serve`, `session.command`, archived sessions, and the default model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`. Review (`/ste100-review sample.md`, delegated to the `ste100-review` subagent, report saved after confirmation): `delete` (TV2, computer processes) is permitted under R1.12, with the informational R1.12 note that names ERASE and REMOVE, no finding ID, and not counted as rejected; `approach` (TV3, navigation; used as "go near" a server rack) is still rejected under R1.1 (W-004, fix GO NEAR); 53 rule-matrix rows, GR-1 to GR-8, 12 findings. Rewrite (`/ste100-rewrite sample-copy.md --review-input sample.ste100-review.md`): 12 disposition rows, all fixed; the informational note has no row, and "Delete the queue file." keeps the technical verb; W-004 is fixed with "Go near"; no write before confirmation (the question was not answered; the copy stayed unchanged). Recorded deviations (not judged, do not affect ACC-012): the W-004 reason also cites the R1.12 "use the approved verb" sentence next to the no-fit reason; the note is a bullet labeled "Informational notes:" in the "Notes:" list, not a separate line; the rewrite puts the new steps 4 and 5 after the code block. Turns and cost (OpenCode export): review main session 8 assistant messages (0.0292), review subagent 10 (0.1277), rewrite 9 (0.1010); total 27, 0.2579. A first attempt at 08:46 failed with `provider.transport` ECONNREFUSED (endpoint down) and is recorded as not evidence. Gates: ruff format/check green; unittest 305 OK; bundle regeneration leaves only the two fixture files modified. ACC-012 is met.

#### 2026-12-31 08:55:17.403+01:00 - Phase 170 implemented; ACC-012 re-run blocked

Tasks 170.100, 170.110, and 170.130 are done. `.opencode/skill/ste100-review/SKILL.md` ("Precedence by meaning", verdict table row "Technical verb", report contract "Informational notes", word table rules), `.opencode/skill/ste100-rewrite/SKILL.md` (Step 2b item 6, Review-Input Procedure step 2 and disposition table), and `.opencode/agent/ste100-rewrite.md` (Step 2b item 6, Input, Step 2d item 1): the "prefer the approved dictionary word" rule is replaced by the REQ-013 rules for a technical noun, a technical verb (with the informational R1.12 note), and no fit (R1.1; the meaning of a rejected entry is judged from its alternatives and their examples). The three rule blocks are the same text after whitespace normalization. The bundle is regenerated (8 files). The CHANGELOG is unchanged: its `[Unreleased]` entries name "precedence by meaning" only, not the old rule. Gates: ruff format/check green; unittest 305 OK on Python 3.11, 3.12, 3.13, and 3.14; bundle regeneration twice is stable (8 files); the ACC-011 grep finds only `STE100:9` (3 hits) and no "prefer the approved" text is left; pylint 9.72/10 (advisory). Task 170.120: a private `opencode serve` in a temporary project with the 8 current harness files and this branch's server started, and `session.command` `ste100-review sample.md` ran, but the first model turn failed with `provider.transport` ECONNREFUSED (default model endpoint `127.0.0.1:18082` not reachable). The server and the temporary project were removed; no fixture section was written. ACC-012 stays open.

#### 2026-12-31 08:43:16.180+01:00 - Reopened for technical-word precedence

The feat is reopened (status `progress`, issue #26 reopened) to replace the D3 rule. Added REQ-013, ACC-012, Phase 170 (Tasks 170.100-170.130), and Phase 180 (Tasks 180.100-180.120); ACC-008 is unticked until the second closeout. The live rule text supports the change: R1.6 permits a rejected dictionary word as a technical noun (`base`, `backup`, "main landing gear": "incorrect to replace main with primary"); R1.8 says to use the technical nouns approved in the company, industry, or subject field; R1.12 lists rejected words that can be technical verbs in their category (`enter`, `respond`) and lists both `delete` and `erase` as user-interface technical verbs, while its "use the approved verb" sentence is kept as an informational note.

#### 2026-12-31 07:40:17.217+01:00 - Closeout

Closed feat-26-ste100-reviewer and set its status to `done` (Tasks 160.100 and 160.120, ACC-008).

- Second-review fixes committed as 13386fe (final implementation head).
- PR #28 CI at 13386fe: build 3.11, 3.12, 3.13, 3.14 passed; CodeQL passed.
- Review: two `feat-reviewer` passes. The first pass found 11 findings (fixed in 3aee4e8). The second pass found 5 findings (fixed in 13386fe). Verdict: ready to merge, nothing blocking.
- PR #28 (`feat-26-ste100-reviewer` into `dev`) merged at 2026-12-31T06:39:43Z.
- Merge commit: `de98da9fbdb62df89151937690985bf319622619`.
- Issue #26 closed with the PR #28 merge.
- Follow-ups: issue #27 (out of scope); optional re-run of the review walkthrough against the final text (D3/G2 rules) before the next release.
- Feature closed and status set to `done`.

#### 2026-12-30 07:38:09.273+01:00 - Second review findings applied (Task 160.110)

All findings of the second review pass were approved by the user and applied. Fixtures and versions unchanged.

- D1: rewrite skill and agent "Error Handling": a word with no entry is justified only when it is a technical noun (R1.5) or a technical verb (R1.12) under the Step 2b item 9 conditions (was: only as a technical noun, R1.5).
- D2: the Decisions Made entry of 06:33 states that it supersedes the `delete` -> R1.12 verdict in `tests/fixtures/ste100-review/review-walkthrough.md`; the ACC-002 "meaning matches" evidence predates it; the fixture stays unchanged as a dated record.
- S1: plan bookkeeping: Current Status, the gate results in the 06:33 Updates entry, and 3aee4e8 in Related PRs / Commits.
- I1: the D3 "prefer the approved dictionary word" rule (review skill, rewrite skill and agent Step 2b) adds the same sentence in all three: judge the meaning of a rejected entry from its alternatives and their examples (a rejected entry often has no meanings of its own).
- I2: rewrite skill "Two Modes" Strict row: `word_fuzzy()` only for unresolved words; the intro paragraph is re-wrapped to below 80 characters a line.

Bundle regenerated (8 files, stable over two runs). Gates: ruff format: 122 files already formatted; ruff check: all checks passed; unittest 305 OK on Python 3.14.

#### 2026-12-30 06:33:12.623+01:00 - Review findings applied (Task 160.110)

All findings of the `feat-reviewer` pass were approved by the user and applied as text edits in the six harness files. Fixtures and versions (1.2.0 / 1.0.0) unchanged; CHANGELOG `[Unreleased]` still accurate, unchanged.

- G1: `.opencode/agent/ste100-review.md` Phase 0 also loads the `ste100-rewrite` skill (skill tool or caller's prompt) for the reused sections and stops when it is not available; the "Error Handling" reference names the `ste100-rewrite` skill.
- G2: review skill Step 4, rewrite skill and agent Step 2b item 9: a word with entries, but none for the part of speech used, is handled like a word with no entry (technical noun R1.5 / technical verb R1.12 only if it fits a category, else unresolved), when R1.2/R1.7/R1.13 do not apply; a rejected dictionary entry for that part of speech stays rejected (R1.1). A "No entry; used as a verb; fits a technical verb category -> R1.12" row was added.
- D1: review skill intro no longer claims to be self-sufficient; it needs the `ste100-rewrite` skill; subagent and command stay optional (the review agent's deployment note says the same).
- D2: rewrite skill "Two Modes" Strict row matches the Step 2b performance note.
- D3: precedence by meaning (review skill, rewrite skill and agent Step 2b): see the Decisions Made entry of the same time.
- D4: rewrite agent Step 2d item 5 adds the human-choice branch (deferred to human, skill step 3.6).
- S1: rewrite skill Review-Input Procedure step 3.2 continuation indent fixed (6 spaces).
- I1: `/ste100-review` gives the follow-up form `/ste100-rewrite <file> --review-input <saved report>`.
- I2: `/ste100-rewrite` writes no file of any kind before the user confirms; the diff is shown inline in chat.
- I3: "the task or subagent tool" in the review command, the rewrite skill, and both agents.
- I4: review skill summary "Words" counts word-table rows (also rejected function-word rows; batch-confirmed function words not counted).

Bundle regenerated (8 files, stable over two runs). Gates: ruff format: 122 files already formatted; ruff check: all checks passed; unittest 305 OK on Python 3.14; bundle 8 files, stable.

#### 2026-12-30 01:10:00.233+01:00 - ACC walk before the PR: ACC-001, ACC-003, ACC-005, ACC-006 met

No harness change. Verified the four open ACCs against the files at dcb0f05 and ticked them:

- ACC-001: `.opencode/skill/ste100-review/SKILL.md` exists, `metadata.version` 1.0.0; its `description` names review, check, audit, "does this conform to STE100?", "is this STE?" and sends "rewrite, de-slop, or make text readable" to `ste100-rewrite`. `tests/fixtures/ste100-review/trigger-checklist.md` records 8 of 8 PASS; its "Known overlap" note ("self-check") is resolved (the rewrite description now says "a mandatory final pass over the draft").
- ACC-003: `.opencode/agent/ste100-review.md` has `mode: subagent`, `permission.edit: deny`, `permission.bash: deny`; it references the skill ("The method is in the skill ... This file does not repeat them"; only the tool sequence table); Phase 0 step 3 states the skill-unavailable behavior (state it and stop, no improvised method); Phase 3 requires the "full report verbatim", never a summary.
- ACC-005: `.opencode/skill/ste100-rewrite/SKILL.md` `metadata.version` 1.2.0; CHECK mode uses `ste100-review` with the fallback "If `ste100-review` is not available, list violations as before"; Step 2b in skill and agent has phrases first, base form + `spellings` (R1.4), `word_find_many` in batches of 25, dictionary vs technical word by `source`/`type_`, precedence by meaning with categories from `rules_examples`, no-entry words; the ~100-word limit is kept and words named in review findings are always looked up; citations R1.5/R1.6/R1.8 + R1.12 in both; `word_find_many` in both tool lists; references point to `agent/ste100-rewrite.md`; the agent `description` says "batch rewrite" and points to the ste100-review subagent. Empty greps: `sed -n '1,20p' .opencode/skill/ste100-rewrite/SKILL.md | grep -niE 'review|check|audit|conform|is this STE'`, `grep -n 'ste100-agent.md'`, `grep -n 'R1.5/R1.8'`, and `grep -ni audit` over both rewrite files.
- ACC-006: the bundle carries 8 files, identical to `git ls-files .opencode/` (8 paths); `tests/test_harness_bundle.py` pins "exactly 8 harness files" (module and `test_file_count_pin` docstrings, path list). `git log --oneline --name-only 8f76f2f..HEAD`: every commit that changes `.opencode/` (d41ab5d, 4352818, ebad5c5, 9c2a8b1, dcb0f05) also changes `harness_bundle.json`; the file-adding commits (d41ab5d, 4352818, ebad5c5) also change the test pin; 9c2a8b1 and dcb0f05 add no file. Regeneration wrote 8 files with no diff; `pre-commit run asdste100-harness-bundle --all-files` Passed (the CI parity step runs the same regeneration in the PR CI, ACC-008).

Gates: ruff format/check green, `tests.test_harness_bundle` 22 tests OK, full unittest 305 OK (default Python 3.14).

#### 2026-12-30 01:05:42.246+01:00 - ACC-009 correction: review-input re-check hardened and re-run

User decision after the Phase 150 walkthrough (two model-judgment deviations in ACC-009). `.opencode/skill/ste100-rewrite/SKILL.md` ("Review-Input Procedure") and `.opencode/agent/ste100-rewrite.md` (Step 2d): the re-check is now an ordered sequence for each finding whose step 1 searches the current text for the quoted span and, when it is not there, gives **not reproducible** and stops; then the ID-set check, the untouchables check, and the Step 2b re-check. Every claim in a review is a finding, also a claim that a use is correct ("X is a technical verb", "X is approved"); it is re-checked through Step 2b (precedence by meaning, usage note, technical category), and a claim that fails is kept-with-reason and the normal rewrite rules apply. Rewrite-assigned free-form IDs start at 001 for each prefix. Skill `metadata.version` unchanged (1.2.0, not yet released). Bundle regenerated (8 files).

Re-run (appended to `tests/fixtures/ste100-review/review-input-walkthrough.md` as "Re-run after hardening"; same route, private `opencode serve`, `session.command`, default model, `ASDSTE100_MCP_USE_ASDSTE100_TECHNICAL_WORDS=true` because the documented name has no effect, issue #27): run A gives 16 rows for 16 IDs, W-004 and R-004 (both spans edited out) not reproducible, W-008 (code block) kept-with-reason, G-001 fixed after the recommendation-set check; run B gives R-001..R-003, W-001, W-002 (per-prefix IDs) and keeps the "approach is a technical verb" claim with reason (TV3 navigation meaning does not match; text changed to "Go near"). The unresolved-word evidence is the earlier run C (`early` deferred to human). ACC-009 ticked. Run B asked through the interactive `question` tool and was interrupted (no write). 2 model sessions, about 0.19 USD. Gates: ruff format/check green, unittest 305 OK (default Python 3.14), regeneration stable, the source-tag grep over the two files finds only `STE100:9`. Issue #27 is also referenced in `review-walkthrough.md`.

#### 2026-12-30 00:33:44.889+01:00 - Phase 150 implemented (docs and verification)

Docs (ACC-007): README "What gets installed" lists all 8 files; the "Manual / Claude Code path" paragraph maps `agent/` to `.claude/agents/`, `command/` to `.claude/commands/`, `skill/<name>/SKILL.md` to `.claude/skills/<name>/SKILL.md` and says the OpenCode-only frontmatter (`mode`, `permission`) is translated by hand; AGENTS.md `/release` bullet says "count pin 8" and the "Harness bundle" section has a "ste100 harness content" bullet (one line per skill, agent, command); CHANGELOG `[Unreleased]` has `### Added` (reviewer skill, subagent, `/ste100-review`, `/ste100-rewrite`, review input; issue #26) and `### Changed` (CHECK-mode deferral, audit wording, citations, skill 1.2.0; Step 2b alignment) before the existing `### Fixed`.

Walkthroughs: real OpenCode 2.6.7 runs, default model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`, temporary project with the 8 harness files and a project `opencode.json` that runs this branch's server (`uv run --frozen --directory <worktree> asdste100-mcp`) with technical words on; `asdste100://version`: mcp 3.2.0, vocab 0.8.1, rules 0.1.1, nlp 0.1.0; `word_count` 2979. Route: `opencode run "/ste100-review ..."` sends the slash command as literal text in 2.6.7 (no template expansion; recorded as a deviation), so all runs used a private `opencode serve` with `session.command` / `session.prompt` (sessions archived). About 15 model turns (11 command runs, 3 confirmation/continue turns, 1 smoke run) plus 2 subagent child sessions; total cost about 0.55 USD.

- ACC-002/ACC-010 (`review-walkthrough.md`): `/ste100-review sample.md` delegated to the `ste100-review` subagent (OpenCode `subagent` tool), the report was relayed verbatim and saved only after confirmation (saved file byte-identical). Checks: `removes` permitted via `spellings` (R1.4); `make sure` matched as a phrase; 7 rejected words with `source STE100:9`; `approach` rejected (TV3 meaning does not match), `delete` permitted R1.12 (TV2 matches); `webhook` (no entry) permitted R1.5; `restart` in the code block untouched; R5.1, R3.6, R8.1 broken; 53 rule-matrix rows in live order, no `*.0`; recommendations GR-1..GR-8 (GR-0 dropped); all cited IDs in the rule set; 15 findings, unique, all fields.
- ACC-004 (`command-walkthrough.md`): inline and file input for both commands, subagent delegation, skill fallback (project without `agent/ste100-review.md`), save offer, strict default, `--pragmatic` (no MCP calls), `--review-input`, the `--pragmatic --review-input` error, diff before a confirmed write-back - all PASS.
- ACC-009 (`review-input-walkthrough.md`): run A (edited ACC-002 review on a text with the W-004 span edited out) gives 16 rows for 16 IDs; hand-added W-008 (code block) kept-with-reason; W-004 not reproducible; G-001 fixed after the recommendation-set check. The ACC-002 review has no unresolved word, so run C (review earlier in the conversation, inline text) shows `early` deferred to human. Run B (free-form review) gives 5 rows with rewrite-assigned IDs and quoted finding text. The agent's review-input section was verified by reading (Input, Phase 1, Step 2d, Phase 4 item 0, summary rows). Left unchecked: deviations - run A marked R-004 "fixed" although its quoted span was edited out (should be not reproducible); run B accepted the free-form claim that `approach` is a technical verb without the precedence-by-meaning check; run B numbered assigned IDs in one sequence across prefixes (W-004, W-005).
- ACC-011: `grep -nE '[A-Z][A-Z0-9]*:[0-9]+'` over the 6 files finds only `STE100:9` (3 hits: review skill line 128, rewrite agent line 116, rewrite skill line 473). Read-through: no named vocabulary, word list, technical-word type beyond `TN`/`TV` in the REQ-002 rule, or category (no `TN1`..`TV4`); the illustrative words (`webhook`, `idempotent`, `check`, `test`) and the slop table in the rewrite skill are pre-existing examples, not vocabularies.

Other findings: the documented `ASDSTE100_MCP_USE_STE100_TECHNICAL_WORDS` (README, AGENTS.md, `server.json`, `settings.py` docstring) has no effect; the working name is `ASDSTE100_MCP_USE_ASDSTE100_TECHNICAL_WORDS` (pydantic field `use_asdste100_technical_words`) - pre-existing, out of scope (server code). The rewrite runs wrote diff scratch files to `/tmp/opencode/` (deleted). Gates: ruff format/check green (the fixture's Python appendices formatted by ruff), unittest 305 OK on 3.11/3.12/3.13/3.14, harness-bundle regeneration unchanged (8 files), pylint 9.72/10 (advisory).

#### 2026-12-29 23:46:32.541+01:00 - Phase 140 verified (bundle and test pin check)

No code change. `uv run --frozen asdste100-mcp harness-bundle` wrote 8 files and `git status --short` stayed clean. The bundle `files` paths are `agent/ste100-review.md`, `agent/ste100-rewrite.md`, `command/release.md`, `command/ste100-review.md`, `command/ste100-rewrite.md`, `skill/release-process/SKILL.md`, `skill/ste100-review/SKILL.md`, `skill/ste100-rewrite/SKILL.md` (count 8), identical to `git ls-files .opencode/`. `tests/test_harness_bundle.py`: the module docstring and the `test_file_count_pin` docstring say "exactly 8 harness files", and the test asserts exactly that sorted path list. ACC-006: d41ab5d, 4352818, ebad5c5, and 9c2a8b1 each change `.opencode/` and each also change `harness_bundle.json` (9c2a8b1 adds no file, so it correctly leaves the pin unchanged). Gates: ruff format/check green, `tests.test_harness_bundle` 22 tests OK.

#### 2026-12-29 23:44:06.560+01:00 - Phase 130 implemented (ste100-rewrite alignment)

`.opencode/skill/ste100-rewrite/SKILL.md` (1.1.0 -> 1.2.0): `description` says "a mandatory final pass over the draft" (no review phrase left); the intro points to `agent/ste100-rewrite.md`, says "strict-mode rewrites delegated", and names the `ste100-review` skill for conformance verdicts; CHECK mode defers to `ste100-review` with the fallback "list violations as before"; the strict-mode trigger "explicitly requests an audit" became "gives a review of the text as input" and "(audits, certification preparation)" became "(compliance reports, certification preparation)"; Step 2b uses the REQ-002 lookup rules (multi-word phrases first, base form + `spellings`, `word_find_many` in batches of 25, dictionary vs technical word by `source`/`type_`, precedence by meaning with categories from `rules_examples`, no-entry words), keeps the ~100-word limit, and always looks up words named in review findings; citations R1.5/R1.6/R1.8 (nouns) and R1.12 (verbs); `word_find_many` in the tool lists; new section "Review-Input Procedure" (input forms, strict only, evidence not authority, rule/recommendation ID sets, anchor by quoted span, four dispositions, free-form reviews with rewrite-assigned IDs, disposition table before the usual output); the Compliance Report Template has an optional "Review Dispositions" block; References name the companion reviewer skill, subagent, and commands. `.opencode/agent/ste100-rewrite.md`: `description` without "audit" ("batch rewrite"; points to the ste100-review subagent for reviews); tool list with `word_find_many`; new "Input" section; recommendation set loaded with review input; Step 2b with the same lookup rules; new Step 2d (review re-check, referencing the skill section); report item 0 "Review Dispositions"; citations aligned; execution summary rows updated. Bundle regenerated (8 files). Gates: ruff format/check green, unittest 305 OK, regeneration stable, ACC-011 grep finds only `STE100:9`, the description grep and the `ste100-agent.md` grep are empty.

#### 2026-12-29 23:38:27.506+01:00 - Phase 120 implemented (commands)

Added `.opencode/command/ste100-review.md` (frontmatter `description` only, no `agent:`/`subtask:`): parse inline text or file path(s), ask on empty input; delegate through the task tool (`subagent_type: "ste100-review"`) when the subagent is installed, else load the `ste100-review` skill in the main session, else state that the review cannot run and stop; relay the full report verbatim; offer to save it with a proposed path and write only after confirmation (ask before overwrite). Added `.opencode/command/ste100-rewrite.md`: inline text or one file path; `--pragmatic`; `--review-input <path>` or a review earlier in the conversation; `--pragmatic` with review input is an error that says why; strict default as a stated override of the skill's "when in doubt, use pragmatic mode" rule; the `ste100-rewrite` skill runs in the main session, never the read-only subagent; review input follows the skill's review-input procedure (Phase 130) with the four dispositions; inline text is output only, a file target gets a diff and a write only after confirmation; it points to `/ste100-review` for a follow-up check (no `--then-review`). Regenerated the bundle (8 files) and updated `tests/test_harness_bundle.py` (module docstring, `test_file_count_pin` docstring, path list). Gates: ruff format/check green, unittest 305 OK, regeneration stable, ACC-011 grep finds no source tag in the commands.

#### 2026-12-29 23:35:07.730+01:00 - Phase 110 implemented (reviewer subagent)

Added `.opencode/agent/ste100-review.md` (`mode: subagent`, `edit: deny`, `bash: deny`): deployment note, prerequisites (method in the skill; the six MCP tools; read access for a caller-given path), Phase 0 skill loading (harness skill tool, else skill text from the caller's prompt, else state that the skill is not available and stop), Phase 1 input (inline text or file paths; one report per file in a batch), Phase 2 tool sequence mapped to the skill's Steps 1-6, Phase 3 full report verbatim per the skill's "Report Contract" and "Finding Format", and an execution summary. It does not repeat the skill's method, tables, or report contract. Regenerated the bundle (6 files) and updated `tests/test_harness_bundle.py` (module docstring, `test_file_count_pin` docstring, path list). Gates: ruff format/check green, unittest 305 OK, regeneration stable, ACC-011 grep finds no source tag in the agent.

#### 2026-12-29 23:31:32.978+01:00 - Phase 100 implemented (reviewer skill)

Added `.opencode/skill/ste100-review/SKILL.md` (`metadata.version` 1.0.0): review method (live rule and recommendation sets, classification and segmentation, multi-word candidates first, base form + `spellings` for R1.4, full-scope `word_find_many` scan, dictionary vs technical word by `source`/`type_`, precedence by meaning, words with no entry, verdict/citation table, per-passage-type applicability, kept-rule evidence, checked-unit guidance), the REQ-012 finding format, and the report contract (summary, word table, live rule matrix, recommendations, findings, unresolved issues). It reuses the `ste100-rewrite` skill sections by reference. Recorded the ACC-001 checklist in `tests/fixtures/ste100-review/trigger-checklist.md` (8 of 8 PASS; the rewrite description's "self-check" overlap is noted for Phase 130). Regenerated the bundle (5 files) and updated `tests/test_harness_bundle.py` (module docstring, `test_file_count_pin` docstring, path list). Gates: ruff format/check green, unittest 305 OK, regeneration stable, ACC-011 grep finds only `STE100:9`.

#### 2026-12-29 23:21:55.579+01:00 - Fourth refinement applied

Applied the fourth `feat-refiner` pass (readiness check): the bundle and test pin are updated in the same commit as each `.opencode/` change, with new Tasks 100.120, 110.110, 120.120, 130.130, and Phase 140 only confirms the final state (G1, option (a)); the rewrite skill's `description` drops "self-check" so ACC-005 holds literally (D1; "final pass" instead of the suggested "final review", which would contain a review phrase); the ACC-011 pattern matches `STE100:9` (I1). Verdict after the fix: ready for implementation.

#### 2026-12-29 23:15:17.183+01:00 - Third refinement applied

Applied the third `feat-refiner` pass: dictionary vs technical word by `source` and `type_` (E1; user decision on the wording); recommendation re-check against the recommendation set (E2); trusted `STE100:9` tag and `Unknown` sources (G1); noun/verb by `type_` (G2); technical category condition (G3); words with no entry (G4); multi-word phrases (G5); recorded server configuration in ACC-002 (G6); `--pragmatic --review-input` is an error (G7; user decision); skill versions 1.0.0 / 1.2.0 (G8); one citation set R1.5/R1.6/R1.8 + R1.12 (D1); recommendations read live (D2); "batch audit" wording (D3); ACC-005 means the skill `description` (D4); R4.2 contractions (D5); scope trimmed (I1; user decision); ACC-011 source-tag check (I2); command-body delegation instead of `agent:`/`subtask:` (I3; user decision); R1.1 for unresolved words (I4); commit list (I5).

#### 2026-12-29 22:57:53.802+01:00 - Second refinement applied

Applied the second `feat-refiner` pass: separate flags `--review-input`/`--then-review` (E1); text fingerprint and ruleset-size header dropped instead of fixed (E2, G4, G5, D3; user decision); precedence by meaning, vocabulary-agnostic (E3, I5; user decision); review input forces strict (G1); save-to-file offer (G2); agent path in ACC-009 (G3); GR findings and "deferred to human" (G6); full report verbatim (G7); ACC-004 walkthrough with tested fallback (G8); trigger-checklist location (G9); Step 2b alignment as Task 130.105 (D1); ACC-002 citation wording (D2); one finding format (D4); checked unit vs verdict (D5); all "audit" wording (D6); commit list (D7); finding-ID format (I1); I2-I4, I6.

#### 2026-12-29 22:45:10.400+01:00 - Refinement applied

Applied the `feat-refiner` findings: base-form lookup and R1.4 (E1), source precedence (E2), no ~100-word limit (E3), the full REQ-007 cross-reference list (G1), CHECK fallback (G2), Phase 160 and issue closure (G3), no fixtures under `.opencode/` (G4), GR-0 / `*.0` / per-passage-type applicability (G5), rule scope (G6), Claude Code manual-port docs (G7), CHANGELOG categories (G8), exact AGENTS.md places (D1), live rule count (D2), strict-default override (D3), MCP rule text over the catalog (D4), feat-3 fixture left as-is (D5), and I1-I6. The open questions became resolved questions in Design Notes. Added REQ-011/REQ-012 (rewrite accepts a previous agent's review; consumable report contract) with ACC-009/ACC-010 and Tasks 130.110, 130.120, 150.115 (user request).

#### 2026-12-29 22:22:36.983+01:00 - Created

Plan created from issue #26 on branch `feat-26-ste100-reviewer` (worktree). Refinement comes before implementation.

### Decisions Made

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-31 08:43:16.180+01:00 - Technical-word precedence replaces "prefer the approved dictionary word"

Supersedes the 2026-12-30 06:33:12.623+01:00 decision (user decision). A user-loaded vocabulary is the "company glossary or terminology database" of R1.5/R1.8/R1.12, so its technical entries are a deliberate selection. Nouns: a technical-noun entry with matching meaning and category takes precedence over a rejected dictionary word (R1.6/R1.8). Verbs: a technical-verb entry with matching meaning and category takes precedence (R1.12); if an approved dictionary verb gives the same instruction just as accurately, the reviewer adds an informational R1.12 note, which is not a finding and does not make the rewrite change the word. If the meaning, category, or context does not fit, the rejected dictionary entry decides (R1.1). The stricter variant (keep "prefer the approved dictionary verb" for same-context verbs) was not chosen.

#### 2026-12-30 06:33:12.623+01:00 - Prefer the approved dictionary word over a same-meaning technical entry (user decision)

When a rejected dictionary entry and an approved technical-noun or technical-verb entry have the same meaning and the dictionary entry gives an approved alternative, the technical entry does not justify the use (R1.12 rule data: if an approved dictionary verb gives the same information, use it). The use is rejected (R1.1) and the dictionary alternative is the fix. Applied in the review skill (precedence by meaning) and in Step 2b of the rewrite skill and agent; no vocabulary-specific example words are named (ACC-011). This decision supersedes the `delete` -> R1.12 verdict recorded in `tests/fixtures/ste100-review/review-walkthrough.md`; the ACC-002 "meaning matches" evidence predates it; the fixture stays unchanged as a dated record.

#### 2026-12-30 00:33:44.889+01:00 - Walkthroughs driven through `session.command` on a private OpenCode server

`opencode run` (2.6.7) does not expand custom slash commands, so the recorded walkthroughs ran each command with `session.command` against a private `opencode serve` started in the temporary project (sessions archived; the user's background service and global configuration untouched). Confirmation turns used `session.prompt` in the same session. ACC-009 is left unchecked for an orchestrator/user decision because of two recorded model-judgment deviations (R-004 disposition, `approach` in the free-form run).

#### 2026-12-29 23:31:32.978+01:00 - Recommendation section introduction found by content, not by ID

The skill finds the recommendation section-introduction entry by its content (it only states that the recommendations are not rules and has no example, note, or text items), not by the hard-coded `GR-0`, so a custom rules file stays supported. A recommendation with no occasion in the text is "followed" with the reason stated, so the section keeps the two REQ-003 verdicts only.

#### 2026-12-29 23:15:17.183+01:00 - Dictionary vs technical word by source and type

A dictionary entry is an entry with `source == "STE100:9"` and a `type_` that is not `TN`/`TV`; every other entry is a technical word. The skill/agent/command texts rely on this rule only and do not describe or list technical-word types or categories of ASD-STE100 Issue 9 (user decision; supersedes the source-only wording of the 22:57 decision).

#### 2026-12-29 23:15:17.183+01:00 - Scope trimmed; command-body delegation; flag conflict is an error

Dropped `--then-review`, the recorded agent-path walkthrough, and the per-rule checked-unit report field. `/ste100-review` delegates from the command body instead of `agent:`/`subtask:` frontmatter. `--pragmatic` with `--review-input` is an error (user decisions).

#### 2026-12-29 22:57:53.802+01:00 - Vocabulary-agnostic lookup, precedence by meaning

The reviewer and the rewriter do not know which vocabularies are loaded. Every entry whose source is not ASD-STE100 Issue 9 is a technical word; it justifies a use only when its meaning and usage note match the text, and it never makes a rejected ASD-STE100 word acceptable in the ASD-STE100 sense. The skill/agent/command texts name no other vocabulary (user decision).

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
- a411583: second refinement applied.
- 5a9c949: third refinement applied.
- d41ab5d: Phase 100, reviewer skill.
- 4352818: Phase 110, reviewer subagent.
- 8f76f2f: fourth refinement applied.
- ebad5c5: Phase 120, commands.
- 9c2a8b1: Phase 130, ste100-rewrite alignment.
- eeb190a: Phase 140, bundle and test pin check.
- 121fbe9: Phase 150, docs and walkthrough fixtures.
- dcb0f05: ACC-009 correction, hardened review-input re-check.
- 65169a4: feat status set to `review`.
- 3aee4e8: review findings addressed (first review).
- 13386fe: review findings addressed (second review); final implementation head.
- PR #28: `feat-26-ste100-reviewer` into `dev`.
- PR #28 merged as de98da9.
- Issue #27: `ASDSTE100_MCP_USE_STE100_TECHNICAL_WORDS` has no effect (found in Phase 150).
- fe2a09b: feat reopened for technical-word precedence (REQ-013, ACC-012, Phases 170-180).
- 137ebd8: Phase 170, technical-word precedence (harness files, bundle, plan).
- cbd4ce2: ACC-012 re-run recorded.
- PR #30: second round into `dev`.
- 93c9fc3: Phase 170 review findings addressed; final implementation head (second round).
- PR #30 merged as 5a4c7d2.

### More Information

None.
