---
classification: null
created: '2026-12-31T23:59:47.050+01:00'
id: feat-43-ste100-annotated-text
status: done
type: feat
updated: '2027-01-02T08:51:57.990+01:00'
version: 1.0.0
---

# Feature: ASD-STE100 annotated text for /ste100-review and /ste100-rewrite

## Plan

### Overview

The `ste100-review` report (feat-26) gives a de-duplicated word table and one verdict for each rule for the whole document. It does not show where in the text a verdict applies. A test review of a test document (not part of this repository) showed the effects: words with no entry that the reviewer never looked up were in no word-table row, an approved word used with a wrong meaning was not found (R1.3), R4.3 was "kept" with the evidence "vertical lists used" although several lists had no lead-in sentence and no period after the last item, R5.2 was "kept" although one list item had two instructions, and the summary counts were approximate ("~130 permitted").

This feature adds an **annotated text**. For each construct of the text (paragraph, vertical list, table, heading), it shows the un-annotated original first and then the annotation: a verdict for each word, for each sentence (procedural or descriptive, active or passive voice, verb form, word count against the limit, rules), for each paragraph (type, rules kept and broken), and for each list (the full R4.3 check: "is this a correct STE list?"). The annotation is the source of the word table and the counts in the report, so every in-scope word has a verdict and the counts are exact.

The reviewer writes `<name>.ste100-review.md` and `<name>.ste100-review-annotated.md` next to the source. The rewriter writes `<name>.ste100-rewrite.md` and `<name>.ste100-rewrite-annotated.md` (the annotation of its own result, with its reasoning for each change). The source is never changed. The reviewer accepts a previous annotation as evidence and shows the delta. Tracking issue: #43.

### Requirements

- REQ-001: The `ste100-review` skill defines an **Annotation Contract** (one definition; the rewrite skill and both agents refer to it):
  - The annotated text has one block for each construct, in document order: heading, paragraph, vertical list, table, and untouchable block (code block, frontmatter). Each block has a construct ID (`H-NNN` heading, `P-NNN` paragraph, `L-NNN` list, `T-NNN` table, `U-NNN` untouchable), the source line range, the section heading path, and the construct type (procedural, descriptive, mixed; safety instruction yes or no).
  - Each block starts with the **un-annotated original**, verbatim, then gives the annotation.
  - **Word tags**: every in-scope word gets a tag: permitted (dictionary entry), technical noun or verb with an entry, possible technical noun or verb (no entry, but it fits a technical noun or verb category from the live rule data; it needs a human to confirm), rejected (rule ID, finding ID, alternatives), unresolved (rule ID, finding ID), borderline (human review), element with no vocabulary verdict (an R8.6 element such as a number, an abbreviation, an identifier, quoted text, or a proper noun) or untouchable; words in headings and in parentheses get tags, and R8.5/R8.6 apply to their word count only. Function words that are confirmed get no tag in `issues` mode and a neutral tag in `full` mode; a rejected function word is tagged like every rejected word.
  - **Sentence line**: sentence ID (`S1`, `S2`, ... in the block), kind (instruction in the imperative, descriptive statement), voice for each verb group (active, passive; for a passive, the agent known or unknown, R3.6), verb form or tense (R3.2), word count against the limit of its passage type (R5.1 20, R6.3 25, counted per R8.4-R8.7), number of instructions (R5.2), and the rules that the sentence keeps or breaks.
  - **Block rules line**: for a paragraph, the paragraph-level rules (for example R4.4, R6.4-R6.6) and a summary of the sentence-level results; for a vertical list, an **STE list check** with one line for each requirement of the R4.3 rule text read live with `rules_examples(id_="R4.3")`, each with its evidence, and a verdict "correct STE list" or "not a correct STE list"; a list item is annotated like a sentence.
  - The finding IDs in the tags are the finding IDs of the report.
