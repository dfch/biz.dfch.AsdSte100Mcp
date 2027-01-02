# Annotated-text walkthrough (feat-43, 2027-01-01)

Recorded run of the feat-43 harness texts on `../sample.md` (Task 130.110,
ACC-002 to ACC-006, ACC-010). A Claude Code agent acted as the main
session: it read `.opencode/command/ste100-review.md`,
`.opencode/command/ste100-rewrite.md`, and both skills, and followed them
literally with live `asdste100` MCP lookups. The server was the published
`biz-dfch-asdste100mcp` package with the built-in vocabulary and ruleset
(53 rules) plus four extra vocabulary files from the public
`biz.dfch.AsdSte100TechnicalWords` repository (`vocab-ears.jsonl`,
`cpre-glossary-en.jsonl`, `vocab-rfc2119.jsonl`,
`vocab-google-style-guide.jsonl`). So the recorded files cite entries with
the sources `GOOGLE:2026`, `EARS:2011`, and `CPRE:EN-202608`, and some
verdicts (for example `startup`, `button`, `service` as technical nouns)
come from these files. The feat-26 walkthroughs used the built-in
vocabulary only. The `ste100-review` subagent was not installed, so the
commands took their skill path: the subagent return path (the split of the
reply at the annotation header line) and a batch of several files were not
run. The work directory was `/tmp/ste100-wt2`; both copies of `sample.md`
stayed byte-identical to the fixture (checked with `cmp`).

This is a dated record, not a test. It is the second run; a first run on
the first draft (file names `.ste100-annotated.md` / `.ste100-rewritten.md`)
found 19 instruction problems, and the fixes for them are in the texts that
this run used. The fixes listed under "Fixes after the run" and the items
marked "Fixed after the run" in the disposition table came after this run,
so the recorded files show the earlier wording in these places.

| Step | Command | Files |
|---|---|---|
| 1 | `/ste100-review sample.md` (mode `issues`) | `sample.ste100-review.md`, `sample.ste100-review-annotated.md` |
| 2 | `/ste100-review full/sample.md --annotate full` | `full/sample.ste100-review.md`, `full/sample.ste100-review-annotated.md` |
| 3 | `/ste100-review sample.md --annotate off` | none: the report existed and the overwrite question was answered "no"; the command said that the existing annotation file is from an earlier run (see the notes) |
| 4 | `/ste100-rewrite sample.md --review-input sample.ste100-review.md` | `sample.ste100-rewrite.md`, `sample.ste100-rewrite-annotated.md` |
| 5 | `/ste100-review sample.ste100-rewrite.md --previous sample.ste100-rewrite-annotated.md` | `sample.ste100-rewrite.ste100-review.md`, `sample.ste100-rewrite.ste100-review-annotated.md` |

Results:

- Step 1: 47 word tags, 7 rejected words (W-001 to W-007), 5 broken rules
  (R-001 to R-005). The recorded run judged the procedure list a correct
  STE list: it marked the lead-in requirements "not applicable", because
  the list comes directly after a heading. With the final text (a list
  with no lead-in sentence fails these requirements), it is not a correct
  STE list.
- `delete` is rejected under R1.1 (W-007; alternatives ERASE, REMOVE): it
  has a rejected dictionary verb entry and no technical-verb entry; the
  R1.12 rule text names it only in a category example, which "is not an
  entry" (ACC-010).
- Step 4: all 12 findings fixed. The full disposition table is in the
  header of `sample.ste100-rewrite-annotated.md`.
- Step 5: 0 findings. The delta gave "0 resolved, 25 still open, 0 new",
  and all 25 were `TN?` words. After the run, `TN?`/`TV?` is no longer a
  problem item (see below).
- Coverage and counts: every in-scope word has a tag, and the summary
  counts equal the tag counts, also for the collapsed block in `issues`
  mode.

The agent's notes, with each instruction problem that it found, are in
`WALKTHROUGH-NOTES.md`.

