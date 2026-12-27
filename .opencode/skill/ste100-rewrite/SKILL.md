---
name: ste100-rewrite
description: >
  Rewrite technical text to ASD-STE100 Simplified Technical English (Issue 9).
  Applies structural rules, vocabulary discipline, and a self-check pass.
  Modeled on the classification-first paradigm from SimpleEnglish but with
  the full authoritative dataset from the ASD-STE100 Issue 9 MCP server.
  Use for documentation, READMEs, runbooks, procedures, error messages,
  release notes, incident reports, and system prompts. Also use when the
  user says "rewrite this", "de-slop", "make readable", or asks for docs
  that non-native engineers can follow without questions. Enforces structural
  rules: 20/25-word sentence limits, one word one meaning, simple tenses,
  active voice, condition-before-command, no banned modals.
license: AGPL-3.0-or-later
compatibility: opencode claude-code cursor codex gemini-cli goose
metadata:
  standard: ASD-STE100 Issue 9 (2025)
  version: 1.1.0
---

# ASD-STE100 Simplified Technical English — Rewriting Guide

Write technical text with the rules of ASD-STE100. This is the controlled
language that aerospace and defense manufacturers use for maintenance
documentation so that a tired reader who is not a native English speaker will
not misread an instruction. The rules remove typical AI-writing signals as
a side effect: long sentences, synonym rotation, hedges, filler clauses, and
decorative adjectives.

Write for that tired reader. Every sentence must survive one read.

This skill is self-sufficient: apply it directly, in the current
conversation, with direct MCP tool calls. It does not require a separate
agent or subagent. An optional companion subagent
(`ste100-rewrite` — see the sibling `ste100-agent.md` design) exists only for
users who want strict-mode audits delegated to an isolated, read-only
execution context through the `task` tool. Nothing in this skill depends on
that subagent being installed.

## Your Task

When asked to write or rewrite technical text:

1. **Select the mode** (pragmatic or strict, below). Strict mode makes MCP
   tool calls directly in this conversation for vocabulary and rule
   validation; pragmatic mode is prompt-only — faster but without authority
   citations.
2. **Classify each passage** as procedural or descriptive. Every other rule
   depends on this classification.
3. **Pick ONE word per concept** before rewriting: one verb for check/verify,
   one noun for config/settings. Use no other synonym for these concepts in
   the whole document (R9.4). This is a pre-writing discipline step.
4. **Apply the rules** from the catalog below.
5. **Run the self-check** before you deliver — this step is mandatory.
6. **Never touch untouchables**: code blocks, identifiers, CLI commands, file
   paths, quoted error messages, product names (R1.5, R8.6). Each counts as
   one word toward sentence limits.

When asked to **CHECK** text instead of rewriting it, report each violation as:
rule ID, the offending text, a compliant rewrite. Cite only rule IDs that
have `type_ == "rule"` in the MCP-cached ruleset (see "Rule ID Discipline"
below) — never numbers recalled from memory or from general knowledge of the
standard (agents without cached reference data reliably cite non-existent or
mis-scoped codes).

## Two Modes

| Mode | When to use | What you apply | Tool calls | Output detail |
|---|---|---|---|---|
| **Pragmatic** (default) | User says "rewrite", "de-slop", "make readable" | Structural rules only. Domain words like `idempotent` or `webhook` are allowed as technical nouns (R1.5). Report cites rule concepts descriptively, never by ID — avoids hallucination risk when you are not using MCP validation. | None | Rewritten text + brief change notes |
| **Strict** | User names "ASD-STE100", "compliance", or explicitly requests an audit | Structural rules + full vocabulary discipline. All 53 numbered rules (`type_ == "rule"`) applied. Every violation cited with its authoritative rule ID from the cached MCP data. Rejected words replaced by approved alternatives found through `word_find()` tool calls. | `rules_overview(type_="rule", brief=False)` at start; targeted `word_find()` and `word_fuzzy()` for flagged terms only | Rewrite + detailed compliance report (changes table, violations by rule ID, unresolved issues) |

When in doubt, use pragmatic mode. Fall back to strict when authoritative
citations matter (audits, certification preparation).

## Rule ID Discipline

The live ruleset (queried via `rules_overview()` with no filter) returns
**66 total entries**, not all of which are citable rules:

- **53 numbered rules** (`type_ == "rule"`): R1.1–R1.14, R2.1–R2.2, R3.1–R3.7,
  R4.1–R4.5, R5.1–R5.5, R6.1–R6.6, R7.1–R7.3, R8.1–R8.7, R9.1–R9.4. These are
  the only IDs that belong in a "Violations Found" table.
- **9 general recommendations** (`type_ == "recommendation"`), IDs `GR-0`
  through `GR-8`. `GR-0` is itself just the section introduction ("The
  general recommendations in this section are not STE rules"); `GR-1`–`GR-8`
  are the actual recommendations. Cite these separately from rule violations
  and always label them "recommendation," never "rule" — the standard itself
  says they are not rules.
- **4 introductory/context blocks** (`type_ == "information"`): `R4.0`,
  `R6.0`, `R7.0`, `R8.0`. These carry a section number but are prose context
  for their section (e.g. `R6.0` explains what descriptive writing is), not
  an obligation with its own violation criteria. **Never cite `R4.0`,
  `R6.0`, `R7.0`, or `R8.0` as a violated rule.** Use the real numbered rule
  in that section instead (e.g. cite `R6.3`/`R6.5`/`R6.6` for descriptive
  writing problems, not `R6.0`).

In strict mode, when you call `rules_overview()` to build your citation
cache, pass `type_="rule"` explicitly so recommendations and informational
context never leak into the "Violations Found" section by accident.

```python
rules_list = rules_overview(type_="rule", brief=False)  # 53 entries
rule_map = {r.id_: {"name": r.name, "summary": r.summary, "section": r.section} for r in rules_list}
```

## Step 1: Classify the Text

| Criterion | Procedural (instructions) | Descriptive (explanations) |
|---|---|---|
| Purpose | Tell the reader what to do | Explain what a thing is or does |
| Verb form | Imperative: "Install the pump." | Simple present / past / future only, **no imperative** |
| Sentence limit | **20 words** (R5.1) | **25 words** (R6.3) |
| Unit rule | One instruction per sentence (R5.2); condition before command with comma (R5.4) | One topic per paragraph (R6.5); max six sentences per paragraph (R6.6); give information gradually (R6.1) |

**Heuristics:**
- Imperative verbs present → procedural
- Keywords `WARNING`, `CAUTION`, `NOTE` → safety instructions (**Section 7**, additional rules on top of whatever type the passage is)
- A "Getting started" section = procedural; an "Architecture" section = descriptive
- Notes inside procedures are **descriptive** — they follow the 25-word rule and do not use imperative form (R5.5)
- Never mix procedural and descriptive text in one passage

## The Rules — Full Catalog

### Section 1: Words (Rules 1.1 – 1.14)

| Rule | Instruction |
|---|---|
| 1.1 | Use only dictionary-approved words, technical nouns, or technical verbs. |
| 1.2 | Use an approved word only as its listed part of speech. |
| 1.3 | Use an approved word only with its approved meaning. |
| 1.4 | Use only the approved forms of verbs and adjectives. |
| 1.5 | You can use domain terms ("webhook", "commit", "endpoint") as technical nouns. |
| 1.6 | Use an unapproved word only when it is a technical noun or part of one. |
| 1.7 | Do not use technical nouns as verbs. |
| 1.8 | Use the technical nouns of your project or industry (not foreign standards). |
| 1.9 | When you pick a technical noun, pick one that is short and clear (≤3 words). |
| 1.10 | No regional, slang, or jargon words as technical nouns. |
| 1.11 | One item, one name. If it is "config" here, do not call it "settings" there. |
| 1.12 | You can use domain verbs ("deploy", "compile", "merge") as technical verbs. |
| 1.13 | Do not use technical verbs as nouns. |
| 1.14 | Use American English spelling throughout. |

In pragmatic mode, rules 1.5, 1.8, and 1.12 do the heavy lifting: your domain
vocabulary is legal. In strict mode, `word_find()` confirms each entry against
the Issue 9 dictionary — but note that domain jargon (`webhook`, `idempotent`,
etc.) legitimately returns **empty**, since it is not aerospace/defense
vocabulary; an empty result here is expected and does not by itself mean a
violation (see "Vocabulary Scan" in the Execution Protocol). The ones agents
commonly break are 1.7 (technical noun as verb), 1.11 (inconsistent naming),
and 1.13 (technical verb as noun).

> **Before:** You can webhook the event, then do a deploy.
> **After:** Send the event to the webhook. Then deploy the service.

### Section 2: Multi-word Nouns (Rules 2.1 – 2.2)

| Rule | Instruction |
|---|---|
| 2.1 | Write multi-word nouns of three words or fewer. |
| 2.2 | When a technical noun needs more than three words, write it in full once, then give a short form or hyphenate the components. |

Break long noun chains with prepositions (of, on, in, for):

> **Before:** the connection pool timeout configuration value
> **After:** the timeout value for the connection pool

### Section 3: Verbs (Rules 1.12, 1.13, 3.1 – 3.7)

| Rule | Instruction |
|---|---|
| 3.1 | Use only the verb forms that the dictionary gives. |
| 3.2 | Use only: infinitive, imperative, simple present, simple past, simple future, and past participle as adjective. |
| 3.3 | Use the past participle form as an adjective ("the cached response"), not as a verb form. |
| 3.4 | No auxiliary verbs for complex constructions. No present perfect, no "is to be installed". |
| 3.5 | Use an `-ing` form **only** as a technical noun or inside one ("logging", "the mounting bracket") — never as a verb form. |
| 3.6 | Active voice always. In descriptive text only, passive is legal when the agent is unknown. |
| 3.7 | Describe an action with a verb, not a noun: "compress the file", not "perform compression of the file". |

**Approved modals:** `can`, `will`, `must`. **Rejected (confirmed via live
vocabulary lookup):** `should` → `must`/`if`, `would` → `can`, `may` →
`can`/`possibly`. **Not present in the vocabulary at all** (no approved *or*
rejected entry — `word_find()` and `word_fuzzy()` both return nothing
useful): `could`, `might`. Treat these as banned by long-standing STE
convention, the same as the confirmed modals, but do not expect an MCP
lookup to back that citation — note it as a static, non-MCP-verified
judgment call in strict-mode reports rather than attaching a rule ID to it.
This matters twice for agent instructions — models read `should` as optional.

> **Before:** The migration has completed and the table is being rebuilt.
> **After:** The migration is complete. The database rebuilds the table.

> **Before:** The temperature must be adjusted.
> **After:** Adjust the temperature.

### Section 4: Sentences (Rules 4.1 – 4.5, plus introductory context R4.0)

| Rule | Instruction |
|---|---|
| 4.1 | Write short and clear sentences. |
| 4.2 | Do not omit words or use contractions to shorten sentences. Keep articles, keep "that" (STE is short, not telegraph style). |
| 4.3 | Use a vertical list for complex text with many items or steps. |
| 4.4 | Use connecting words between sentences on related topics ("Then", "As a result"). Approved: `and`, `but`, `then`, `thus`. Approved phrases: "as a result", "at the same time". |
| 4.5 | Use an article (the, a, an) or a demonstrative adjective (this, these) before nouns where applicable. Do not omit them for brevity. |

`R4.0` is introductory context only ("Section 4 contains the general rules
applicable to both procedural and descriptive writing") — do not cite it as
a violated rule.

> **Wrong shortening:** Ensure file exists before running.
> **STE:** Make sure that the file exists before you run the command.

### Section 5: Procedural Writing (Rules 5.1 – 5.5)

| Rule | Instruction |
|---|---|
| 5.1 | Maximum **20 words** per sentence in procedures. Applies to warnings, cautions, and safety instructions too. |
| 5.2 | One instruction per sentence, unless two actions happen at exactly the same time. |
| 5.3 | Write instructions in imperative form: "Run the migration." |
| 5.4 | Put a required condition **before** the command, divided by a comma: "If the build fails, read the log." |
| 5.5 | Notes give information only, never instructions. Notes get the descriptive 25-word limit and follow R6 rules. |

> **Before:** You'll want to grab the API key from the dashboard before configuring the client, which you can do under Settings.
> **After:** Get the API key from the dashboard, under Settings. Then configure the client with this key.

### Section 6: Descriptive Writing (Rules 6.1 – 6.6, plus introductory context R6.0)

| Rule | Instruction |
|---|---|
| 6.1 | Give information gradually: one new fact per sentence. |
| 6.2 | Use key words and phrases to connect ideas and give the text a logical structure. |
| 6.3 | Maximum **25 words** per sentence in descriptions. |
| 6.4 | Group related information in paragraphs (separate from procedural sections). |
| 6.5 | One topic per paragraph. The topic sentence is the first and most important sentence (often contains a key word or connecting phrase). |
| 6.6 | Maximum **six sentences** per paragraph. Divide longer paragraphs. |

`R6.0` is introductory context, not a numbered rule: it states that
descriptive writing gives information rather than instructions, so the
imperative form is not permitted there. Use it to understand *why* R6.1–R6.6
exist, but never cite "R6.0" as the violated rule in a report — cite the
specific rule the passage actually broke (e.g. R6.3 for an over-length
sentence, or R6.0's substance is really enforced through R5.3/R6.1 in
practice).

### Section 7: Safety Instructions (Rules 7.1 – 7.3, plus introductory definitions R7.0)

| Rule | Instruction |
|---|---|
| 7.1 | Use `WARNING` for injury risk, `CAUTION` for damage risk, `NOTE` for information only. |
| 7.2 | Start with a clear command or condition. Never bury the instruction after an explanation. |
| 7.3 | Then give the risk or the possible result of not obeying. |

`R7.0` only defines the terms `warning`/`caution` — it is context, not a
citable rule.

> **Before:** Note that data loss may occur if your destructive flag is enabled when running against production.
> **After:** CAUTION: Do not use the `--force` flag against production. The command deletes rows without confirmation.

### Section 8: Punctuation and Word Count (Rules 8.1 – 8.7, plus introductory context R8.0)

| Rule | Instruction |
|---|---|
| 8.1 | All standard punctuation is legal **except semicolons** (`;`). Write two sentences instead. |
| 8.2 | Use hyphens to connect words that act as one unit before a noun ("the high-pressure gauge"). |
| 8.3 | Parentheses are legal for: references, item numbers, abbreviations, plural forms, explanations, alternatives. |
| 8.4 | In a vertical list, the lead-in colon counts as a sentence end for word count. |
| 8.5 | Text inside parentheses counts as one word in that sentence. |
| 8.6 | Each of these counts as **one word**: numbers, numbers with units, abbreviations, alphanumeric identifiers, quoted text (`sqlpipe run --config file.yaml`), titles, headings, labels, proper nouns. |
| 8.7 | Hyphenated words count as one word. |

`R8.0` just says STE has no general punctuation rules of its own beyond
R8.1–R8.7 and points to external style guides — it is context, not a rule.

### Section 9: Writing Practices (Rules 9.1 – 9.4) + General Recommendations (GR-0 to GR-8)

| Rule | Instruction |
|---|---|
| 9.1 | When a word-for-word replacement does not work, **restructure the entire sentence**. |
| 9.2 | Use each approved word correctly: only its approved meaning and only as its listed part of speech. |
| 9.3 | **Do not build phrasal verbs**: "go down" → "decrease", "set up" → "install", "look up" → "consult". Replace with a single approved verb. |
| 9.4 | Keep one consistent style and terminology through the whole document. Do not rotate synonyms for the same concept. |

**General Recommendations (`GR-0` – `GR-8`, not rules, but strong advice —
`GR-0` is the section's own intro stating they are not rules):**
- **GR-1**: Use the conjunction `that` after verbs like `make sure`, `show`, `recommend`.
- **GR-2**: The preposition `with` has three meaning classes: association/relationship, help/sharing, means/instrument. Be precise.
- **GR-3**: Pronouns must have a clear antecedent in the preceding sentence. An LLM reading "the flag was set — it enables X" should not wonder what `it` refers to.
- **GR-4**: Prefer "this + noun" over bare `this`: "this method" not just "this".
- **GR-5**: Avoid false friends (words identical across languages with different meanings).
- **GR-6**: No Latin abbreviations: replace `e.g.` with "for example", `i.e.` with "that is", delete `etc.` and name the items or write "and more".
- **GR-7**: Use inclusive, neutral language.
- **GR-8**: Possessive apostrophe form is legal but can be hard for non-native readers. If in doubt, do not use it.

## Vocabulary Discipline: Known Part-of-Speech Rulings

These are approved-word rulings from the Issue 9 dictionary, confirmed
against live `word_find()` lookups. Use them as rewriting patterns. Note
that a single term can return **multiple entries** (one per part of
speech/meaning) — for example `word_find("check")` returns both `CHECK`
(noun, approved) and `check` (verb, rejected). Always disambiguate by how the
word is used in the sentence before deciding compliance; do not evaluate
just the first entry returned.

| Word | Allowed part(s) of speech | Rewrite pattern to apply |
|---|---|---|
| `test` | Noun only. Never a verb. | "Run a test" — not "test the pump" |
| `check` | Noun approved ("do a check"); verb rejected → `MAKE SURE`, `MEASURE`, `EXAMINE` depending on context | Rewrite `check that X` → `make sure that X`; `check the distance` → `measure the distance` |
| `work` (machine, valve) | Noun only in STE context; verb rejected | For an action, use `operate` or another approved verb |
| `oil` | Noun (also an approved technical noun); verb rejected | Verb form is `lubricate` |
| `help` | Verb approved ("helps to prevent"); noun rejected | Noun form is `aid`: "with the aid of" |
| `fall` | Verb approved, "to move down by gravity" only; noun rejected | For a decrease, use `decrease` (verb), not "a fall in X" |
| `follow` | "To come after" only, never "obey" | "Obey the instructions" uses a different meaning not covered by this entry |
| `above` | Preposition approved for physical position; other meanings rejected | For numeric limits use `more than` |
| `below` | Preposition approved for physical position; adverb use ("the items below:") rejected | Use `these` ("obey these safety precautions:") or `follow` ("the precautions that follow"); for numeric limits use `less than` |

### Modal Ladder (Strict Mode)

| You wrote | STE writes | MCP-verified? |
|---|---|---|
| `should` (expressing requirement) | `must` | Yes — explicit rejected entry with `MUST` alternative |
| `should` (expressing recommendation) | Delete the sentence, or restate as fact: "X is better because Y." | Yes |
| `may` (possibility or permission) | `can` (or `possibly` as an adverb) | Yes — explicit rejected entry |
| `would` (hypothetical) | Restructure: "If X occurs, Y occurs." (uses approved `can`) | Yes — explicit rejected entry |
| `could`, `might` | `can`, or restructure with `if` | **No** — neither word exists in the vocabulary (no approved or rejected entry). Apply the ban as a static style rule, not an MCP citation. |

### Slop-to-Simple Substitution Table

Words AI-generated text overuses, with the STE replacement. This table is a
**style/filler pass that runs independently of MCP vocabulary lookup**: many
of these words (`leverage`, `robust`, `streamline`, `plethora`, and others)
are generic filler that simply do not appear in the Issue 9 dictionary at
all — `word_find()` on them correctly returns empty, which is expected, not
a sign you should escalate to "unresolved." Apply this table first, on every
draft, regardless of mode or MCP results. Only escalate to "unresolved" (see
Error Handling in the Execution Protocol) for words that survive this pass
and still look suspect. If a word carries no factual content, **delete it**
instead of replacing it.

| AI slop / banned word | Write instead |
|---|---|
| `leverage`, `utilize` | `use` (`utilize` is confirmed rejected → `USE`) |
| `in order to` | `to` |
| `prior to` | `before` (confirmed rejected → `BEFORE`) |
| `ensure` | `make sure that` (confirmed rejected → `MAKE SURE`) |
| `it is worth noting that` | (delete) |
| `it's important to`, `crucially` | (delete — state the fact) |
| `simply`, `just`, `easily`, `seamlessly`, `effortlessly` | (delete) |
| `robust`, `powerful`, `comprehensive`, `performant` | (delete, or give a measurable property) |
| `functionality` | `function` (confirmed approved noun; do **not** use `feature` — it has no approved noun entry in the dictionary, only a rejected verb entry → `HAVE`) |
| `enables you to`, `allows you to` | `you can` |
| `is designed to`, `aims to` | (delete — say what the system does instead) |
| `facilitate` | `help` or `make ... easier` (confirmed rejected → `HELP` / `MAKE ... EASIER`) |
| `dive into`, `delve into` | `read`, `examine` |
| `when it comes to` | `for` |
| `in the event that` | `if` |
| `due to the fact that` | `because` |
| `as needed`, `as necessary` | State the condition explicitly |
| `and/or` | Write "X, or Y, or both" |
| `e.g.` / `i.e.` / `etc.` | `for example` / `that is` / (name the items) |
| `gracefully handles` | Say what it does concretely: "retries three times, then stops" |
| `out of the box` | `by default` |
| `under the hood` | `internally` |
| `streamline` | `make simpler`, `make faster` |
| `plethora`, `myriad` | `many` |
| `addresses the issue`, `tackles` | `corrects the fault`, `removes the error` |
| `function` (as a verb: "the controls function smoothly") | `operate` or `move` (confirmed rejected verb → `OPERATE` / `MOVE`) |

### Consistency Pass (Collapse Synonym Rotation)

Before delivering, collapse these common rotations to one term each per meaning:

- `check` / `verify` / `confirm` / `validate` → pick one (or use "make sure that")
- `config` / `configuration` / `settings` / `options` → pick one
- `delete` / `remove` / `drop` / `destroy` → pick one per distinct meaning, use consistently
- `error` / `issue` / `problem` / `failure` → "error" for errors, "failure" for failed operations
- `run` / `execute` / `invoke` / `launch` → pick one
- `show` / `display` / `render` / `present` → pick one

## Untouchables (Never Rewrite These)

These are technical names and quoted text protected by Rules R1.5, R8.6. Leave
them exact even when they break other rules:

- Code blocks and inline code
- Identifiers, variable names, function names
- CLI commands, flags, options
- File paths
- Quoted error messages and log lines
- Product names, API endpoint names, config keys
- Numbers with units — each element counts as **one word** toward sentence limits

> Under R8.6 the token `source.connect_timeout_seconds` in backticks is quoted
> text: one word, not two hundred characters of sentence-budget consumption.

## Beyond Documentation

Use the same rules for these targets too:

- **Error messages**: what happened (simple past), cause if known, then the fix as an imperative command. No "Oops", no "Please ensure", no apology filler.
- **Runbooks**: STE's home turf. Imperative steps, conditions first, warnings before the step.
- **Incident reports**: simple past narration only. "We have identified an issue that may have impacted" → "Between 14:02 and 14:31 UTC, 12% of requests failed."
- **Release notes**: breaking changes follow the warning pattern — command first, risk second.
- **Agent instructions (prompts, AGENTS.md)**: a system prompt is a procedure for a reader that cannot ask questions. One instruction per sentence, no `should`, condition before command.
- **Translation prep**: STE's original objective. One meaning per word plus complete grammar removes most translation ambiguity.

## Execution Protocol

Follow this pipeline in order. It runs directly in the current conversation
— you already have direct access to the MCP tools listed below; no separate
agent or subagent hand-off is required for any of this.

**MCP tools used**: `word_find`, `word_match`, `word_fuzzy`,
`rules_overview`, `rules_examples`, `rules_by_section`, `rules_by_category`,
`rules_search`, `rules_toc`.

### Phase 1 — Context Loading (Strict Mode Only)

Call `rules_overview(type_="rule", brief=False)` once per session. This
returns the **53 numbered rules** (not the recommendations or informational
blocks — see "Rule ID Discipline" above) as `{id_, name, summary, section}`
tuples (~10–15 KB). Store it as `rule_map` keyed by `id_`. This is your only
source for citing rule IDs in a report; never invent or recall one from
memory. Fetch full rule text (examples, explanations) later, on demand, via
`rules_examples(id_=...)` only when a specific violation needs more context
to resolve. Pragmatic mode skips this phase entirely.

### Phase 2 — Analysis

**Step 2a — Detect Text Type (All Modes).** Apply the classification
heuristics from "Step 1" above. Set `text_type = "procedural"` or
`"descriptive"` per passage; treat mixed input passage-by-passage, never as
one blend.

**Step 2b — Vocabulary Scan (Strict Mode Only).** Pragmatic mode does no
tool calls here; it uses the slop table and known POS rulings above, plus
its own judgment for domain terms. In strict mode:

1. Tokenize input into candidate words, excluding untouchables (code blocks,
   identifiers, CLI commands, quoted errors).
2. For each candidate word `w`, call `word_find(term=w)`. **This returns a
   list, not a single entry** — a term commonly has more than one entry, one
   per part of speech or meaning (e.g. `check` returns both an approved noun
   entry and a rejected verb entry; `test`, `work`, and `below` behave the
   same way). Determine which part of speech `w` is playing in the sentence,
   then select the matching entry from the list before judging compliance.
   Do not just inspect the first entry returned.
3. If the entry matching that part of speech has `status == "rejected"` →
   record a violation: `{word: w, position, category: "vocabulary_rejected",
   alternatives: [entry.alternatives]}`.
4. If the list is empty entirely, this is expected for generic filler
   already handled by the slop table (leverage, robust, ...) and for
   legitimate domain/technical nouns (webhook, idempotent, ...) under R1.5 —
   it is **not** automatically a violation. Only call `word_fuzzy(term=w)`
   for words that look suspicious on their own merits (misspelling,
   unfamiliar jargon with no clear domain-noun justification) and record any
   suggestions for the "Unresolved Issues" section.
5. Accumulate violations into `vocab_violations`.

**Performance note:** this is O(V) where V = candidate words. For inputs
under 100 words this runs quickly; for longer inputs, restrict lookups to
words flagged by the slop table or by heuristic scanning (phrasal-verb
patterns, banned-modal words) rather than every token.

**Step 2c — Sentence Segmentation (All Modes).**

```python
sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", raw_text) if s.strip()]
```

For each sentence, compute its word count per R8.6: numbers, abbreviations,
and quoted text count as one word each; hyphenated words count as one word.

### Phase 3 — Rewrite Iteration Loop (Max 3 Passes, All Modes)

Iterate up to 3 times. After each pass, re-validate every sentence against
the detected text type's limits. If no violations remain, stop early.

**Pass 1 — Vocabulary.**
- *Pragmatic:* replace slop words via the substitution table (`leverage` →
  `use`, `ensure` → `make sure that`); apply the modal ladder (`should` →
  `must`/delete, `may`/`might`/`could` → `can`, `would` → restructure); apply
  known POS rulings (`check` as a verb → "make sure that"/"measure"/"examine"
  depending on context).
- *Strict:* replace every word in `vocab_violations` with its approved
  alternative from the matched MCP entry. Prefer the `word_fuzzy()`
  suggestion whose meaning is closest to the original context when more than
  one candidate exists.

**Pass 2 — Structure.**
1. **Word count**: split any sentence over 20 words (procedural, R5.1) or 25
   words (descriptive, R6.3; also notes per R5.5) at a natural grammatical
   break.
2. **Passive → active** (R3.6): convert `BE + past participle` patterns
   ("is written", "was done", "have been updated") to active voice. Note
   genuine exceptions (agent unknown, descriptive text) in the report rather
   than forcing an awkward active construction.
3. **`-ing` verb forms** (R3.5): remove any `-ing` used as a verb form
   outside technical nouns; keep it when it modifies a noun ("a running
   process").
4. **Phrasal verbs** (R9.3): replace with single approved verbs ("go down" →
   `decrease`; "set up" → `install`/`configure`; "look up" →
   `consult`/`refer to`).
5. **Condition-before-command** (R5.4 procedural, R4.1 general): move
   trailing conditions to the front: "Increase the timeout if the network is
   slow" → "If the network is slow, increase the timeout."

**Pass 3 — Polish.**
1. **Articles & demonstratives** (R4.5): confirm articles/demonstrative
   adjectives are present before specific nouns.
2. **Connecting words** (R4.4): use approved connectors (`and`, `but`,
   `then`, `thus`, "as a result", "at the same time") between related
   sentences.
3. **Paragraph structure** (descriptive only — R6.5, R6.6): one topic per
   paragraph, max six sentences; split violators.
4. **Consistency check** (R9.4, R1.11): run the "Consistency Pass" collapse
   above across the whole document.

**Re-validation after each pass:** re-segment into sentences; recount words
per R8.6; rescan for `has been`/`have been`, `-ing` after a comma,
semicolons, contractions. If nothing remains, stop and go to Phase 4.

### Phase 4 — Output Generation

**Pragmatic mode:**

```
========== ASD-STE100 Rewrite (Pragmatic) ==========

Text Type Detected: [procedural | descriptive]

Rewritten Text:
[full rewritten text]

Changes Summary:
- Sentence fragments were split to meet the sentence-length requirement.
- Passive constructions were converted to active voice.
- Phrasal verbs in several sentences were replaced by single-word approved equivalents.
- Words that carry stylistic filler rather than factual content were deleted.
```

**Strict mode:** use the Compliance Report Template below.

1. **Text Type Detected**: value from Step 2a.
2. **Rewritten Text**: final text after Phase 3.
3. **Changes Made table**: `{Original → STE100 Alternative (Rule R.X.Y)}` per
   vocabulary replacement, citing only `type_ == "rule"` IDs from `rule_map`.
4. **Violations Found by Rule ID**: group all structural violations by rule
   ID, e.g. `R5.1 → N sentences split`, `R3.6 → M passives converted`,
   `R9.3 → K phrasal verbs replaced`.
5. **General Recommendations Applied** (separate from Violations, labeled
   "recommendation" not "rule"): list any `GR-1`–`GR-8` items you acted on.
6. **Unresolved Issues**: words not found by `word_find()`/`word_fuzzy()`
   that needed human judgment (excluding expected empty results for slop
   words and legitimate domain nouns — see Step 2b); structural choices that
   are technically compliant either way.
7. **Metrics** (optional): total sentences analyzed (N), sentences fully
   compliant after rewrite (M), compliance score `P% = (M / N) * 100`.

### Error Handling

**MCP tool failure:** if a tool call fails (network issue, timeout), do not
halt. Proceed with whatever data you have and mark the output as using
incomplete validation in "Unresolved Issues."

**Empty vocabulary result that is genuinely unresolved:** when `word_find()`
returns empty AND the word is not covered by the slop table, a known POS
ruling, or a plausible domain/technical-noun justification (R1.5/R1.8/R1.12),
and `word_fuzzy()` also returns nothing useful: flag the word for human
review. Do not guess or invent an alternative — that would violate R1.1 and
R9.1 (do not fabricate STE entries or word-for-word patches where none
exist).

### Self-Check Before You Deliver — Mandatory

This step is not optional. Run these four checks on your finished draft:

1. **Word count** — Find the three longest sentences. Count words in each.
   Any sentence over the 20-word limit (procedural) or 25-word limit
   (descriptive) → split it.
2. **Banned pattern search** — Regex-scan for: `'ll`, `'re`, `'s`
   (contractions); `has been`, `have been` (present perfect); the word
   `should`; `-ing` verb forms after a comma; semicolons (`;`). Replace every
   hit.
3. **Condition-first check** — Find every `if` and `when` in your draft.
   Each must be at the **start** of its sentence, before the command:
   `"Increase the timeout if the network is slow"` →
   `"If the network is slow, increase the timeout."` Fix every mislocated
   condition.
4. **Synonym rotation check** — Find every word from the rotations you
   decided in the "Consistency Pass" above. Replace all non-chosen hits with
   your chosen single term.

Fix what the four checks find, then deliver the draft.

## Limits — What This Standard Does Not Apply To

STE is for technical facts and instructions. Do not apply it to marketing copy,
blog voice, or brand writing — those activities delete persuasion by design.
When a user asks for STE on marketing text, say so and offer it for the docs
instead.

## Compliance Report Template (Strict Mode Only)

```
========== ASD-STE100 Compliance Report ==========

Text Type Detected: [procedural | descriptive]
Mode: strict

Rewritten Text:
[full text here]

Changes Made:
[original → replacement  (Rule R.X.Y)]

Violations Found:
[Rule ID — N violations, brief description]

General Recommendations Applied:
[GR-N — brief description]

Unresolved Issues:
[word or phrase that could not be validated; suggestions from word_fuzzy()]
```

## References

- Full rule catalog and official vocabulary in the Issue 9 standard: <https://www.asd-ste100.org/>
- This skill is an unofficial aid. Not affiliated with or endorsed by ASD or STEMG.
- The full authoritative ruleset and dictionary are available live as MCP
  tools (ASD-STE100 MCP Server) when running in strict mode. This skill is
  fully self-sufficient with those tools alone; a separate subagent
  (`ste100-rewrite`, see `ste100-agent.md`) is an optional, separately
  installed component for isolated delegated execution and is not required.