- REQ-002: The annotation is the source of the report. The review method annotates the text before it writes the word table and the rule matrix:
  - Coverage: every in-scope word of the text has a tag. A word-table row exists for every content-word tag that is not a confirmed function word. The summary counts are exact sums of the tags; the "~" approximations are not permitted.
  - A rule whose checked unit is a sentence, a paragraph, or a list is "kept" in the rule matrix only when no block breaks it; it is "broken" with one finding for each occurrence when a block breaks it. R4.3 is decided by the STE list check of each list, not by the presence of lists.
- REQ-003: Annotation modes: `issues` (default), `full`, `off`.
  - `issues`: a block with a problem (a rejected, unresolved, or borderline tag, a broken rule, a failed list requirement) is shown in full (original, every word tagged, every sentence line, rules line). A block without problems is short: its header line with "ok", the words to confirm (possible technical nouns or verbs), and its original; its tags are counted but not shown. An untouchable block is one line.
  - `full`: every block in full, and confirmed function words get the neutral tag.
  - `off`: no annotated text. The review still does the annotation step internally (REQ-002); only the output is left out.
- REQ-004: The report gets a new section "3. Annotated Text" between "2. Word Table" and the rule matrix (the following sections are renumbered). For a file target it gives the path of the annotation file and an index with one row for each block: construct ID, lines, type, number of sentences, rejected, unresolved, possible technical words, and the block verdict. For inline text, the section contains the full annotated text. With mode `off`, the section says "not requested".
- REQ-005: File outputs of the review (`/ste100-review` and the skill used directly):
  - For a file target `<dir>/<name>.<ext>`, the review writes `<dir>/<name>.ste100-review.md` (the report) and, unless the mode is `off`, `<dir>/<name>.ste100-review-annotated.md` (the annotation, with a header that names the source file, the report file, the mode, the legend, and the counts). The source file is never changed.
  - The main session writes these files without a question, because they are new files next to the source. If a file exists, it asks before it overwrites it. For inline text, the result stays in chat, and the main session offers to save it.
  - The read-only `ste100-review` subagent writes no file. It returns the report and then the annotation verbatim; the first line of the annotation is its header line `========== ASD-STE100 Annotated Text ==========`, written once. The main session splits the reply before this line, keeps the line in the annotation file, and writes the two files.
  - This supersedes the feat-26 rule "the main session writes a file only after confirmation" for the review of a file target.
