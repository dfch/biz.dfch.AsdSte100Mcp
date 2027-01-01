# Walkthrough notes: ste100-review / ste100-rewrite harness

Instruction files under test (read in full before the walkthrough):
`.opencode/command/ste100-review.md`, `.opencode/skill/ste100-review/SKILL.md`,
`.opencode/command/ste100-rewrite.md`, `.opencode/skill/ste100-rewrite/SKILL.md`.
No `ste100-review` subagent was installed. I used the command's step 2
"subagent not installed" path: I loaded the skill and ran its method in the
main session with direct MCP calls.

MCP calls made: `rules_overview(type_="rule", brief=False)` (53 rules),
`rules_overview(type_="recommendation")` (GR-0 to GR-8; GR-0 removed, so 8
remain), `rules_examples(id_="R4.3")` (31 items, not truncated),
`rules_examples(id_="R1.5")` (49 items), `rules_examples(id_="R1.12")` (76
items), plus `word_find_many` batches for every candidate, the function
words, and the replacement words. For step 5, I called `rules_overview(type_="rule")`
and `word_find_many` again for every word of the rewritten text.
I did not call `word_fuzzy` or `word_synonym`, because no word was
unresolved and each rejected word had MCP alternatives.

## Steps

### Step 1: `/ste100-review /tmp/ste100-wt2/sample.md` (issues mode)
- I parsed the input: one readable file, with the default mode `issues`.
- I ran skill Steps 1 to 7 (Step 8 was skipped because there was no previous annotation).
- Result: 6 blocks (H-001, H-002, P-001, H-003, L-001, U-001). 47 word tags:
  13 ✓, 5 TN, 22 TN?, 7 ✗. 38 word-table rows: 31 permitted, 7 rejected.
  Rules: 35 kept, 5 broken (R1.1, R3.6, R5.1, R5.2, R8.1), 13 not applicable.
  GR: 8 followed. STE lists: 1 of 1 correct. Findings: W-001 to W-007, R-001 to R-005.
- Files written (new files, so no question was asked):
  - `/tmp/ste100-wt2/sample.ste100-review.md`
  - `/tmp/ste100-wt2/sample.ste100-review-annotated.md`

### Step 2: `/ste100-review /tmp/ste100-wt2/full/sample.md --annotate full`
- This is the same text in a different directory. Every block is shown in full, and function words get `[·]`
  (33 occurrences). The untouchable block also shows its original in a code block.
- I reused the word lookups from step 1, because they are from the same session and the text is identical. The rule data was
  already live from the same session.
- Files written:
  - `/tmp/ste100-wt2/full/sample.ste100-review.md`
  - `/tmp/ste100-wt2/full/sample.ste100-review-annotated.md`
- The report is the same as the step 1 report, except for the paths and the "Annotation: full"
  line.

### Step 3: `/ste100-review /tmp/ste100-wt2/sample.md --annotate off`
- The review ran with mode off. Step 5 of the skill still ran internally. The report would be the same
  as the step 1 report, with these changes:
  - Header: `Annotation: off — not requested`.
  - Section 3: `3. Annotated Text` / `   not requested` (the block index is not
    given, because the Report Contract gives the block index only for "File target", and
    "Mode off: 'not requested'").
- Command step 4: `sample.ste100-review.md` exists. I asked: "The file
  /tmp/ste100-wt2/sample.ste100-review.md exists. Do you want me to overwrite it?"
  The answer was "no", so nothing was written.
- Command step 4 (`--annotate off`): I told the user that
  `/tmp/ste100-wt2/sample.ste100-review-annotated.md` is from an earlier run,
  does not match the new report, and was not changed or deleted.
- Files written: none. (Under command step 3, the report is relayed in chat only.)

### Step 4: `/ste100-rewrite /tmp/ste100-wt2/sample.md --review-input /tmp/ste100-wt2/sample.ste100-review.md`
- Flags: strict mode (the default), review input readable, annotation mode `issues`.
  There was no `--pragmatic` flag, so no conflict.
- I loaded both skills (the rewrite procedure, and the review "Annotation Contract").
- Dispositions: 12 findings, all **fixed**. 0 kept-with-reason, 0 not
  reproducible, 0 deferred.
- Rewrite: P-001 has 3 sentences (EXPIRED, "at intervals of 1 hour", active voice,
  the semicolon removed). L-001 has 6 steps (GO NEAR, "Do a test of", "that follows",
  "in ten seconds or less", ERASE). The source step 3 was divided into steps 4, 5, and 6 (R9.1).
