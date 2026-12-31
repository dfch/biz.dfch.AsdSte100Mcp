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
  version: 1.0.0
---

# ASD-STE100 Simplified Technical English — Review Guide

Review a text against ASD-STE100 Issue 9 and report the result. The report
shows which words and rules conform, which do not, and why. Every verdict
cites a rule or recommendation ID from the live MCP ruleset and gives its
evidence.

This skill does **not** rewrite the text. It reads the text, calls the MCP
tools, and writes a report. To change the text, use the `ste100-rewrite`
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
| `rules_examples(id_=...)` | Full rule text and examples; the technical noun categories (R1.5) and technical verb categories (R1.12). |
| `word_find_many(terms=[...])` | The vocabulary scan, max 25 terms in each call. |
| `word_find(term=...)` | A single follow-up lookup. |
| `word_fuzzy(term=...)`, `word_synonym(term=...)` | Suggestions for rejected and unresolved words. |

## Review Method

Do the steps in this sequence.

### Step 1 — Load the rule data

1. Call `rules_overview(type_="rule", brief=False)`. Keep the result as the
   **rule set**, keyed by `id_`. The rule matrix has one row for each entry
   in this list. Read it live every time: a custom rules file can change it.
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

### Step 2 — Classify and segment

1. Mark the untouchables. Exclude them from the word scan.
2. Classify each passage as procedural or descriptive. Record each passage
   that contains safety instructions (`WARNING`, `CAUTION`).
3. Split the text into paragraphs and sentences. Count the words of each
   sentence per R8.4–R8.7.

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

**Approved form (R1.4).** When the text uses an inflected form, that form
must be the headword or one of the `spellings` of the matched entry. Record
the matched spelling as the R1.4 evidence.

**No entry for the part of speech.** A word that has entries, but none for
the part of speech used in the text, is handled like a word with no entry
(the "No entry" rows below), when the R1.2, R1.7, and R1.13 rows do not
apply. Exception: when a rejected dictionary entry for that part of speech
exists, the use stays rejected (R1.1).

**Verdicts and citations.**

| Situation | Verdict | Cite |
|---|---|---|
| Approved dictionary entry, same part of speech, same meaning, approved form | permitted | R1.1 (R1.4 when an inflected form matches `spellings`) |
| Rejected dictionary entry for this part of speech and meaning, unless a technical-word entry takes precedence (see "Precedence by meaning") | rejected; give the entry's `alternatives` | R1.1 |
| Approved dictionary word, but used as a different part of speech | rejected | R1.2 |
| Approved dictionary word, but used with a different meaning | rejected | R1.3 |
| Approved dictionary word, but the form is not the headword or in `spellings` | rejected | R1.4 |
| Technical noun that passes the precedence conditions | permitted | R1.5; R1.6 when the word is not approved in the dictionary; R1.8 when the noun is from the subject field of the text |
| Technical verb that passes the precedence conditions | permitted; add an R1.12 note when an approved dictionary verb gives the same instruction just as accurately | R1.12 |
| Technical noun used as a verb | rejected | R1.7 |
| Technical verb used as a noun | rejected | R1.13 |
| No entry; used as a noun; fits a technical noun category | permitted | R1.5 |
| No entry; used as a verb; fits a technical verb category | permitted | R1.12 |
| No entry, and no other row applies | unresolved (human review); give `word_fuzzy` and `word_synonym` suggestions | R1.1 |

Show the `source` of the matched entry for every verdict. For a verdict with
no entry, write "no entry".

Do not invent alternatives. When the MCP data gives no alternative, say so.

### Step 5 — Rule matrix

Give **one verdict for each rule** in the rule set, for the whole document:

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

**Evidence for kept rules.**

- Give one representative example from the text.
- For a rule kept by absence, state what you examined, for example
  "0 semicolons in 14 sentences" (R8.1) or "0 contractions in 14 sentences"
  (R4.2).
- For a length rule (R5.1, R6.3), give the measured maximum and the average
  sentence length for that passage type.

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

### Step 6 — Recommendations

Give each entry in the recommendation set a verdict: **followed** or **not
followed**. When the text has no occasion for a recommendation, it is
followed; state why ("no Latin abbreviations"). Each "not followed" item is
a `G-` finding. Always label these items "recommendation", never "rule".

## Finding Format

Every finding (word, rule, or recommendation) has these fields:

| Field | Content |
|---|---|
| Finding ID | `W-NNN` for a word, `R-NNN` for a rule, `G-NNN` for a recommendation. Number from 001 in the sequence of the report. Each ID is unique in the report and does not change in it. IDs are not stable across separate reviews. |
| Rule or recommendation ID | An ID from the rule set (`W-`, `R-`) or the recommendation set (`G-`). |
| Quoted span | The exact text from the document. This is the anchor: a rewrite finds the finding by this text. Quote enough words to make the span unique. |
| Location | The passage and sentence (for example "Passage 2, sentence 3"). This is a hint only. |
| Reason | Why the span breaks the rule or recommendation. |
| Fix or alternatives | The MCP `alternatives`, the `word_fuzzy`/`word_synonym` suggestions, or a short description of the fix. Do not rewrite the full sentence. |

## Report Contract

Write the report in this structure. Do not leave out a section; write
"none" when a section is empty.

````
========== ASD-STE100 Review Report ==========

Text reviewed: [file path, or "inline text"]
Passages: [N procedural, M descriptive; safety instructions: yes | no]
Validation: [complete | incomplete — reason]

1. Summary
   Words: [P permitted, R rejected, U unresolved] word-table rows
   Rules: [K kept, B broken, A not applicable] of [total in the rule set]
   Recommendations: [F followed, N not followed] of [total in the recommendation set]

2. Word Table
   | Base form | Part of speech | Meaning in text | Occurrences | Entry | Source | Verdict | Rule | Finding |
   Function words: [N confirmed in batch; list rejected ones as rows]
   Notes: [technical-word entries with another type, rejected technical-word entries]
   R1.12 notes: [R1.12 — "quoted span" — the approved dictionary verb that
     gives the same instruction; no finding ID]

3. Rule Matrix
   | Rule ID | Name (from rules_overview) | Verdict | Evidence or reason | Findings |

4. General Recommendations
   | Recommendation ID | Name | Verdict | Evidence or reason | Findings |

5. Findings
   [W-001] R1.1 — "quoted span" — Passage 1, sentence 2
     Reason: ...
     Fix or alternatives: ...
   [R-001] ...
   [G-001] ...

6. Unresolved Issues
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
- An R1.12 note goes in the "R1.12 notes" list, not in the findings. It has
  no finding ID. Its word-table row stays permitted and is not counted as
  rejected. The other notes (a technical-word entry with another type, a
  rejected technical-word entry) go in the general "Notes:" list.

**Rule matrix rules.**

- One row for each entry in the rule set, in the sequence that
  `rules_overview` returns. No other rows.
- No row for an `information` entry.
- The "Findings" column lists the finding IDs of a broken rule.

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
