# Annotated-text walkthrough (feat-43, 2027-01-01)

Recorded run of the feat-43 harness texts on `../sample.md` (Task 130.110,
ACC-002 to ACC-006, ACC-010). A Claude Code agent acted as the main
session: it read `.opencode/command/ste100-review.md`,
`.opencode/command/ste100-rewrite.md`, and both skills, and followed them
literally with live `asdste100` MCP lookups (the built-in vocabulary and
ruleset of this repository's server; 53 rules). The `ste100-review`
subagent was not installed, so the commands took their skill path. The work
directory was `/tmp/ste100-wt2`; both copies of `sample.md` stayed
byte-identical to the fixture (checked with `cmp`).

This is a dated record, not a test. It is the second run; a first run on
the first draft (file names `.ste100-annotated.md` / `.ste100-rewritten.md`)
found 19 instruction problems, and the fixes for them are in the texts that
this run used. The fixes listed under "Fixes after the run" came after this
run, so the recorded files show the earlier wording in these places.

| Step | Command | Files |
|---|---|---|
| 1 | `/ste100-review sample.md` (mode `issues`) | `sample.ste100-review.md`, `sample.ste100-review-annotated.md` |
| 2 | `/ste100-review full/sample.md --annotate full` | `full/sample.ste100-review.md`, `full/sample.ste100-review-annotated.md` |
| 3 | `/ste100-review sample.md --annotate off` | none: the report existed and the overwrite question was answered "no"; the command said that the existing annotation file is from an earlier run (see the notes) |
| 4 | `/ste100-rewrite sample.md --review-input sample.ste100-review.md` | `sample.ste100-rewrite.md`, `sample.ste100-rewrite-annotated.md` |
| 5 | `/ste100-review sample.ste100-rewrite.md --previous sample.ste100-rewrite-annotated.md` | `sample.ste100-rewrite.ste100-review.md`, `sample.ste100-rewrite.ste100-review-annotated.md` |

Results:

- Step 1: 47 word tags, 7 rejected words (W-001 to W-007), 5 broken rules
  (R-001 to R-005). The procedure list fails the STE list check.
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

## Not changed (user decision)

- Every entry with a source other than `STE100:9` is a technical word, so
  style-guide entries for function words appear in the "Notes:" list
  (feat-26 decision "Dictionary vs technical word by source and type").
  The notes do not change a verdict; they stay.