- Self-check: the longest sentences are 16, 13, and 11 words. 0 contractions, 0 "has/have
  been", 0 "should", 0 semicolons, and 0 -ing. Both "If" clauses come first. remove/erase
  are kept as two different meanings.
- The diff shown in chat:

```diff
--- sample.md
+++ sample.ste100-rewrite.md
@@ -2,13 +2,16 @@
 
 ## Description
 
-The webhook service removes old entries from the queue every hour. The configuration file is read by the server at startup; it contains the webhook address and the retry limit.
+The webhook service removes expired entries from the queue at intervals of 1 hour. The server reads the configuration file at startup. The configuration file contains the webhook address and the retry limit.
 
 ## Procedure
 
-1. Approach the server rack and make sure that the power cable is connected.
-2. Test the webhook with the command below.
-3. If the webhook does not send a message within ten seconds after you push the test button on the panel, delete the queue file and start the service again.
+1. Go near the server rack.
+2. Make sure that the power cable is connected.
+3. Do a test of the webhook with the command that follows.
+4. Push the test button on the panel.
+5. If the webhook does not send a message in ten seconds or less, erase the queue file.
+6. If you erased the queue file, start the service again.
 
 ```
 sudo systemctl restart webhookd
```

- Files written:
  - `/tmp/ste100-wt2/sample.ste100-rewrite.md`
  - `/tmp/ste100-wt2/sample.ste100-rewrite-annotated.md`
- I told the user that the annotation is a self-evaluation and gave the `/ste100-review ... --previous ...`
  command.

### Step 5: `/ste100-review /tmp/ste100-wt2/sample.ste100-rewrite.md --previous /tmp/ste100-wt2/sample.ste100-rewrite-annotated.md`
- Steps 1 to 7 ran in full with new lookups. Then Step 8 matched each block by the
  "Rewritten" original of the previous annotation. All 6 blocks had an exact match, with
  "unchanged text".
- Result: 52 tags (22 ✓, 5 TN, 25 TN?, 0 ✗). 37 rows, all permitted. Rules: 40 kept,
  0 broken, 13 not applicable. 0 findings. Delta: 0 resolved, 25 still open (all
  TN?), 0 new, and 0 verdicts changed.
- Files written (mechanical names):
  - `/tmp/ste100-wt2/sample.ste100-rewrite.ste100-review.md`
  - `/tmp/ste100-wt2/sample.ste100-rewrite.ste100-review-annotated.md`

## Verification

- `cmp` with `tests/fixtures/ste100-review/sample.md` of the repository:
  `/tmp/ste100-wt2/sample.md` is unchanged, and `/tmp/ste100-wt2/full/sample.md` is unchanged.
- Files in /tmp/ste100-wt2 (bytes, before this notes file):

| Bytes | File |
|---|---|
| 546 | full/sample.md |
| 6954 | full/sample.ste100-review-annotated.md |
| 20019 | full/sample.ste100-review.md |
| 546 | sample.md |
| 6666 | sample.ste100-review-annotated.md |
| 20006 | sample.ste100-review.md |
| 10241 | sample.ste100-rewrite-annotated.md |
| 618 | sample.ste100-rewrite.md |
| 6861 | sample.ste100-rewrite.ste100-review-annotated.md |
| 16515 | sample.ste100-rewrite.ste100-review.md |

## Explicit checks

(a) **Coverage.** Every in-scope word got a tag. In step 1, each of the 47 content-word
occurrences has a tag, and the 38 word-table rows cover them (the occurrences column adds up to 47).
The 16 function-word base forms were confirmed in batch, and the rejected function word
"within" has its own row and a ✗ tag. In full mode, each function word occurrence has `[·]`.
The step 5 review has 52 tags and 37 rows (the occurrences add up to 52). No word was left without a tag.

(b) **Counts.** The summary counts equal the tag counts. I counted with grep (after I subtracted the legend
line). In step 1 (issues), 12 ✓ are visible and 1 ✓ is in the collapsed H-003 ("Procedure"). That gives 13 ✓,
which is the summary value. In full mode, 13 ✓ are visible. TN 5, TN? 22, and ✗ 7 are the same in both modes.
The rewrite annotation and the step 5 review have 21 visible ✓ + 1 collapsed = 22, TN 5, TN? 25, and
✗ 0. The collapsed blocks are counted, as "All counts are exact" requires.

(c) **R4.3.** The STE list check uses the live `rules_examples(id_="R4.3")` text.
It has one line for each directive sentence of the text/note items: colon, identifier,
uppercase, article, period for a full sentence, no period for a non-sentence, no
comma or semicolon, period after the last item, "refer to the applicable
specifications", no procedural/descriptive mix, DO NOT in safety items, connection
to the text before the colon, layout easy to read, same level, and "an item that
can contain a verb ... you do not use a period". Each line has a ✓, ✗, or – marker.
The verdict is "correct STE list", because no line has ✗.

(d) **"delete".** `word_find_many` gave only `delete` (v, **rejected**,
STE100:9, alternatives ERASE and REMOVE). There was no technical-verb entry. The live R1.12 text
names "delete" in category 2 b) (user interface and application processes).
I applied the review skill Step 4, "No entry for the part of speech":
"A word that the rule text of R1.5 or R1.12 names in a category list or
in an example is not an entry: it does not remove this exception". I also applied the
"Precedence by meaning" rule: a technical verb takes precedence only when there is a
technical-verb *entry*. The rejected dictionary entry decides (R1.1), so the verdict is
rejected, W-007, → ERASE, REMOVE. The rewrite used ERASE ("to remove data from a
medium"). I decided "approach" in the same way (it is named in R1.12 3 d) navigation, but it is not an entry,
and the use is not navigation).

(e) **Collapsed blocks.** Yes, collapsed issues-mode blocks show their original text. H-003 shows
its header with `· ok: all words permitted, all rules kept`, and then `> ## Procedure`. In
the rewrite annotation, the collapsed H-003 shows `Source (lines 7–7):` and then the quote and
`Rewritten: unchanged`.