- REQ-006: Previous annotation as input: `/ste100-review <target> --previous <path>` (and the subagent, from the caller's prompt) accepts a previous `*.ste100-review-annotated.md` or `*.ste100-rewrite-annotated.md`:
  - The previous annotation is evidence, not authority. The review does all lookups and checks again; it never copies a verdict.
  - Blocks are matched by their un-annotated original text (exact, then the best match in the same section); no fingerprint or hash.
  - Each block gets a delta line: unchanged, changed (with the resolved, still open, and new items), new block, or removed block (a block of the previous annotation with no match). Each tag whose verdict differs from the previous annotation is marked "verdict changed", with the reason.
  - The report summary gives the delta counts: resolved, still open, new, and the possible technical words to confirm (not problem items).
  - With a previous rewrite annotation, each change and each "fixed" disposition is confirmed (the problem is not in the current text) or not confirmed.
- REQ-007: Rewrite outputs (`/ste100-rewrite`, the `ste100-rewrite` skill, and the `ste100-rewrite` agent), in strict mode:
  - For a file target, the rewrite writes `<dir>/<name>.ste100-rewrite.md` (only the rewritten text, with the same construct structure and untouchables as the source) and, unless the mode is `off`, `<dir>/<name>.ste100-rewrite-annotated.md`. The source file is never changed; the in-place write-back of feat-26 is replaced. The command shows the unified diff between the source and the rewritten file in chat. If an output file exists, it asks before it overwrites it.
  - The rewritten annotation uses the Annotation Contract on the rewritten text. Each block shows the un-annotated source construct, the un-annotated rewritten construct, the annotation of the rewritten construct, and a "Changes" list: each change as `old -> new`, the rule ID, and the finding ID with its disposition when a review was the input, or the reason.
  - The header labels the file as a self-evaluation by the rewriter, not an independent review, and tells the user to run `/ste100-review` on the rewritten file.
  - The command takes `--annotate issues|full|off` (default `issues`). Pragmatic mode makes no annotation (it has no MCP lookups) and says so.
  - The read-only `ste100-rewrite` subagent writes no file; it returns the rewritten annotation after its report, with the same delimiter convention as REQ-005 (`========== ASD-STE100 Rewritten Annotated Text ==========`).
- REQ-008: File naming: `<name>` is the source file name without its last extension. Reviewing a rewritten file gives `<name>.ste100-rewrite.ste100-review.md` and `<name>.ste100-rewrite.ste100-review-annotated.md`; the names are mechanical and not shortened.
- REQ-009: The skill and agent texts stay vocabulary-agnostic (feat-26 REQ-002/ACC-011): no source tag other than `STE100:9`, and no named vocabulary, word list, technical-word type, or category beyond the feat-26 rule.
- REQ-010: The `ste100-review` skill goes from 1.0.0 to 1.1.0 and the `ste100-rewrite` skill from 1.2.0 to 1.3.0. The harness bundle stays at 8 files and is regenerated in each commit that changes `.opencode/`. README ("Installing the harness files" list), AGENTS.md (ste100 harness content bullets), and CHANGELOG `[Unreleased]` reflect the new outputs and flags.
- REQ-011: Repo conventions hold: branch `feat-43-ste100-annotated-text`; plan per the feat-numbering convention; gates green (ruff format/check, unittest on Python 3.11-3.14, harness-bundle parity; pylint advisory); PR into `dev`; a `feat-reviewer` pass; feat closed out to `status: done` after the merge; issue #43 closed.
- REQ-012: Clarifications of the feat-26 word and rule method that the walkthrough found, in the `ste100-review` skill, the `ste100-rewrite` skill, and the `ste100-rewrite` agent (same wording where the texts share a rule):
  - A word that the rule text of R1.5 or R1.12 names in a category list or an example is not an entry; it does not remove the "rejected dictionary entry for that part of speech" exception. The "No entry" verdict rows apply only when there is no rejected dictionary entry for the part of speech either.
  - In a free-form review every claim is a finding; in a `ste100-review` report only an item with a finding ID is a finding, and its other verdicts get no disposition row.
  - A rule that gives a permission (R1.5, R1.12, R8.3, R8.5, R9.1) is kept when the text uses the permission correctly, not applicable when the text has no occasion for it, and never broken because the text does not use it.
  - "Be", "have", and "do" are function words only as auxiliaries or as a copula; as a main verb they are content words with their own lookup, tag, and word-table row (review skill Step 3).
  - A word finding whose MCP alternatives give different meanings, where the text does not make clear which one is intended, is deferred to human with all alternatives; the rewriter does not choose one (rewrite skill and agent). The same applies to a rejected word that the rewriter's own scan finds.

### Acceptance Criteria

- [x] ACC-001: for REQ-001 -- the `ste100-review` skill has an "Annotation Contract" section with the construct IDs, the original-first rule, the legend of word tags, the sentence line, the block rules line, and the STE list check from the live R4.3 rule text; the rewrite skill and both agents refer to it and do not repeat it.
- [x] ACC-002: for REQ-001/REQ-002/REQ-003/REQ-004 -- a recorded review walkthrough under `tests/fixtures/ste100-review/` on `sample.md` shows: the annotation file with the original first in each block; a tag on every in-scope word; the sentence lines with voice, verb form, and word count; the passive in the description; the semicolon; the sentence over 20 words; the STE list check of the procedure list with its verdict; the code block as one untouchable line; exact summary counts that equal the tag counts; and the report section "3. Annotated Text" with the index.
- [x] ACC-003: for REQ-003 -- the walkthrough shows the `issues` and the `full` mode on the same text, and `off` gives no annotation file and "not requested" in section 3. Met with an exception: the `off` run did not write its report (the overwrite question was answered "no"), so the "not requested" section 3 is recorded as the planned output, not as a file.
- [x] ACC-004: for REQ-005/REQ-008 -- the walkthrough shows the two review files next to the source, the source unchanged, and the overwrite question when a file exists.
- [x] ACC-005: for REQ-006 -- the walkthrough runs `/ste100-review` on the rewritten file with `--previous` set to the rewritten annotation and shows the delta lines and the delta counts; at least one verdict of the previous annotation is not copied but re-checked. Met with exceptions: the recorded run predates the "to confirm" count and the "Fixes: confirmed / not confirmed" rule, and it had 0 resolved items and 0 verdict changes, so these delta paths are specified but not recorded.
- [x] ACC-006: for REQ-007 -- the walkthrough runs `/ste100-rewrite` on `sample.md` with the review as input and shows `sample.ste100-rewrite.md`, `sample.ste100-rewrite-annotated.md` with source, rewritten, annotation, and Changes in each changed block, the self-evaluation label, the diff in chat, and the source unchanged.
- [x] ACC-007: for REQ-009 -- a search of the changed skill, agent, and command files for the pattern `[A-Z][A-Z0-9]*:[0-9]+` finds no tag other than `STE100:9`.
- [x] ACC-008: for REQ-010 -- skill versions 1.1.0 and 1.3.0; the bundle carries 8 files and regeneration gives no diff; README, AGENTS.md, and CHANGELOG are updated.
- [x] ACC-009: for REQ-011 -- all gates green; PR CI green on all four legs; PR targets `dev`; `feat-reviewer` pass done; feat closed out and issue #43 closed after the merge.
- [x] ACC-010: for REQ-012 -- the REQ-012 clarifications are in the texts; the repeated walkthrough shows the technical-verb example word with a rejected dictionary entry rejected with the stated reason.

### Scope

#### Included

- Annotation Contract, method step order, modes, report section 3, and the `--previous` delta in the `ste100-review` skill.
- `ste100-review` subagent and `/ste100-review` command: `--annotate`, `--previous`, file outputs, delimiter.
- `ste100-rewrite` skill, subagent, and `/ste100-rewrite` command: rewritten file, rewritten annotation, `--annotate`, no in-place write-back.
- Bundle regeneration (stays 8), README, AGENTS.md, CHANGELOG.
- A recorded walkthrough on `tests/fixtures/ste100-review/sample.md`.

#### Explicitly Out Of Scope

- Changes to the MCP server code, tools, resources, or the bundle generator.
- An automated (code) annotator or a machine-readable (JSON) annotation format.
- Color or HTML output; the annotation is plain Markdown that is readable in a terminal.
- A text fingerprint or hash for the `--previous` match (feat-26 decision "No text fingerprint" stays).
- Committing review or annotation files of user documents; fixtures use `sample.md` only.
- Cutting a release.

### Dependencies

#### Depends On

- FEAT feat-26-ste100-reviewer: the reviewer skill, subagent, commands, finding format, and review-as-input (done).

### Design Notes

Annotation layout (example from the design discussion, `issues` mode):

```
### P-001 · line 5 · Webhook service › Description · DESCRIPTIVE

> The webhook service removes old entries from the queue every hour. ...

S1  The webhook[TN?] service[TN] removes[✓ R1.4] old[✗ R1.1 W-001 → REMAINING, USED, EXPIRED] ...
    ▸ DESCRIPTIVE · ACTIVE "removes" · simple present · 11/25 ✓ R6.3
...
Rules  ✓ R6.3 max 19/25 · ✗ R3.6 R-001 · ✗ R8.1 R-002
```

Legend: `✓` permitted, `TN`/`TV` technical noun or verb with an entry, `TN?`/`TV?` possible technical noun or verb (no entry, category fit, human to confirm), `✗` rejected, `?` unresolved, `⚠` borderline (human review), `〔...〕` one-word element or untouchable, `·` confirmed function word (`full` mode only).

The original comes first in each block (user decision), so a reader reads the text before the tags, and the original is also the anchor for the `--previous` match.

The rewritten annotation is a self-evaluation. It does not replace an independent review: the loop is review -> rewrite (+ rewritten annotation) -> review of the rewritten file with `--previous`. The second review re-checks everything, so an error of the rewriter cannot pass silently.

### Related Decisions

- feat-26-ste100-reviewer, "No text fingerprint": the `--previous` match uses the original text, not a hash.
- feat-26-ste100-reviewer, resolved question 6 ("Output: chat by default; write only after confirmation"): superseded for file targets by REQ-005 and REQ-007.

### Task List

#### Phase 100: Review skill

- [x] Task 100.100: Add the Annotation Contract (REQ-001) to `.opencode/skill/ste100-review/SKILL.md`.
- [x] Task 100.110: Change the review method so the annotation comes before the word table and the rule matrix; add the coverage rule, exact counts, and the block-based rule verdicts (REQ-002).
- [x] Task 100.120: Add the modes (REQ-003), the report section "3. Annotated Text" with renumbering (REQ-004), the file outputs and naming (REQ-005, REQ-008), and the previous-annotation procedure (REQ-006). Bump to 1.1.0. Regenerate the bundle in the same commit.

#### Phase 110: Review subagent and command

- [x] Task 110.100: Update `.opencode/agent/ste100-review.md`: annotation step, `--previous` input from the caller's prompt, return of report and annotation with the delimiter.
- [x] Task 110.110: Update `.opencode/command/ste100-review.md`: `--annotate`, `--previous`, file outputs next to the source, overwrite question, inline offer. Regenerate the bundle in the same commit.

#### Phase 120: Rewrite skill, subagent, and command

- [x] Task 120.100: Update `.opencode/skill/ste100-rewrite/SKILL.md`: rewritten file, rewritten annotation with Changes per block, self-evaluation label, `--annotate`, pragmatic mode without annotation; bump to 1.3.0.
- [x] Task 120.110: Update `.opencode/agent/ste100-rewrite.md`: return the rewritten annotation after the report with the delimiter.
- [x] Task 120.120: Update `.opencode/command/ste100-rewrite.md`: outputs next to the source, diff in chat, no in-place write-back, overwrite question, `--annotate`. Regenerate the bundle in the same commit.

#### Phase 130: Docs and verification

- [x] Task 130.100: Sync README, AGENTS.md, and CHANGELOG `[Unreleased]`.
- [x] Task 130.110: Record the walkthrough (ACC-002 to ACC-006) under `tests/fixtures/ste100-review/`.
- [x] Task 130.115: Apply the REQ-012 clarifications and the file names of the 2027-01-01 decision; repeat the walkthrough (Task 130.110) with the final texts.
- [x] Task 130.120: Run the ACC-007 source-tag search and the gates (ruff format/check, unittest 3.11-3.14, bundle parity; pylint advisory).

#### Phase 140: PR, review, closeout

- [x] Task 140.100: Push the branch and open the PR into `dev`; CI green on all four legs.
- [x] Task 140.110: Run a `feat-reviewer` pass and address its findings.
- [x] Task 140.120: After the merge, close out the feat to `status: done` and close issue #43.

## Progress

### Current Status

**As of 2026-12-31**: Plan created from issue #43 on branch `feat-43-ste100-annotated-text`. Next: Phase 100.

**As of 2027-01-01 00:05**: Phases 100-120 and Task 130.100 are implemented (not yet committed): the Annotation Contract, method Steps 5 (annotate) and 8 (previous annotation), modes, report section 3, and output files in the `ste100-review` skill (1.1.0); the subagent and command; the rewritten annotation and output files in the `ste100-rewrite` skill (1.3.0), subagent, and command; README, AGENTS.md, CHANGELOG. Bundle regenerated (8 files); ruff and the unittest suite are green; the ACC-007 source-tag search finds no tag. Next: Task 130.110 (walkthrough, running), then 130.120 on all four Python versions.

**As of 2027-01-01 00:20**: Phase 130 is complete (not yet committed). The walkthrough is recorded in `tests/fixtures/ste100-review/annotated-walkthrough-2027-01-01/` (ACC-002 to ACC-006). It found 19 instruction problems; the 7 that belong to this feature are fixed in the texts after the run (listed in the fixture README); the other ones are in the feat-26 word method and are follow-ups. Bundle regenerated (8 files); ruff, unittest on Python 3.11-3.14, the bundle drift test, and the ACC-007 search are green. ACC-001 to ACC-008 are met; ACC-009 is open. Next: commit (user approval), then Phase 140.

**As of 2027-01-01 07:08**: Phase 130 is complete (not yet committed). File names changed per the 2027-01-01 decision; the REQ-012 clarifications are in the texts. The walkthrough was repeated with these texts and is recorded in `tests/fixtures/ste100-review/annotated-walkthrough-2027-01-01/` (the first run is replaced). Fixes after the second run (listed in the fixture README): `TN?`/`TV?` is not a problem item; the delta confirms the fixes of a previous rewrite annotation; a list with no lead-in sentence fails R4.3; R1.4 applies to verbs and adjectives only. Bundle regenerated (8 files); ruff, unittest on Python 3.11-3.14, and the ACC-007 search are green. ACC-001 to ACC-008 and ACC-010 are met; ACC-009 is open. Next: commit (user approval), then Phase 140.

**As of 2027-01-01 08:36**: Committed (88b9ed8 plan, 3c8adc8 implementation) and pushed; PR #44 into `dev` is open (Task 140.100; CI pending). The `feat-reviewer` pass is done (Task 140.110): findings E1-E5, G1-G9, D1-D5, S1, I2 are applied (committed in cc18d79); I1 (example from `sample.md`) is not applied, because the invented example keeps the contract independent of the fixture. The subagent return path and a batch review are specified but not recorded (fixture README). Status: `review`. Next: commit the review fixes, push, CI green on all four legs, merge, closeout (Task 140.120).

**As of 2027-01-01 09:04**: PR #44 CI at cc18d79 is green on all four legs (build 3.11, 3.12, 3.13, 3.14) and CodeQL passed (Task 140.100). A second `feat-reviewer` pass on cc18d79 only (delta review) confirmed the fixes and found E-new-1 (meaning-choice rule: "different meanings, context clear" had no rule), G-new-1 to G-new-3, D-new-1 to D-new-4, S-new-1, I-new-1, I-new-2; all are applied. ACC-009 stays open until the merge and the closeout. Next: push the delta fixes, CI green, merge, closeout (Task 140.120).

**As of 2027-01-02 08:52**: Done. The delta-review fixes are committed (06bbd0f, final implementation head). PR #44 CI at 06bbd0f is green on all four legs (build 3.11, 3.12, 3.13, 3.14) and CodeQL passed. PR #44 merged into `dev` at 2027-01-02T07:51:35Z (merge commit 2a4e773). Issue #43 is closed. ACC-001 to ACC-010 are met (ACC-003 and ACC-005 with the recorded exceptions). Status is `done`. Follow-up (optional): a live run of `/ste100-review` in OpenCode with the `ste100-review` subagent installed, on two files, to exercise the subagent return path and the batch split before the next release.

### Blockers

- None.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2027-01-02 08:51:57.266+01:00 - Closeout

PR #44 merged into `dev` (2a4e773). Feat closed out to `status: done` (Task 140.120, ACC-009); issue #43 closed.

#### 2027-01-01 09:04:00.000+01:00 - Delta review findings applied

Rewrite chooses an alternative when all give the same meaning or the text makes clear which meaning is intended, else defers (skill Pass 1, Human choices, agent Pass 1 and Step 2d; CHANGELOG); meaning-choice words in the "Unresolved Issues" definitions; header-line wording in both agent tables and REQ-005; inline annotation without header line; batch "could not review" lines removed before writing; unchanged-block forms of the rewritten annotation; R1.4 table row for verbs and adjectives; inline self-evaluation hint; fixture README disposition rows 5, 9, 14, 17 and intro; re-wrapped paragraphs.

#### 2027-01-01 08:36:00.000+01:00 - feat-reviewer findings applied (Task 140.110)

E1 (fixture README named the wrong server configuration: the run also loaded four vocabulary files of the public `biz.dfch.AsdSte100TechnicalWords` repository), E2 (Pass 1 chose among alternatives), E3 (R1.4 noun rule in the rewrite texts), E4 (delimiter line is the first header line, written once), E5 (example count), G1 (batch split), G3/G4 (rewrite off warning, conditional closing message), G5/G6 (pragmatic file output and template line), G7 (disposition of all 19 walkthrough items), G8 (CHANGELOG), G9 (README, AGENTS.md), D1-D5, S1, I2.

#### 2027-01-01 07:08:51.430+01:00 - Second walkthrough recorded, fixes applied

File names and REQ-012 applied; second walkthrough on `sample.md` recorded (replaces the first). Four fixes after the run; the open walkthrough items and their dispositions are in the fixture README.

#### 2027-01-01 00:20:00.000+01:00 - Walkthrough recorded, fixes applied

Walkthrough on `sample.md` (five steps: review issues/full/off, rewrite with review input, review of the rewritten file with `--previous`). Fixes after the run: collapsed `issues` blocks show their original and are counted; tag counting; headings and parenthesized text get word tags; STE list check requirement rule and `–` marker; delta line forms; disposition table in the rewritten annotation header; `--annotate off` warns about an older annotation file.

#### 2027-01-01 00:04:59.875+01:00 - Phases 100-120 implemented

Review skill, subagent, and command; rewrite skill, subagent, and command; docs. Not yet committed.

#### 2026-12-31 23:58:46.068+01:00 - Created

Plan created from issue #43 and the design discussion.

### Decisions Made

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2027-01-01 07:30:12.000+01:00 - Notes noise accepted; be/do and meaning choices added (user decision)

The "Notes:" entries that other loaded vocabularies give for function words stay as they are (feat-26 decision "Dictionary vs technical word by source and type" unchanged). Added to REQ-012: "be", "have", "do" as main verbs are content words; alternatives with different meanings are deferred to human, not chosen by the rewriter.

#### 2027-01-01 06:52:38.038+01:00 - File names; feat-26 method clarifications in scope (user decision)

File names: `/ste100-review` writes `<name>.ste100-review.md` (the report, as before) and `<name>.ste100-review-annotated.md`; `/ste100-rewrite` writes `<name>.ste100-rewrite.md` (the rewritten text, as before) and `<name>.ste100-rewrite-annotated.md`. An `annotated` file always holds the annotated text word for word, of the original (review) or of the rewritten text (rewrite). This replaces the names `.ste100-annotated.md`, `.ste100-rewritten.md`, and `.ste100-rewritten-annotated.md` of the first draft. The three walkthrough follow-ups are fixed in this feat, not in new issues (REQ-012).

#### 2026-12-31 23:58:46.068+01:00 - Original first, separate files, rewriter annotates its own result (user decision)

Each annotated block starts with the un-annotated original. The reviewer writes its report and `<name>.ste100-review-annotated.md`; the rewriter writes `<name>.ste100-rewrite.md` and `<name>.ste100-rewrite-annotated.md` and never changes the source; the reviewer accepts a previous annotation. File names use the existing `.ste100-` suffix convention (`<name>.ste100-review.md`), so all outputs of one source sort together. The rewritten annotation is labeled a self-evaluation; the independent check is the next review with `--previous`.

### Related PRs / Commits

- Issue #43.
- PR #44 (into `dev`): 88b9ed8 (plan), 3c8adc8 (implementation), cc18d79 (review fixes), 06bbd0f (delta-review fixes); merge commit 2a4e773.

### More Information

The design discussion used a test review of a test document that is not part of this repository. No content of that document is committed; the examples use `tests/fixtures/ste100-review/sample.md`.
