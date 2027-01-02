---
name: ste100-review
description: >
  Review technical text or a document against ASD-STE100 Simplified Technical
  English (Issue 9) and report which parts conform and which do not, and why.
  Gives a verdict with a rule citation for each word in scope, for each rule,
  and for each general recommendation, from the live ASD-STE100 MCP data. Use
  when the user asks to review, check, audit, or assess text for ASD-STE100 or
  STE conformance, asks "does this conform to STE100?" or "is this STE?", or
  wants a conformance report before or after a rewrite. Read-only: it never
  changes the text. To rewrite, de-slop, or make text readable, use the
  ste100-rewrite skill instead.
license: AGPL-3.0-or-later
compatibility: opencode claude-code cursor codex gemini-cli goose
metadata:
  standard: ASD-STE100 Issue 9 (2025)
  version: 1.1.0
---

# ASD-STE100 Simplified Technical English — Review Guide

Review a text against ASD-STE100 Issue 9 and report the result. The report
shows which words and rules conform, which do not, and why. Every verdict
cites a rule or recommendation ID from the live MCP ruleset and gives its
evidence.

The review also gives an **annotated text**: the full text again, block by
block (heading, paragraph, list, table). Each block shows the original
first. Then it shows a verdict for each word, a line for each sentence
(type, voice, verb form, word count), and the rules that the block keeps or
breaks. Each vertical list gets an STE list check. The annotation is the
source of the word table and the counts in the report (see "Annotation
Contract").

This skill does **not** rewrite the text. It reads the text, calls the MCP
tools, and writes a report and an annotation. It never changes the
reviewed file. To change the text, use the `ste100-rewrite`
skill. That skill can take this report as input and act on each finding.

Apply this skill in the current conversation with direct MCP tool calls.
It needs the `ste100-rewrite` skill installed, because it reuses sections of
that skill (see below). Two optional companions exist; nothing in this skill
depends on them:

- The `ste100-review` subagent runs this method in an isolated, read-only
  context (large documents, many files). It returns this report verbatim.
- The `/ste100-review` command starts a review of inline text or a file.

## What to reuse from the `ste100-rewrite` skill

Do not repeat this material here. Read it in the `ste100-rewrite` skill and
apply it unchanged:

- **Rule ID Discipline**: cite only IDs with `type_ == "rule"` as rules;
  cite recommendations separately and label them "recommendation"; never
  cite an `information` block.
- **Step 1: Classify the Text**: procedural, descriptive, and safety
  instructions, passage by passage.
- **Untouchables**: code blocks, inline code, identifiers, CLI commands, file
  paths, quoted messages, product names. They count as one word each
  (R8.6), and they get no word verdict.
- **Vocabulary Discipline: Known Part-of-Speech Rulings**: a term can have
  more than one entry; select the entry by the part of speech and meaning in
  the sentence, not the first entry.
- **Error Handling**: an MCP tool failure does not stop the review; mark the
  report as incomplete.

The rule catalog in the `ste100-rewrite` skill is a paraphrase. Use it only
as working guidance. In this report, cite the rule `name` that
`rules_overview` returns (and `rules_examples` where you need the full rule
text).

## MCP tools

| Tool | Use |
|---|---|
| `rules_overview(type_="rule", brief=False)` | The rule set for the rule matrix and for every rule citation. |
| `rules_overview(type_="recommendation")` | The general recommendations. |
| `rules_examples(id_=...)` | Full rule text and examples; the technical noun categories (R1.5) and technical verb categories (R1.12); the vertical-list requirements (R4.3) for the STE list check. |
| `word_find_many(terms=[...])` | The vocabulary scan, max 25 terms in each call. |
| `word_find(term=...)` | A single follow-up lookup. |
| `word_fuzzy(term=...)`, `word_synonym(term=...)` | Suggestions for rejected and unresolved words. |

## Review Method

Do the steps in this sequence.

### Step 1 — Load the rule data

1. Call `rules_overview(type_="rule", brief=False)`. Keep the result as the
   **rule set**, keyed by `id_`. The rule matrix has one row for each entry
   in this list. Read it live in each run of the review (one command or
   one request); a custom rules file can change it. Inside one run, you can
   use a lookup result again for the same word.
2. Call `rules_overview(type_="recommendation")`. Remove the
   section-introduction entry (the entry that only states that the general
   recommendations are not rules; it has no examples, notes, or text items).
   Keep the remaining entries as the **recommendation set**.
3. Entries with `type_ == "information"` are context only. They never get a
   verdict and are never cited.
4. Call `rules_examples(id_="R1.5")` and `rules_examples(id_="R1.12")` (with
   pagination until `truncated` is false) when the text has words that need
   a technical noun or technical verb decision. These calls give the
   categories. Do not use categories from memory.
5. When the text has a vertical list, call `rules_examples(id_="R4.3")`
   (with pagination until `truncated` is false). Its text and note items
   are the requirements of the STE list check (see "Annotation Contract").
   Do not use list requirements from memory.

### Step 2 — Classify and segment

1. Mark the untouchables. Exclude them from the word scan.
2. Split the text into **blocks**: heading, paragraph, vertical list (with
   its lead-in sentence), table, and untouchable block (code block,
   frontmatter). Give each block its construct ID, its source line range,
   and its section heading path (see "Annotation Contract").
3. Classify each block as procedural, descriptive, or mixed. Record each
   block that contains safety instructions (`WARNING`, `CAUTION`). A
   passage is a run of blocks of the same type.
4. Split each block into sentences (a list item is a sentence; a table cell
   is a sentence). Count the words of each sentence per R8.4–R8.7.

### Step 3 — Find the candidates

1. **Multi-word candidates first.** The vocabulary has multi-word headwords,
   and R2.x and R9.3 work on word groups. Find verb + particle groups and
   noun groups of two or more words. Look up each group as a phrase before
   its single words. When the phrase has an entry, the phrase is the
   candidate. When it has no entry, look up its words one by one.
2. **Base form.** Exact-headword lookup does not match inflections. Reduce
   each token to its base form before the lookup: verbs to the infinitive,
   nouns to the singular, adjectives and adverbs to the positive form. Keep
   the inflected form, the part of speech, and the meaning in the sentence
   for each occurrence.
3. **De-duplicate.** Make one list of unique base forms and phrases.
4. **Function words** (articles, pronouns, prepositions, conjunctions,
   auxiliaries, modals) are in scope. Look them up in the same calls.
   "Be", "have", and "do" are function words only as auxiliaries ("is
   read", "has failed", "does not send") or as a copula ("is connected").
   As a main verb ("Do a test.", "The unit has two valves.") they are
   content words: they get their own lookup, tag, and word-table row.

### Step 4 — Vocabulary scan

Look up **every** candidate. The "~100 words, flagged words only" limit of
the `ste100-rewrite` Step 2b does not apply to a review. Call
`word_find_many` with up to 25 terms in each call until all candidates are
done.

For each occurrence, select the entry that matches its part of speech and
meaning in the sentence. Then apply these rules.

**Dictionary or technical word.** An entry with `source == "STE100:9"` and a
`type_` that is not `TN` or `TV` is a **dictionary entry**. Every other entry
is a **technical word**. An entry with an empty or `Unknown` source is a
technical word. Trust the `source` value as it is.

**Technical noun or verb.** A technical word is a technical noun when its
`type_` is a noun type. It is a technical verb when its `type_` is a verb
type. A technical word with any other `type_` cannot justify a use. Report
it in the general "Notes:" list of the word table, not as a finding.

**Precedence by meaning.**

- Dictionary entries decide R1.1–R1.4.
- A technical-word entry justifies a use only when all these conditions are
  true:
  - its meaning (and the usage note on the entry, if there is one) matches
    the use in the text;
  - the use fits a technical noun category (R1.5) or a technical verb
    category (R1.12) from Step 1.
- A technical-word entry never makes a rejected dictionary word acceptable
  in the dictionary sense.
- When a rejected dictionary entry and a technical-word entry exist for the
  same word, these rules apply:
  - **Technical noun.** A technical-noun entry whose meaning and category
    match the use in the text takes precedence over the rejected dictionary
    word. The use is permitted (R1.6/R1.8; the category comes from R1.5).
  - **Technical verb.** A technical-verb entry whose meaning and category
    match the use in the text takes precedence over the rejected dictionary
    word. The use is permitted (R1.12). If an approved dictionary verb gives
    the same instruction just as accurately, the review adds an R1.12 note
    that names that verb. The note is not a finding and not a violation, and
    a rewrite does not change the word because of it. R1.12's sentence "use
    the approved verb" only produces the R1.12 note; it is never a reason to
    reject a technical verb whose meaning and category match.
  - **No fit.** If the meaning, category, or context of the technical entry
    does not fit the use, the rejected dictionary entry decides (R1.1), and
    the dictionary alternative is the fix. Judge the meaning of a rejected
    entry from its alternatives and their examples (a rejected entry often
    has no meanings of its own).
- A technical-word entry with `status == "rejected"` gives a note in the
  general "Notes:" list of the word table, not a rule verdict.

**Approved form (R1.4).** When the text uses an inflected form of a verb or an
adjective, that form must be the headword or one of the `spellings` of the
matched entry. R1.4 does not apply to nouns: a regular plural of a permitted
noun is permitted. Record the matched spelling as the R1.4 evidence.

**No entry for the part of speech.** A word that has entries, but none for
the part of speech used in the text, is handled like a word with no entry
(the "No entry" rows below), when the R1.2, R1.7, and R1.13 rows do not
apply. Exception: when a rejected dictionary entry for that part of speech
exists, the use stays rejected (R1.1). A word that the rule text of R1.5 or
R1.12 names in a category list or in an example is not an entry: it does not
remove this exception.

**Verdicts and citations.**

| Situation | Verdict | Cite |
|---|---|---|
| Approved dictionary entry, same part of speech, same meaning, approved form | permitted | R1.1 (R1.4 when an inflected form matches `spellings`) |
| Rejected dictionary entry for this part of speech and meaning, unless a technical-word entry takes precedence (see "Precedence by meaning") | rejected; give the entry's `alternatives` | R1.1 |
| Approved dictionary word, but used as a different part of speech | rejected | R1.2 |
| Approved dictionary word, but used with a different meaning | rejected | R1.3 |
| Approved dictionary verb or adjective, but the form is not the headword or in `spellings` | rejected | R1.4 |
| Technical noun that passes the precedence conditions | permitted | R1.5; R1.6 when the word is not approved in the dictionary; R1.8 when the noun is from the subject field of the text |
| Technical verb that passes the precedence conditions | permitted; add an R1.12 note when an approved dictionary verb gives the same instruction just as accurately | R1.12 |
| Technical noun used as a verb | rejected | R1.7 |
| Technical verb used as a noun | rejected | R1.13 |
| No entry for this part of speech (no rejected dictionary entry either); used as a noun; fits a technical noun category | permitted | R1.5 |
| No entry for this part of speech (no rejected dictionary entry either); used as a verb; fits a technical verb category | permitted | R1.12 |
| No entry, and no other row applies | unresolved (human review); give `word_fuzzy` and `word_synonym` suggestions | R1.1 |

Show the `source` of the matched entry for every verdict. For a verdict with
no entry, write "no entry".

Do not invent alternatives. When the MCP data gives no alternative, say so.

### Step 5 — Annotate

Annotate every block per the "Annotation Contract", also when the mode is
`off` (then you do not output the annotation, but you use it for Steps 6
and 7).

1. **Tag every word.** Give each in-scope word of each sentence its tag
   from the verdict of its occurrence in Step 4. Every occurrence gets a
   tag, also the second and later occurrences of a word.
2. **Coverage check.** Look for a word with no tag. When you find one, look
   it up (Step 4) and tag it. Do not continue while a word has no tag. A
   word that is in the text but not in the word table is an error of the
   review.
3. **Write a sentence line for each sentence.** Kind, voice of each verb
   group, verb form, word count against its limit, number of instructions,
   and the rules that the sentence keeps or breaks.
4. **Write the block rules line for each block.** For a vertical list, do
   the STE list check: one line for each requirement of the R4.3 rule text
   from Step 1, with its evidence, and the list verdict.
5. **Give the finding IDs.** Write the findings (see "Finding Format") in
   the sequence of the text. Put each finding ID in the tag or line that
   shows the problem.

### Step 6 — Rule matrix

Give **one verdict for each rule** in the rule set, for the whole document.
Take the verdicts from the annotation (Step 5):

- **kept**: the text obeys the rule. Give evidence.
- **broken**: the text breaks the rule. Write one finding for each
  occurrence.
- **not applicable**: the rule has nothing to apply to in this text. Give
  the reason.

**Applicability by passage type.**

- R5.x applies only to procedural passages.
- R6.x applies only to descriptive passages.
- R7.x applies only where safety instructions are present.
- When the text has no passage of that type, the verdict is "not
  applicable", with the reason ("no procedural passage").
- In a mixed block, R5.x applies to its instructions and R6.x to its
  descriptive statements.

**Rules that permit something.** Some rules give a permission, not a
requirement (for example "You can use …" in R1.5, R1.12, R8.3, or R8.5,
and R9.1). Such a rule is **kept** when the text uses the permission
correctly; give one example. It is **not applicable** when the text has no
occasion for it; give the reason. It is **broken** only when the text uses
the permission in a way that the rule does not allow (for example
parentheses for a use that R8.3 does not name); it is never broken because
the text does not use the permission. A rejected word that the rule text
names as an example (for example in the R1.12 category list) is an R1.1
word finding; it is not a use of the permission, and it does not change
the verdict of the permission rule.

**Verdicts from the blocks.** A rule whose checked unit is a word, a
sentence, a paragraph, or a list is **kept** only when no tag, sentence
line, or block rules line breaks it. When one or more break it, it is
**broken**, with one finding for each occurrence. R4.3 is decided by the
STE list check of each vertical list, not by the presence of lists: one
failed list requirement in one list makes R4.3 broken.

**Evidence for kept rules.**

- Give one representative example from the text.
- For a rule kept by absence, state what you examined, for example
  "0 semicolons in 14 sentences" (R8.1) or "0 contractions in 14 sentences"
  (R4.2).
- For a length rule (R5.1, R6.3), give the measured maximum and the average
  sentence length for that passage type.
- Count sentences without headings: "0 semicolons in 14 sentences" counts
  the sentences of paragraphs, lists, and tables. Give the number of
  headings separately when a rule applies to them.

**The word rules (R1.x, R3.1, R9.2).** Take their verdicts from the word
table: a rule is broken when at least one word finding cites it.

**Checked unit (guidance only).** Use the smallest unit that the rule text
names. This unit is not a field in the report.

| Unit | Typical rules |
|---|---|
| Word or word group | R1.x, R2.x, R3.1, R3.3, R3.5, R9.2, R9.3 |
| Sentence | R3.2, R3.4, R3.6, R3.7, R4.1, R4.2, R4.5, R5.1–R5.4, R6.3, R8.x |
| Paragraph or list | R4.3, R4.4, R6.4–R6.6 |
| Passage | R5.5, R6.1, R6.2, R7.x |
| Document | R1.11, R9.1, R9.4 |

When the rule set has a rule that this table does not show, read its text
with `rules_examples(id_=...)` and select the unit from it.

### Step 7 — Recommendations

Give each entry in the recommendation set a verdict: **followed** or **not
followed**. When the text has no occasion for a recommendation, it is
followed; state why ("no Latin abbreviations"). Each "not followed" item is
a `G-` finding. Always label these items "recommendation", never "rule".

### Step 8 — Compare with a previous annotation (only with one)

Do this step only when you get a previous annotation as input (see
"Previous Annotation Input"). Steps 1–7 run in full before this step: the
previous annotation never replaces a lookup or a check.

## Finding Format

Every finding (word, rule, or recommendation) has these fields:

| Field | Content |
|---|---|
| Finding ID | `W-NNN` for a word, `R-NNN` for a rule, `G-NNN` for a recommendation. Number each prefix from 001 separately, in the sequence of the text (`W-001`, `R-001`, and `G-001` can all exist). Each ID is unique in the report and does not change in it. IDs are not stable across separate reviews. |
| Rule or recommendation ID | An ID from the rule set (`W-`, `R-`) or the recommendation set (`G-`). |
| Quoted span | The exact text from the document. This is the anchor: a rewrite finds the finding by this text. Quote enough words to make the span unique. |
| Location | The construct ID, the sentence ID, and the source line (for example "P-006 S3, line 52"; see "Annotation Contract"). This is a hint only. |
| Reason | Why the span breaks the rule or recommendation. |
| Fix or alternatives | The MCP `alternatives`, the `word_fuzzy`/`word_synonym` suggestions, or a short description of the fix. Do not rewrite the full sentence. |

## Report Contract

Write the report in this structure. Do not leave out a section; write
"none" when a section is empty.

````
========== ASD-STE100 Review Report ==========

Text reviewed: [file path, or "inline text"]
Blocks: [H headings, P paragraphs, L lists, T tables, U untouchable blocks]
Passages: [N procedural, M descriptive, X mixed blocks (paragraphs, lists,
  tables; not headings and untouchable blocks); safety instructions: yes | no]
Annotation: [issues | full | off] — [annotation file path | "below" | "not requested"]
Previous annotation: [file path | none]
Validation: [complete | incomplete — reason]

1. Summary
   Words: [P permitted, R rejected, U unresolved] word-table rows
   Word tags: [n tags: a permitted, b technical, c possible technical,
     d rejected, e unresolved, f borderline]
   Rules: [K kept, B broken, A not applicable] of [total in the rule set]
   Recommendations: [F followed, N not followed] of [total in the recommendation set]
   STE lists: [C correct, I not correct] of [L vertical lists]
   Delta (only with a previous annotation): [resolved, still open, new,
     to confirm; with a previous rewrite annotation also fixes confirmed,
     not confirmed]

2. Word Table
   | Base form | Part of speech | Meaning in text | Occurrences | Entry | Source | Verdict | Rule | Finding |
   Function words: [N confirmed in batch; list rejected ones as rows]
   Notes: [technical-word entries with another type, rejected technical-word entries]
   R1.12 notes: [R1.12 — "quoted span" — the approved dictionary verb that
     gives the same instruction; no finding ID]

3. Annotated Text
   File target: the annotation file path, then the block index:
   | Block | Lines | Type | Sentences | Rejected | Unresolved | Possible technical | Verdict | Delta |
   Inline text: the full annotated text (see "Annotation Contract").
   Mode off: "not requested".

4. Rule Matrix
   | Rule ID | Name (from rules_overview) | Verdict | Evidence or reason | Findings |

5. General Recommendations
   | Recommendation ID | Name | Verdict | Evidence or reason | Findings |

6. Findings
   [W-001] R1.1 — "quoted span" — P-002 S2, line 14
     Reason: ...
     Fix or alternatives: ...
   [R-001] ...
   [G-001] ...

7. Unresolved Issues
   [unresolved words with suggestions; decisions that need a human;
    MCP failures]
````

**Word table rules.**

- One row for each unique (base form, part of speech, meaning) of a content
  word, with the number of its occurrences.
- Function words are confirmed in batch and shown as a count. Show each
  rejected function word as a row.
- Untouchables get no row.
- Always list all rejected and unresolved rows in full.
- The "Words" line of the summary counts word-table rows, also the rows of
  rejected function words. Function words confirmed in batch are not
  counted. P, R, and U together equal the number of word-table rows (also
  when you collapse the permitted rows).
- For a large document (more than 50 permitted rows), you can collapse the
  permitted rows to one count for each rule. Offer the full table.
- **All counts are exact.** Count the tags of the annotation (Step 5), also
  the tags of the blocks that `issues` mode does not show in full. Do not
  write approximate counts ("~130"). The "Word tags" count has the `✓`, `TN`,
  `TV`, `TN?`, `TV?`, `✗`, `?`, and `⚠` tags; it does not count `[·]` and
  `〔…〕`. In the "Words" line, a `⚠` row counts as unresolved. The rows of the
  word table and the tags of the annotation agree: each content-word tag that
  is not a confirmed function word has its row.
- An R1.12 note goes in the "R1.12 notes" list, not in the findings. It has
  no finding ID. Its word-table row stays permitted and is not counted as
  rejected. The other notes (a technical-word entry with another type, a
  rejected technical-word entry) go in the general "Notes:" list.

**Rule matrix rules.**

- One row for each entry in the rule set, in the sequence that
  `rules_overview` returns. No other rows.
- No row for an `information` entry.
- The "Findings" column lists the finding IDs of a broken rule.
- The "Evidence or reason" of a kept rule whose checked unit is a sentence,
  a paragraph, or a list names what you examined in the annotation (for
  example "R4.3: 4 of 4 lists pass the STE list check").

**Block index rules.** One row for each block of the annotation, in the
sequence of the text, also in `issues` mode. The "Verdict" is "ok" when the
block has only permitted tags and kept rules, else the list of rule IDs
that the block breaks. The "Delta" column is empty without a previous
annotation.

## Annotation Contract

The annotated text repeats the full text, block by block, in the sequence
of the text. The `ste100-rewrite` skill and both agents use this contract
too; they do not repeat it.

**Blocks and construct IDs.** Number each kind of block from 001, in the
sequence of the text:

| ID | Block |
|---|---|
| `H-NNN` | Heading |
| `P-NNN` | Paragraph |
| `L-NNN` | Vertical list, with its lead-in sentence |
| `T-NNN` | Table |
| `U-NNN` | Untouchable block: code block, frontmatter |

Sentence IDs (`S1`, `S2`, ...) start again in each block. A list item is a
sentence: `I1`, `I2`, ... for the items, `Lead` for the lead-in sentence; a
nested item is `I2.1`. A table cell is a sentence: `R2C3` (row 2, column 3).

**Block layout.** Each block has three parts, in this sequence:

1. **Header**: `### <ID> · lines <from>–<to> · <section heading path> ·
   <PROCEDURAL | DESCRIPTIVE | MIXED | HEADING | UNTOUCHABLE>`, plus
   `· SAFETY` when the block has a safety instruction. The section heading
   path is the chain of headings above the block, separated by `›`; for a
   heading, it is its own chain; before the first heading, it is
   `(document start)`.
2. **Original**: the un-annotated original text of the block, verbatim, as
   a quote (each line starts with `> `). Show the original first, so the
   reader reads the text before the tags. The original is also the anchor
   for a later comparison (see "Previous Annotation Input").
3. **Annotation**: in a `text` code block, so that the tags stay readable
   in a terminal. Each sentence with its word tags, then its sentence line.
   Then the block rules line.

**Word tags.** The tag follows the word or word group in square brackets.
Tag a multi-word candidate (Step 3) as one unit.

| Tag | Meaning |
|---|---|
| `word[✓]` | Permitted: approved dictionary entry. Add `R1.4` when the form matches a `spellings` entry. |
| `word[TN]`, `word[TV]` | Permitted: technical noun or technical verb with an entry (R1.5/R1.6/R1.8, R1.12). |
| `word[TN?]`, `word[TV?]` | Permitted, possible technical noun or verb: no entry, but the use fits a technical noun or verb category from the live rule data. A human must confirm it. List it in "Unresolved Issues". |
| `word[✗ <rule> <finding> → <alternatives>]` | Rejected. Give the MCP alternatives, or "no alternative". |
| `word[? <rule> <finding>]` | Unresolved: human review. |
| `word[⚠ <rule> <reason>]` | Borderline: a judgment call. List it in "Unresolved Issues". |
| `〔text〕` | An element with no vocabulary verdict: a number, a number with a unit, an abbreviation, an alphanumeric identifier, quoted text, a proper noun (R8.6), or an inline untouchable. It counts as one word. Headings and text in parentheses are not such elements: their words get tags (R8.5 and the "titles, headings" item of R8.6 apply to the word count only). |
| `word[·]` | Confirmed function word (`full` mode only; in `issues` mode a confirmed function word has no tag). |

A rejected function word gets a `✗` tag in every mode.

**Sentence line.** One line under each sentence, after `▸`:

- kind: `IMPERATIVE` (an instruction), `DESCRIPTIVE` (a statement), or
  `HEADING` (a heading; it has no voice, verb form, or limit, unless it is a
  full sentence);
- voice of each verb group: `ACTIVE`, or `PASSIVE "<verb group>"` with
  `agent known` or `agent unknown` (R3.6);
- verb form or tense (R3.2): infinitive, imperative, simple present, simple
  past, simple future, past participle as adjective; name a form that R3.2
  does not permit;
- word count against the limit of its type, counted per R8.4–R8.7:
  `12/20` (R5.1) or `12/25` (R6.3);
- for an instruction: the number of instructions (R5.2);
- the rules that the sentence keeps (`✓`) or breaks (`✗`, with the finding
  ID).

**Block rules line.** After the sentences, a line `Rules` with the rules of
the block: for a paragraph, the paragraph rules (for example R4.4,
R6.4–R6.6) and a short summary of the sentence results (for example "max
13/25, 0 passive").

**STE list check.** For each vertical list, write one line for each
requirement of the R4.3 rule text (its text and note items from
`rules_examples(id_="R4.3")`). A requirement is each sentence of these
items that tells the writer what to do or not to do ("Put …", "Do not …",
"Always make sure …", "you cannot mix …"); a sentence that only introduces
or explains examples is not a requirement. Mark each line `✓` (met), `✗`
(not met, with the finding ID), or `–` (not applicable, with the reason,
for example "no safety instruction"), and give the items it applies to and
the evidence. Then the verdict: `correct STE list` when no line is `✗`,
else `not a correct STE list`.

- **No lead-in sentence.** A heading is not a sentence. When a list has no
  lead-in sentence (for example, it comes directly after a heading), the
  requirement "colon at the end of the first sentence" is `✗`, and the
  requirement "each item connects to the text before the colon" is `✗`
  too, with the reason "no lead-in sentence".
- **Other rules in the list.** Also check R5.2 (one instruction for each
  item) for a procedural list. Show it as a separate line below the
  requirements; it is reported under R5.2 and does not change the list
  verdict.

**Untouchable block.** One line: its ID, its lines, what it is (code block,
frontmatter), and "untouchable, no tags". In `full` mode, also give the
original in a code block.

**Example** (`issues` mode, a procedural list):

````
### L-001 · lines 9–11 · Procedure · PROCEDURAL

> To replace the filter:
> 1. remove the cover;
> 2. Install the new filter

```text
Lead  To replace[✓] the filter[TN]:
      ▸ IMPERATIVE · ACTIVE · infinitive · colon ends the sentence (R8.4) · 4/20
I1    remove[✓] the cover[TN];
      ▸ IMPERATIVE · ACTIVE · imperative · 3/20 · 1 instruction ✓ R5.2 · ✗ R8.1 R-001
I2    Install[✓] the new[✓] filter[TN]
      ▸ IMPERATIVE · ACTIVE · imperative · 4/20 · 1 instruction ✓ R5.2

STE list check (R4.3)                                   not a correct STE list
  ✓ colon after the lead-in sentence
  ✓ each item has an identifier (1, 2)
  ✗ each item starts with an uppercase letter            I1 "remove"       R-002
  ✗ no comma or semicolon at the end of an item          I1 ";"            R-003
  ✗ period at the end of the last item                   I2                R-004
  ✓ procedural and descriptive items not mixed
Rules  ✓ R5.1 max 4/20 · ✓ R5.2 · ✓ R5.3 · ✗ R4.3 R-002–R-004 · ✗ R8.1 R-001
```
````

## Annotation Modes

| Mode | Output |
|---|---|
| `issues` (default) | A block with a problem (`✗`, `?`, or `⚠` tag, a broken rule, a failed list requirement) is shown in full: header, original, every word tagged, every sentence line, rules line. Every other block is short: its header line with `· ok: all words permitted, all rules kept`, then its original. When the block has `TN?` or `TV?` tags, the header line also names these words (`· to confirm: webhook, queue`), because a human must confirm them. The tags of a short block are not shown, but they are counted. An untouchable block is one line. |
| `full` | Every block in full. Confirmed function words get `[·]`. |
| `off` | No annotated text. Step 5 still runs, because the report needs it. |

## Output Files

For a file target `<dir>/<name>.<ext>`, `<name>` is the file name without
its last extension. The review gives:

| File | Content |
|---|---|
| `<dir>/<name>.ste100-review.md` | The report (see "Report Contract"). |
| `<dir>/<name>.ste100-review-annotated.md` | The annotated text; not with mode `off`. |

The annotation file starts with this header, then the blocks. The first
line of the header is also the delimiter line (see below):

````
========== ASD-STE100 Annotated Text ==========

Source: [file path]
Report: [report file path]
Mode: [issues | full]
Previous annotation: [file path | none]
Legend: [the word-tag table in one line for each tag]
Counts: [the "Word tags", "STE lists", and "Delta" lines of the summary]
````

- Never change the reviewed file.
- The names are mechanical. The review of `<name>.ste100-rewrite.md`
  gives `<name>.ste100-rewrite.ste100-review.md` and
  `<name>.ste100-rewrite.ste100-review-annotated.md`.
- The session that can write files writes them (the `/ste100-review`
  command says when). The read-only `ste100-review` subagent writes no
  file: it returns the report, then the annotation, which starts with its
  header line `========== ASD-STE100 Annotated Text ==========`. Write this
  line only one time, as the first line of the annotation. The caller
  splits the reply before this line and keeps the line in the annotation
  file.
- For inline text, there is no file name: the report section "3. Annotated
  Text" contains the annotated blocks, without the header line
  `========== ASD-STE100 Annotated Text ==========`.

## Previous Annotation Input

You can get a previous annotation of the same text, or of an earlier
version of it: a `*.ste100-review-annotated.md` of a review, or a
`*.ste100-rewrite-annotated.md` of a rewrite.

**The previous annotation is evidence, not authority.** It can be wrong.
Do all lookups and checks again (Steps 1–7). Never copy a verdict or a tag
from it.

1. **Match the blocks.** Match each block of the current text to a block of
   the previous annotation by its original text: first an exact match, then
   the most similar block in the same section. A previous rewritten
   annotation gives two originals for each block; match the current text to
   its rewritten original. Do not match by construct ID or by finding ID:
   they are not stable across reviews.
2. **Compare the results.** For each matched block, compare the items, by
   word or quoted span and rule ID:
   - **resolved**: a problem of the previous annotation is not in the
     current block;
   - **still open**: the problem is in both;
   - **new**: the problem is only in the current block.

   With a previous **rewrite annotation**, also check each change and
   disposition of its "Changes" lists and its disposition table: a change
   or a finding with the disposition "fixed" is **confirmed** when its
   problem is not in the current text, and **not confirmed** when it is.
   Give a line `Fixes: <n> confirmed, <n> not confirmed` under the block
   header, and list each not-confirmed fix with its finding ID and reason.
3. **Verdict changed.** When the current verdict of a word or rule differs
   from the previous verdict for the same unchanged text, mark the tag
   `verdict changed: <previous> → <current>` and give the reason. This
   shows an error in one of the two reviews.
4. **Write the delta.** Under the header of each block, write one line:
   `Δ unchanged text: <n> still open`, `Δ changed text: <n> resolved, <n>
   still open, <n> new`, or `Δ new block`. A problem item is each `✗`,
   `?`, or `⚠` tag, each broken rule, and each failed list requirement. A
   `TN?` or `TV?` tag is not a problem item: count these words separately
   as "to confirm". An untouchable block has no problem items: it gets a
   delta line only as `Δ new block`, and a removed one is listed as a
   removed block. After the last block, list each previous block with no
   match as `Δ removed block: <previous ID> · <first words>`. Give the
   counts in the "Delta" line of the summary and in the "Delta" column of
   the block index. In `issues` mode, show a block in full also when it has
   a resolved item or a changed verdict.

## Limits

- The review is prompt-based and uses MCP data. It is not an automated
  checker. When a verdict needs human judgment, put it in "Unresolved
  Issues"; do not guess.
- ASD-STE100 is for technical facts and instructions. When the text is
  marketing copy, say so and review only the technical parts.

## References

- ASD-STE100 standard: <https://www.asd-ste100.org/>
- This skill is an unofficial aid. Not affiliated with or endorsed by ASD or
  STEMG.
- Companion content in the same harness bundle: the `ste100-rewrite` skill
  and the `ste100-rewrite` subagent (`agent/ste100-rewrite.md`).