(f) **Disposition table.** Yes, the header of the rewrite-annotated file holds the full disposition table.
It has all 12 rows, with finding ID, rule ID, quoted span, disposition, and reason/change.

(g) **Permission rules.** I judged them by the skill's "Rules that permit something" text:
- R1.5: **kept** in both reviews (used correctly, example "button" TN).
- R1.12: **not applicable** (no technical verb in the text). "delete" and "approach" are rejected dictionary verbs,
  not misused technical verbs, so they were not counted as a broken permission.
- R8.3 and R8.5: **not applicable** (no parentheses).
- R9.1: **not applicable** in all reviews (a review does not replace words, and the
  rewritten text has no word that needs a replacement).
- No permission rule was judged broken because the text did not use it.

## Instruction problems (ambiguous, contradictory, impractical, guessed)

1. **"Technical word" definition is too wide.** Review skill Step 4: "An entry with
   `source == "STE100:9"` and a `type_` that is not `TN` or `TV` is a
   dictionary entry. Every other entry is a technical word." The live data
   has GOOGLE:2026 and EARS:2011 style-guide entries for THE, IF, WITH, YOU, old,
   and below. Under this rule, all of them are "technical words". By the "another type" and
   "rejected technical-word entry" rules, they then give entries in the Notes list. The result is noise in the Notes list.
   The button entry (GOOGLE, TN) also has `category: "0"`. What I did: I listed them in Notes and let the
   STE100:9 entry decide.
2. **TN? is "permitted" and also a "problem item".** The tag table says TN? is "Permitted, possible
   technical noun". The block-index rule says "'ok' when the block has only permitted tags". But the
   issues-mode table shows a block in full when it has `TN?`, and Step 8 counts
   "each ✗, ?, ⚠, TN?, or TV? tag" as a problem item. Thus H-001 and H-002 have the verdict "ok", but they are
   shown in full, and a clean rewrite gets a delta of "25 still open". What I did: I followed each rule
   literally.
3. **The delta against a rewrite annotation cannot show fixes.** Step 8 says: "match the
   current text to its rewritten original", and then it compares the problem items. The previous items
   are the tags of the *rewritten* text, so the 12 fixed findings never show as
   "resolved" (result: 0 resolved). The disposition table in the header is not
   used by the delta rules. What I did: I reported 0 resolved, and I left the fixes to the disposition table.