## Fixes after the run

- `TN?`/`TV?` (possible technical noun or verb) is not a problem item. An
  `issues`-mode block with only such tags is short, and its header names
  the words to confirm. The delta counts them as "to confirm", not as
  "still open".
- With a previous rewrite annotation, the delta also checks each fix of
  the rewriter: "confirmed" or "not confirmed".
- STE list check: a list with no lead-in sentence fails the colon
  requirement and the "connects to the text before the colon" requirement
  (a heading is not a sentence). The extra R5.2 line does not change the
  list verdict.
- R1.4 applies to verbs and adjectives only; a regular plural of a
  permitted noun is permitted.
- "Be", "have", and "do" as main verbs ("Do a test.") are content words;
  as auxiliaries or a copula they are function words.
- MCP alternatives with different meanings (REMAINING, USED, EXPIRED for
  "old") are deferred to human; the rewriter does not choose one. In this
  run the rewriter chose EXPIRED and marked W-001 fixed; with the final
  text, W-001 is deferred to human.

## Disposition of the walkthrough problems

The numbers are the items of `WALKTHROUGH-NOTES.md`.

| Item | Problem | Disposition |
|---|---|---|
| 1 | Other vocabularies give "Notes:" entries for function words | Accepted (user decision; see below) |
| 2 | `TN?` counted as a problem item | Fixed after the run |
| 3 | Delta against a rewrite annotation cannot show fixes | Fixed after the run ("Fixes: confirmed / not confirmed") |
| 4 | List with no lead-in sentence | Fixed after the run (`✗`) |
| 5 | Which R4.3 sentences are requirements | Accepted: the requirement rule of the contract applies; each directive sentence of the rule text gets its own line, also when two lines check similar things |
| 6 | R5.2 line in the list check | Fixed after the run (separate line, no effect on the list verdict) |
| 7 | R1.4 and plural nouns | Fixed after the run (review and rewrite texts) |
| 8 | "be" and "do" | Fixed after the run |
| 9 | `--annotate off` message always given; no block index in an off-mode report | Message fixed after the run (the file "can be out of date"); the missing block index is accepted: with `off`, the user asked for no annotation, so section 3 is "not requested" |
| 10 | Meaning choices in a rewrite | Fixed after the run (deferred to human) |
| 11 | Short block of the rewrite annotation; "Changes" of an unchanged block | Fixed after the run (`· ok · unchanged`, `Changes: none`) |
| 12 | The compliance report is not saved | Accepted: the user chose two files for each command; the disposition table is in the annotation header |
| 13 | The "Passages:" line | Fixed after the run (headings and untouchable blocks are not counted) |
| 14 | Section heading path of the title block; delta of untouchable blocks | Fixed after the run: a heading's path is its own chain of headings (so the title heading H-001 has the path "Webhook service"); `(document start)` is only for blocks before the first heading; an untouchable block gets a delta line only as a new block, or is listed as a removed block |
| 15 | Numbering for each finding prefix | Fixed after the run (Finding Format) |
| 16 | Lookups of a second review in the same session | Fixed after the run (live in each run; re-use inside one run) |
| 17 | Permission rules R1.12 and R9.1 | R1.12 fixed after the run (a rejected example word is an R1.1 finding, not a use of the permission); R9.1 accepted: a review sees only the final text, so R9.1 is "not applicable" unless a sentence shows a failed word-for-word replacement |
| 18 | Headings in the evidence sentence counts | Fixed after the run (sentence counts without headings) |
| 19 | `R1.4` marker on a form that is the same as the headword | Accepted: the run applied it consistently |

## Not changed (user decision)

- Every entry with a source other than `STE100:9` is a technical word, so
  style-guide entries for function words appear in the "Notes:" list
  (feat-26 decision "Dictionary vs technical word by source and type").
  The notes do not change a verdict; they stay.