4. **A list with no lead-in sentence.** The R4.3 check assumes a lead-in sentence ("Put a colon at the end
   of the first sentence"), and the skill's example has a lead-in. The sample list comes directly after
   the heading "## Procedure". What I did: I marked the colon and "connects to the
   text before the colon" lines as `–` (not applicable) and recorded this in Unresolved Issues.
   A different reviewer could mark ✗ and make R4.3 broken.
5. **Which R4.3 sentences are requirements.** "A requirement is each sentence ... that tells the writer
   what to do". The note "To know which marks or symbols to use, refer to the applicable
   specifications" and the text "An item ... can contain a verb and not be a
   full sentence. Then, you do not use a period" are borderline. The second one duplicates the
   no-period bullet. "Always make sure that the layout ... Use the same level"
   is one item with two directives. What I did: I gave each one its own line.
6. **The R5.2 check in the list check.** "Also check R5.2 (one instruction for each item) for
   a procedural list". It does not say if this line is part of the R4.3 verdict ("correct STE list when no line
   is ✗"). In step 1, R5.2 failed for I1 and I3. What I did: I put R5.2 as an "additional check" line
   that does not change the list verdict, so the verdict is "correct STE list".
7. **R1.4 and plural nouns.** The skill says: "When the text uses an inflected form, that form must be the
   headword or one of the `spellings`". The verdict table says: "form is not the headword or in
   `spellings` → rejected R1.4". The live rule name is "approved forms of *verbs
   and adjectives*", and noun entries have empty `spellings`. If I read the rule literally, "entries" and
   "intervals" are rejected. What I did: I applied R1.4 only to verbs and adjectives.
8. **Function words and auxiliaries.** "auxiliaries" are in scope as function
   words, but "be" in "is connected" is a copula, and "Do" in "Do a test" is a main verb
   (DO meaning 1). What I did: I treated is/does/do-not as confirmed function words, and "Do" (main verb) as a
   content word with a ✓ tag.
9. **The `--annotate off` message.** Command step 4 says: "tell me that it is from an earlier run and does not
   match the new report". This message is unconditional, but in this walkthrough the stale annotation
   matches the new review's content. Also, section 3 of the off-mode report is only "not requested". It
   loses the block index, so a later `--review-input` has no locations except the findings.
10. **Meaning choices in a rewrite.** The "Human choices" rule says that a choice with "two compliant options with a different
    sense" is deferred. For "old", REMAINING, USED, and EXPIRED all change the sense a little. For "delete",
    both ERASE and REMOVE fit. I chose EXPIRED and ERASE and marked both findings as fixed. A stricter reading defers W-001.
    Dividing source step 3 made "push the test button" an explicit step. I put this in the step 5 Unresolved Issues.
11. **Block layout of the rewrite annotation in issues mode.** The instructions do not specify the short
    form of an unchanged "ok" block (Source/Rewritten parts). What I did: header + Source quote + "Rewritten:
    unchanged". The "Changes" line for a block without changes is also not specified. I wrote "Changes: none".
12. **The compliance report is not saved.** `/ste100-rewrite` writes only the rewritten text and
    the annotation ("Do not write any other file"). The compliance report (Changes
    Made, Violations Found, self-check) and the diff stay in chat. Only the disposition
    table is kept in a file, in the annotation header.
13. **The "Passages:" line.** The contract has "[N procedural, M descriptive, X mixed blocks; ...]". It mixes
    passages and blocks, and it does not say how to count heading or untouchable blocks. What I did: "1 procedural,
    1 descriptive, 0 mixed blocks" (headings and code not counted).
14. **The block header path.** `<section heading path>` has no definition for the top-level
    title block. I wrote "(document title)". Step 8 does not say how to give a delta for untouchable blocks. I wrote "0 still open".
15. **Finding numbering.** "Number from 001 in the sequence of the report" (Finding Format)
    and "in the sequence of the text" (Step 5.5) do not conflict here. But it is not stated that
    each prefix counts from 001 separately (it is stated only for free-form reviews in the rewrite skill). I numbered each prefix from 001.
16. **"Read it live every time"** (Step 1.1) versus cost. For step 2 (the same text and the same session), I
    reused the lookups. It is not stated if a second review in the same session must call all lookups again.
17. **The permission rules R1.12 and R9.1.** When a text uses a rejected word that R1.12 names as an
    example (delete), it is not clear if the permission is "used in a way that the rule does not
    allow" (broken) or not used (not applicable). The skill gives no example. I chose not applicable. R9.1 is not practical to
    judge in a review of the final text.
18. **The word count of headings.** "Titles, headings ... count as one word" (R8.6), but the
    words get tags. I showed "counts as one word" in the heading sentence lines. The evidence counts
    ("0 semicolons in 5 sentences") do not include headings. The skill does not say if headings are included.
19. **R1.4 tag marker.** `word[✓]`: "Add `R1.4` when the form matches a `spellings` entry". "read"
    (past participle) and "connected" match `spellings`, so they got `✓ R1.4`. Bare base forms did not.
    This is consistent, but the rule is easy to apply inconsistently when a form is the same as the headword
    (READ/READ).
