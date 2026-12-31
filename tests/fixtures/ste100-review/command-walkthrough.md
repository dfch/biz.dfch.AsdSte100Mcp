# Command walkthrough — `/ste100-review` and `/ste100-rewrite` (fixture transcript)

Fixture record for ACC-004 (REQ-005/REQ-006) of `.specmgr/feat/feat-26-ste100-reviewer/README.md`
(Task 150.105). Real OpenCode runs of the two commands. Environment, active harness files,
server configuration, and the run route (private `opencode serve` + `session.command`) are in
[`review-walkthrough.md`](review-walkthrough.md), Sections 1 and 3; they are the same here,
except for step 3 (second project without the reviewer subagent). Model output is verbatim;
long tool outputs are trimmed with explicit `[... trimmed ...]` markers; reasoning blocks are
omitted. Model: `vllm-jmp-sys1/qwen4-35b-a3b-fp8`, OpenCode 2.6.7.

## ACC-004 result

| ACC-004 item | Step | Session | Result | Evidence |
|---|---|---|---|---|
| `/ste100-review` with a file path | review walkthrough | `ses_d3bfa3319ffepAUyiv5ZDxRkTw` | PASS | `review-walkthrough.md` Section 4: input "sample.md" parsed as a file path |
| `/ste100-review` with inline text | 1 | `ses_d3bf511eeffeLkKg1rTpXLHIhD` | PASS | Step 1: inline text passed verbatim to the subagent |
| `/ste100-review` delegates to the subagent | review walkthrough, 1 | both above | PASS | `subagent` tool call with `agent: "ste100-review"`; child session agent `ste100-review`; report relayed |
| Skill fallback when the subagent is not installed | 2 | `ses_d3be4c01bffelwyRuNb51iB0P1` | PASS | project without `agent/ste100-review.md`: "The `ste100-review` subagent is not installed in this session, so I will run the review method in this session"; `skill` tool `ste100-review`; MCP calls in the main session |
| Save-to-file offer by the main session | review walkthrough, 1, 2 | all three | PASS | each run ends with a save offer and a proposed path; the file target run proposes `sample.ste100-review.md` next to the file; the file is written only after the confirmation turn (review walkthrough Section 6) |
| `/ste100-rewrite` with inline text | 3, 4 | `ses_d3bf707c6ffeRyH1h6FYSyhXFZ`, `ses_d3bf63c50ffeSicdBU9IaH4WzR` | PASS | result in chat; "The target was inline text, so no file was written." |
| `/ste100-rewrite` with a file path | 6 | `ses_d3bf4f19bffeobVLsDw8ndVBMt` | PASS | target `rewrite-target.md` (copy of the sample in the temporary project) |
| Strict by default | 3 | `ses_d3bf707c6ffeRyH1h6FYSyhXFZ` | PASS | no flag → `rules_overview`/`word_find_many` calls, "Mode: strict", rule IDs |
| `--pragmatic` | 4 | `ses_d3bf63c50ffeSicdBU9IaH4WzR` | PASS | only the `skill` tool, no MCP call; "ASD-STE100 Rewrite (Pragmatic)"; no rule IDs |
| `--review-input` | see `review-input-walkthrough.md` | `ses_d3bf0b302fferCxqV8T0ihBLXx`, `ses_d3bf0b303ffe61nPah7lbNpGLg`, `ses_d3bf511eeffeLkKg1rTpXLHIhD` | PASS | `--review-input <report>`, `--review-input <free-form review>`, and a review earlier in the conversation |
| Error for `--pragmatic --review-input` | 5 | `ses_d3bf511edffe40QV1izxWzJ0jw` | PASS | "Stopped with an error: `--pragmatic` and `--review-input` cannot be combined." with the reason; no files changed |
| Diff before a confirmed write-back | 6 | `ses_d3bf4f19bffeobVLsDw8ndVBMt` | PASS | unified diff + "May I write this change to `rewrite-target.md`?"; `md5sum` before the confirmation: `rewrite-target.md` = `sample.md` (`444a6419…`); after "Yes. Write the change to rewrite-target.md." the `write` tool wrote exactly the diffed content |

Result: ACC-004 is met. Deviations and observations are listed at the end.

## Step 0 — `opencode run` does not expand custom commands (deviation)

`opencode run --standalone --archived --title "feat-26 ACC-002 review sample.md" --format json
"/ste100-review sample.md"` (2026-12-29 23:52:08–23:55:20, session
`ses_d3bfeff34ffeJkW3b7rPkYNj3Z`). The session export shows the user message as the literal text
`/ste100-review sample.md`; the command template was not applied. The model loaded the skill by
name and ran the review in the main session (no delegation step, no save offer). First events
(JSON event stream, outputs trimmed):

**tool `skill`** (completed)

````json
{"id": "ste100-review"}
````
output:

````text
<skill_content name="ste100-review">
# Skill: ste100-review

# ASD-STE100 Simplified Technical English — Review Guide

Review a text against ASD-STE100 Issue 9 and report the result. The report
shows which words and rules conform, which do not, and w
[... output trimmed: 13540 more characters, 305 lines total ...]
````


**tool `skill`** (completed)

````json
{"id": "ste100-rewrite"}
````
output:

````text
<skill_content name="ste100-rewrite">
# Skill: ste100-rewrite

# ASD-STE100 Simplified Technical English — Rewriting Guide

Write technical text with the rules of ASD-STE100. This is the controlled
language that aerospace and defense manufacturers us
[... output trimmed: 42232 more characters, 762 lines total ...]
````

**tool `read`** (completed)

````json
{"path": "/tmp/ste100-wt.IRXq0D/proj/sample.md"}
````
output:

````text
Read file /tmp/ste100-wt.IRXq0D/proj/sample.md, lines 1-15
1: # Webhook service
2: 
3: ## Description
4: 
5: The webhook service removes old entries from the queue every hour. The configuration file is read by the server at startup; it contains the w
[... output trimmed: 405 more characters, 16 lines total ...]
````


**assistant text:**

````text
I'll run the review method on `sample.md` using live MCP data. First, let me load the rule data and tool signatures.

[... remaining events trimmed: MCP calls and the report ...]

All later steps therefore use `session.command` on a private server (see
`review-walkthrough.md` Section 3).

## Step 1 — `/ste100-review` with inline text (subagent installed)

Command text (the `text` field of `session.command`, name `ste100-review`):

```text
The operator should verify that the valve is closed; the pump may be damaged if it is started too early.
```

The subagent returned its report in the background result. Its first line is a one-line
preamble ("All data is loaded: …") before the report header; the main session relayed the report
from the header to the end without change (verified with Python: the report body after the
preamble is contained byte-for-byte in the relay text) and dropped only that preamble line. The
report also gives an unresolved word (`early`, R1.1, human review) that the review-input
walkthrough uses (step "review earlier in the conversation").

**[user]**

````text
Review text against ASD-STE100 Issue 9 with the method of the `ste100-review` skill. This command does not change the text. My input: The operator should verify that the valve is closed; the pump may be damaged if it is started too early.

Follow these steps in order:

1. **Parse my input.** It is inline text, or one or more file paths. A token that is the path of a readable file is a file path; all other input is inline text. If the input is empty, ask me for the text or the file path(s), and stop until I reply. If it is not clear if the input is text or a path, ask me.
2. **Run the review.**
   - If the `ste100-review` subagent is installed, delegate the review to it with the task tool (`subagent_type: "ste100-review"`). In the prompt, give the inline text verbatim, or the file path(s). For more than one file, ask for one report for each file.
   - If the subagent is not installed, load the `ste100-review` skill and do its review method in this session, with direct MCP tool calls.
   - If neither the subagent nor the skill is available, tell me that the review cannot run, and stop. Do not make up a review method or verdicts.
3. **Relay the report verbatim.** Show me the full report exactly as the subagent or the skill wrote it. Do not summarize, shorten, reorder, or comment on it. A later rewrite needs each finding ID and each quoted span.
4. **Offer to save the report.** After the report, ask me if I want to save it to a file. Propose a path (for a file target: next to the file, with the suffix `.ste100-review.md`). Write the file only after I confirm, and use the path that I confirm. If the file exists, ask before you overwrite it. If I do not confirm, do not write a file.

Do not rewrite or edit the reviewed text. To change the text, I can run `/ste100-rewrite`, for example with `--review-input <path>` and the saved report.
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
I'll parse the input first. The text is inline content (a sentence), not a file path. It is not empty.

The `ste100-review` subagent is available, so I'll delegate the review to it with the inline text verbatim.
````

tool call `subagent` (completed):

````json
{"agent": "ste100-review", "description": "Review text for STE100", "prompt": "Run a full ASD-STE100 Issue 9 conformance review of the following inline text. Report conformance only; do not rewrite the text.\n\nReview the text below verbatim:\n\n---\nThe operator should verify that the valve is closed; the pump may be damaged if it is started too early.\n---\n\nGive a verdict with a rule citation for each word in scope, for each rule, and for each general recommendation, from the live ASD-STE100 MCP data."}
````

output:

````text
The subagent is working in the background (sessionID: ses_d3bf50839ffeQHfkqj9rYL4tY9). You will receive a <background-result kind="subagent"> message when it goes idle, and again after each later round of work.
DO NOT sleep, poll, proactively check on its progress, or duplicate this subagent's work.
Work on non-overlapping tasks, or briefly tell the user what you launched and end your response.
To send it follow-ups or change its instructions while it runs, call subagent again with this sessionI
[... output trimmed: 2 more characters, 4 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
The `ste100-review` subagent is running the conformance review on your text. I'll relay its full report as soon as it completes.
````

_(session idle: outcome `succeeded`)_

**[synthetic message]**

````text
<background-result kind="subagent" sessionID="ses_d3bf50839ffeQHfkqj9rYL4tY9" state="completed" description="Review text for STE100">
All data is loaded: the rule set (53 rules), the recommendation set (GR-1 through GR-8, with the GR-0 section introduction removed), the full text of the rules requiring detailed judgment, all vocabulary entries, and the fuzzy/synonym candidates. All MCP calls succeeded. The report follows.

========== ASD-STE100 Review Report ==========

Text reviewed: inline text ("The operator should verify that the valve is closed; the pump may be damaged if it is started too early.")
Passages: 1 procedural, 0 descriptive (one sentence: an instruction plus a descriptive consequence clause; classified procedural — see Unresolved Issues); safety instructions: no
Validation: complete — all rule, recommendation, and vocabulary data loaded live from the MCP; no tool failures

1. Summary
   Words: 11 permitted, 4 rejected, 1 unresolved (of 16 unique base forms; 20 word tokens)
   Rules: 26 kept, 6 broken, 21 not applicable of 53
   Recommendations: 8 followed, 0 not followed of 8

2. Word Table

| Base form | Part of speech | Meaning in text | Occurrences | Entry | Source | Verdict | Rule | Finding |
|---|---|---|---|---|---|---|---|---|
| operator | noun (technical noun) | the person who operates the equipment | 1 | operator (TN11; also TN20) | STE100:9 | permitted | R1.5, R1.6, R1.8 | — |
| should | modal (dictionary entry type: v) | advice/expectation, not requirement | 1 | should (rejected v) | STE100:9 | rejected | R1.1 | W-001 |
| verify | verb | to check or confirm that something is so | 1 | verify (rejected v) | STE100:9 | rejected | R1.1 | W-002 |
| valve | noun (technical noun, no entry) | a device that controls the flow of fluid | 1 | no entry | — | permitted | R1.5 | — |
| close (closed) | verb — past participle used as adjective (state) | the valve is in the position that stops flow | 1 | CLOSE (approved v; spellings include CLOSED) | STE100:9 | permitted | R1.1, R1.4 | — |
| pump | noun (technical noun) | a machine that moves fluid | 1 | pump (TN6) | STE100:9 | permitted | R1.5, R1.6, R1.8 | — |
| may | modal (dictionary entry type: v) | possibility | 1 | may (rejected v) | STE100:9 | rejected | R1.1 | W-003 |
| damage (damaged) | verb — past participle (passive) | to cause physical harm | 1 | damage (rejected v); DAMAGE (approved n) | STE100:9 | rejected | R1.1 | W-004 |
| start (started) | verb — past participle (passive) | to begin operation | 1 | START (approved v; spellings include STARTED) | STE100:9 | permitted | R1.1, R1.4 | — |
| early | adverb | before the correct or required time | 1 | early (rejected adj) — no entry for the adverb | STE100:9 | unresolved | R1.1 | W-005 |

   Function words: 7 unique base forms confirmed in batch (the ×3, that, be — including is ×2 — if, it, too), all approved, source STE100:9; rejected function words are shown as rows above (should, may). The phrase "too early" was also looked up: no entry.
   Notes:
   - Technical-word entries with another type: none encountered.
   - Rejected technical-word entries not used in the text: pump (rejected v — the text uses pump only as a noun); close (rejected adj — the text uses only the CLOSE verb form "closed").
   - operator: two TN entries exist; TN11 (professional roles, R1.5 category 11) is selected by meaning in this text; TN20 (civil and military operations) fits a different field.
   - valve: no dictionary entry; permitted as a technical noun — it fits R1.5 category 1 (official parts information / design items) and category 6 (systems, components and circuits). The R1.5 category lists are examples only.

3. Rule Matrix

| Rule ID | Name (from rules_overview) | Verdict | Evidence or reason | Findings |
|---|---|---|---|---|
| R1.1 | Use words that are: Approved in the dictionary; Technical nouns; Technical verbs. | broken | 4 rejected words used (should, verify, may, damaged) and 1 unresolved word (early, no entry for the adverb use); all other words approved or valid technical nouns. See word table. | W-001, W-002, W-003, W-004 (W-005 unresolved, cites R1.1) |
| R1.2 | Use approved words from the dictionary only as the specified part of speech. | kept | 0 approved words used as a different part of speech. "closed" is a past participle used as an adjective, sanctioned by R3.3 and the dictionary example "MAKE SURE THAT THE CIRCUIT BREAKER IS CLOSED."; "early" (adverb) is unapproved, not an approved-word POS shift. | — |
| R1.3 | Use approved words only with their approved meanings. | kept | All approved words match their approved meanings: THAT (starts a subordinate clause), IF (condition), IT (thing previously mentioned), TOO (more than is necessary or correct), CLOSE (position that stops materials going in or out), START (begin operation), BE (occur, exist / have a property), THE (definite article). | — |
| R1.4 | Use only the approved forms of verbs and adjectives. | kept | Inflected forms are headwords or in spellings: closed ∈ CLOSE (CLOSED), started ∈ START (STARTED), is ∈ BE (IS). | — |
| R1.5 | You can use words that you can include in a technical noun category. | kept | Technical nouns fit categories: operator = TN11 (professional roles, listed in category 11); pump = TN6 (systems, components and circuits, listed in category 6); valve = no entry, fits category 1 (official parts information) and category 6 (components). | — |
| R1.6 | Use a word that is not approved in the dictionary, only when it is a technical noun or part of a technical noun. | kept | The non-approved words used in noun roles (operator, pump, valve) are all used as technical nouns. Rejected words in non-noun roles (verify, damaged, should, may, early) are recorded under R1.1; none fits a technical noun category, and R1.6 gives them no pathway. | — |
| R1.7 | Do not use words that are technical nouns as verbs. | kept | 0 technical nouns used as verbs (operator, valve, pump occur only as nouns). | — |
| R1.8 | Use technical nouns that are approved in your company, industry, or subject field. | kept | The technical nouns used are the standard subject-field terms listed in the R1.5 categories (operator — category 11; pump — category 6; valve — categories 1/6); no alternative terms introduced. | — |
| R1.9 | When you must select a technical noun, use one which is short and easy to understand. | kept | The selected technical noun "valve" (no dictionary entry) is one word and easy to understand; operator and pump are one word each. | — |
| R1.10 | Do not use regional, slang, or jargon words as technical nouns. | kept | 0 regional, slang, or jargon words. | — |
| R1.11 | Do not use different technical nouns for the same item. | kept | Each item is named once with one term (operator, valve, pump); no synonyms or variants introduced. | — |
| R1.12 | You can use verbs that you can include in a technical verb category. | not applicable | No technical verbs in the text. "verify" could not be a technical verb: the dictionary gives the approved alternative MAKE SURE, and the R1.12 note says do not use a technical verb when an approved verb gives the same information; "verify"/"damage" fit none of the four R1.12 category families. | — |
| R1.13 | Do not use technical verbs as nouns. | kept | 0 technical verbs in text; none used as nouns. | — |
| R1.14 | Use American English spelling unless other official directives tell you differently. | kept | 0 non-American spellings detected. | — |
| R2.1 | Write multi-word nouns of no more than three words. | kept | 0 multi-word nouns in text (all nouns are single words). | — |
| R2.2 | When a technical noun has more than three words, write it in full... | not applicable | No technical noun exceeds three words. | — |
| R3.1 | Only use the verb forms that are given in the dictionary. | kept | All verb forms of approved verbs are dictionary forms: is/be (BE: IS in spellings), closed (CLOSE: CLOSED), started (START: STARTED). The rejected verb "damaged" is recorded as a word finding under R1.1 (W-004), not as a form violation of an approved verb. | — |
| R3.2 | Use only these verb forms and tenses of verbs... | kept | Forms and tenses used: simple present (is closed, is started), infinitive (be after the modal), past participle as adjective (closed, per R3.3). 0 perfect tenses, 0 progressive forms. Passive constructions are governed by R3.6 (see R-001, R-002). | — |
| R3.3 | Use the past participle form as an adjective. | kept | "the valve is closed": the past participle "closed" is used as an adjective showing the condition of the valve (R3.3: this is not passive voice); the dictionary example "MAKE SURE THAT THE CIRCUIT BREAKER IS CLOSED." uses the same pattern. | — |
| R3.4 | Do not use auxiliary verbs to make complex verb constructions. | kept | 0 have + past-participle constructions. | — |
| R3.5 | Use the -ing form of a verb only as a technical noun or as a modifier in a technical noun. | kept | 0 -ing forms in text. | — |
| R3.6 | Use the active voice. In descriptive writing, you can use the passive voice only when the agent is unknown. | broken | 2 passive constructions with an implicit known agent (the operator/you, established in the first clause): "may be damaged", "is started". Active forms are possible (R3.6 Methods 3–4; compare "The volume control can be adjusted." → "You can adjust the volume control."). "is closed" is a state per R3.3, not a passive. | R-001, R-002 |
| R3.7 | Use an approved verb to describe an action, not a noun or other parts of speech. | broken | R3.7 text: "If a word is not approved as a verb in the dictionary, do not use it as a verb." The text uses "verify" and "damaged" as verbs although neither is approved as a verb. | R-003, R-004 |
| R4.1 | Write short and clear sentences. | broken | The procedural instruction is not given directly to the reader in imperative form (R4.1: "In procedures, give short and clear instructions directly to the reader (imperative form)"); and the single sentence contains two topics (the verification requirement and the damage consequence) joined by a semicolon. | R-005 |
| R4.2 | Do not omit words or use contractions to make your sentences shorter. | kept | 0 contractions in 1 sentence; all words present in full. | — |
| R4.3 | Use a vertical list for complex texts. | not applicable | The text is one sentence with no item list; no vertical list needed or present. | — |
| R4.4 | Use connecting words and connecting phrases to connect sentences that contain related topics. | not applicable | The text contains one sentence; there is no pair of sentences to connect. The semicolon joining the two clauses is assessed under R8.1 (R-007). | — |
| R4.5 | When applicable, use an article (the, a, an) or a demonstrative adjective (this, these) before a noun or a multi-word noun. | kept | All countable singular nouns carry the article "the": the operator, the valve, the pump. 0 omissions. | — |
| R5.1 | Write short sentences. Use a maximum of 20 words in each sentence. | kept | Procedural passage: 1 sentence, 20 words (measured maximum 20, average 20) — at the limit but not over. The semicolon does not end a sentence (only a period, or a colon in a vertical list per R8.4, does). After the R8.1 split the clauses would be 9 + 11 words. | — |
| R5.2 | Write only one instruction in each sentence unless two or more actions occur at the same time. | kept | The sentence contains one instruction (verify that the valve is closed); the second clause states a consequence, not an instruction. | — |
| R5.3 | Write instructions in the imperative (command) form. | broken | The instruction "The operator should verify that the valve is closed" is declarative with the modal "should", not imperative. | R-006 |
| R5.4 | When there is a condition that the reader must know about first, start the instruction with a descriptive statement... | not applicable | The instruction has no preceding condition; the conditional clause ("if it is started too early") conditions the consequence, not the instruction. | — |
| R5.5 | Write notes only to give information, not instructions. | not applicable | The text contains no notes. | — |
| R6.1 | Give information gradually. | not applicable | No descriptive passage (text classified as procedural). | — |
| R6.2 | Use key words and key phrases to give your text a logical structure. | not applicable | No descriptive passage. | — |
| R6.3 | Write short sentences. Use a maximum of 25 words in each sentence. | not applicable | No descriptive passage. (Under a descriptive reading, the single 20-word sentence would also comply.) | — |
| R6.4 | Use paragraphs to show related information. | not applicable | No descriptive passage; single-sentence text. | — |
| R6.5 | Make sure that each paragraph has only one topic. | not applicable | No descriptive passage. | — |
| R6.6 | Make sure that no paragraph has more than six sentences. | not applicable | No descriptive passage; the text has one sentence. | — |
| R7.1 | Use an applicable word (for example, warning or caution) to identify the level of risk. | not applicable | No safety instructions (no WARNING/CAUTION markers). Note: the damage statement is risk-related content but is not labeled as a safety instruction. | — |
| R7.2 | Start a safety instruction with a clear and accurate command or condition. | not applicable | No safety instructions. | — |
| R7.3 | Give an explanation to show the risk or possible result. | not applicable | No safety instructions. (The text does give a possible result — damage — as rationale, but without a safety label.) | — |
| R8.1 | You can use all standard English punctuation marks but not the semicolon (;). | broken | 1 semicolon: "closed; the". | R-007 |
| R8.2 | Use hyphens (-) to connect words that are directly related. | not applicable | No multi-word technical nouns or directly related word groups in text; 0 hyphens. | — |
| R8.3 | You can use parentheses: [permitted uses]. | not applicable | 0 parentheses in text. | — |
| R8.4 | In a vertical list, a colon (:) has the same effect on word count as a period and shows the end of a sentence. | not applicable | No vertical lists, no colons. | — |
| R8.5 | When you put text in parentheses, it counts as one word in that sentence. | not applicable | 0 parenthetical text. | — |
| R8.6 | Count each of these elements as one word: [numbers, units, abbreviations, identifiers, quoted text, titles, proper nouns]. | not applicable | No numbers, units, abbreviations, identifiers, quoted text, titles, or proper nouns in text. | — |
| R8.7 | Hyphenated words count as one word. | not applicable | 0 hyphenated words. | — |
| R9.1 | Use a different sentence construction to write a sentence when a word-for-word replacement is not sufficient. | kept | The text makes no word-for-word replacements; it uses unapproved words directly (recorded under R1.1). For the repair: DAMAGE (alternative for damage) is a noun — a different part of speech — so a different sentence construction is required; SHORT (alternative for early) is an adjective for an adverb — also a construction change. | — |
| R9.2 | Use each approved word correctly. | kept | Derived from the word table: no word finding cites a restricted-meaning misuse; all approved words used match their approved meanings (word table). The R9.2 example on damage (approved n, not v) supports W-004. | — |
| R9.3 | When you use two words together, do not make phrasal verbs. | kept | 0 phrasal verbs ("verify that..." — that is a conjunction; "started too early" — no particle). | — |
| R9.4 | When you select terminology or wording, always use a consistent style. | kept | Each term occurs once; no competing synonyms or inconsistent wording for the same item. | — |

4. General Recommendations

| Recommendation ID | Name | Verdict | Evidence or reason | Findings |
|---|---|---|---|---|
| GR-1 | The conjunction that | followed | The subordinate clause after "verify" is introduced by "that" ("verify that the valve is closed"), as GR-1 requires ("use the conjunction that as much as possible"). | — |
| GR-2 | The preposition with | followed | No occasion: 0 occurrences of "with"; no ambiguity risk. | — |
| GR-3 | How to use pronouns | followed | The only pronoun, "it" (approved, IT), has one clear antecedent ("the pump"): of operator/valve/pump, only the pump is "started", so no ambiguity. Judgment note in Unresolved Issues. | — |
| GR-4 | The pronoun this | followed | No occasion: 0 occurrences of "this". | — |
| GR-5 | False friends | followed | No occasion detected: no evidence of first-language meaning interference; words are used with their English meanings. | — |
| GR-6 | Latin abbreviations | followed | No occasion: 0 Latin abbreviations (e.g., e.g., etc., i.e.). | — |
| GR-7 | Inclusive language | followed | Gender-neutral: "operator" is a neutral professional term; 0 gender-specific pronouns or terms (he/she/man/woman). | — |
| GR-8 | Possessive form | followed | No occasion: 0 possessive forms. | — |

5. Findings

[W-001] R1.1 — "should" — Passage 1, sentence 1
  Reason: "should" is rejected in the ASD-STE100 Issue 9 dictionary (entry: should, type v, source STE100:9). Used here as a modal.
  Fix or alternatives: MUST (approved v) — dictionary example: "PERSONNEL MUST USE PROTECTIVE CLOTHING." (non-STE: "Personnel should wear protective clothing."); IF (approved conj) — for the conditional sense ("Should a system failure occur..." → "IF A SYSTEM FAILURE OCCURS..."). MUST matches the requirement sense here; note that under R5.3 (R-006) the instruction becomes imperative, which may remove the modal entirely.

[W-002] R1.1 — "verify" — Passage 1, sentence 1
  Reason: "verify" is rejected in the dictionary (entry: verify, type v, source STE100:9).
  Fix or alternatives: MAKE SURE (approved v) — dictionary example: "MAKE SURE THAT THE FITTINGS ARE TIGHT." (non-STE: "Verify the tightness of the fittings.")

[W-003] R1.1 — "may" — Passage 1, sentence 1
  Reason: "may" is rejected in the dictionary (entry: may, type v, source STE100:9). Used here to express possibility.
  Fix or alternatives: CAN (approved v) — dictionary example: "IF YOU USE INCORRECT EQUIPMENT, YOU CAN CAUSE DAMAGE TO THE VANES." (its non-STE example, "The vanes may be damaged by using incorrect equipment.", is structurally identical to this text's span); POSSIBLY (approved adv) — "IF YOU CANNOT ENGAGE THE ROD AND THE PISTON, THE LENGTH OF THE NEW ROD IS POSSIBLY INCORRECT."

[W-004] R1.1 — "damaged" — Passage 1, sentence 1
  Reason: the base verb "damage" is rejected in the dictionary (entry: damage, type v, source STE100:9); "damaged" is its past participle, used in the passive construction "may be damaged". No technical-verb entry exists for "damage", and it fits no R1.12 category; the dictionary gives a noun alternative.
  Fix or alternatives: DAMAGE (approved n) — dictionary examples: "DISCONNECT THE SPRING TO PREVENT DAMAGE TO THE ROD."; R9.2/R3.7 example: "Be careful not to damage the sleeve." → "Be careful not to cause damage to the sleeve." The alternative has a different part of speech, so the fix requires a different sentence construction (R9.1).

[W-005] R1.1 — "early" — Passage 1, sentence 1
  Reason: used as an adverb ("started too early"). The dictionary has no entry for the adverb "early"; the only entry is "early" as an adjective, rejected (source STE100:9). Verdict: unresolved — human review required (no verdict-table row covers a rejected word used as a different part of speech).
  Fix or alternatives: The rejected adjective entry's alternative is SHORT (approved adj) — a different part of speech, so word-for-word replacement is not sufficient (R9.1 requires a different sentence construction). word_fuzzy suggestions: nearly (rejected adv; alternative ALMOST), partly (rejected adv; alternative NOT FULLY), deadly (rejected adj; alternative KILL), ear (TN) — none carries the meaning "before the required time". word_synonym: OTHER (approved adj/pron) — not applicable. No approved adverb alternative is given in the MCP data.

[R-001] R3.6 — "the pump may be damaged" — Passage 1, sentence 1
  Reason: passive construction (modal + be + past participle). R3.6 test "by whom or by what?": the agent is implicit and known (the operator/you, established in the first clause); R3.6 requires the active voice and permits the passive in descriptive writing only when the agent is unknown. Compare the R3.6 example "The volume control can be adjusted." (non-STE) → "You can adjust the volume control." (descriptive) / "Adjust the volume control." (procedural), and the dictionary may entry: "The vanes may be damaged by using incorrect equipment." (non-STE) → "IF YOU USE INCORRECT EQUIPMENT, YOU CAN CAUSE DAMAGE TO THE VANES." (STE).
  Fix or alternatives: rewrite in the active voice with you/we as the subject (R3.6 Method 4) or the imperative in procedural writing (Method 3); use the approved noun DAMAGE (see W-004).

[R-002] R3.6 — "if it is started too early" — Passage 1, sentence 1
  Reason: passive construction (be + past participle). The agent of "start" is implicit and known (the operator/you); R3.6 requires the active voice; the passive is permitted in descriptive writing only when the agent is unknown.
  Fix or alternatives: active voice with you as the subject (R3.6 Method 4), following the pattern of "On the ground, you can open the valve with the override handle."

[R-003] R3.7 — "verify" — Passage 1, sentence 1
  Reason: R3.7: "If a word is not approved as a verb in the dictionary, do not use it as a verb." "verify" is not approved as a verb (rejected entry), and an approved verb giving the same information exists.
  Fix or alternatives: use the approved verb MAKE SURE (see W-002); see the R3.7 examples.

[R-004] R3.7 — "damaged" — Passage 1, sentence 1
  Reason: "damage" is not approved as a verb in the dictionary (rejected entry); R3.7: do not use it as a verb — use a different sentence construction.
  Fix or alternatives: a different construction with the approved noun DAMAGE (see W-004); R9.2 example: "not to damage the sleeve" → "not to cause damage to the sleeve".

[R-005] R4.1 — "The operator should verify that the valve is closed; the pump may be damaged if it is started too early." — Passage 1, sentence 1
  Reason: R4.1: in procedures, give short and clear instructions directly to the reader (imperative form) — the instruction here is a third-person declarative with a modal, not direct/imperative; and the single sentence carries two topics (the verification requirement and the damage consequence) joined by a semicolon, while R4.1's descriptive guidance requires one topic per sentence.
  Fix or alternatives: divide the text into separate sentences, one topic each (see the R8.1 fix, R-007), and give the instruction directly (see R5.3, R-006); see the R4.1 examples.

[R-006] R5.3 — "The operator should verify that the valve is closed" — Passage 1, sentence 1
  Reason: R5.3: write instructions in the imperative (command) form. The instruction is declarative ("The operator should verify..."), not imperative.
  Fix or alternatives: imperative form; see the R5.3 examples and R3.6 Method 3 ("The test can be continued by the operator." → "Continue the test.").

[R-007] R8.1 — "closed; the" — Passage 1, sentence 1
  Reason: the text uses a semicolon. R8.1: the semicolon is not permitted in STE; as an alternative, always write two different sentences. (The R8.1 non-STE example has the same structure: "Examine the removed parts; replace the damaged ones.")
  Fix or alternatives: replace the semicolon with a period and write two sentences; see the R8.1 examples.

6. Unresolved Issues

- W-005 "early" (adverb): no approved entry for the adverb use. The rejected adjective entry's alternative SHORT is an adjective, so a word-for-word replacement is not possible (R9.1 requires a different sentence construction). The fuzzy and synonym suggestions give no approved adverb with this meaning. A human decision is needed on the replacement construction.
- Passage classification (analytical judgment): the text is one sentence containing an instruction (procedural content) and a consequence statement (descriptive content). It is classified here as one procedural passage; R5.x was applied and R6.x is not applicable. If the whole text were read as descriptive instead: R6.3 would apply and the 20-word sentence would comply (≤ 25), R6.6 would comply (1 sentence ≤ 6), and R5.1–R5.4 would become not applicable. The R3.6 findings (R-001, R-002) stand under either reading, because the agent of "start"/"damage" is implicit and known (you/operator) and the passive is permitted in descriptive writing only when the agent is unknown (compare the R3.6 example "The volume control can be adjusted.").
- Safety-instruction judgment: the damage statement is risk-related content but carries no WARNING/CAUTION label, so R7.1–R7.3 were assessed as not applicable. If the author intends a safety instruction, R7.1 would require a risk-level word.
- GR-3 pronoun judgment: "it" (antecedent "the pump") was judged unambiguous on meaning — only the pump is "started" among operator/valve/pump. A conservative alternative would repeat "the pump". A human may confirm.
- No MCP tool failures; all rule, recommendation, and vocabulary data were loaded live for this review.
</background-result>
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `shell` (completed):

````json
{"command": "ls -la /tmp/ste100-wt.IRXq0D/proj/ste100-review.md 2>&1; echo \"---\"; ls /tmp/ste100-wt.IRXq0D/proj/ 2>&1"}
````

output:

````text
ls: cannot access '/tmp/ste100-wt.IRXq0D/proj/ste100-review.md': No such file or directory
---
freeform-review.md
freeform-target.md
opencode.json
review-edited.md
review-target.md
rewrite-target.md
sample.md
sample.ste100-review.md

````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
[... 161 lines trimmed: the review report body, byte-identical to the first copy (in the `[synthetic message]`) ...]

---

Do you want me to save this report to a file? Since the input was inline text, I propose `/tmp/ste100-wt.IRXq0D/proj/inline-text.ste100-review.md` (this path does not exist yet, so no overwrite is needed). Confirm the path, or give me a different one, and I will write the file only after your confirmation.
````

_(session idle: outcome `succeeded`)_

## Step 2 — `/ste100-review` skill fallback (subagent not installed)

A second temporary project `/tmp/ste100-wt.IRXq0D/proj2` held the same files minus
`agent/ste100-review.md` (7 files; `opencode debug agents` listed `ste100-rewrite` and the
global `ste100`, but no `ste100-review`). A second private server
(`opencode serve --port 47614`) ran in that directory. Same inline text as step 1.

**[user]**

````text
Review text against ASD-STE100 Issue 9 with the method of the `ste100-review` skill. This command does not change the text. My input: The operator should verify that the valve is closed; the pump may be damaged if it is started too early.

Follow these steps in order:

1. **Parse my input.** It is inline text, or one or more file paths. A token that is the path of a readable file is a file path; all other input is inline text. If the input is empty, ask me for the text or the file path(s), and stop until I reply. If it is not clear if the input is text or a path, ask me.
2. **Run the review.**
   - If the `ste100-review` subagent is installed, delegate the review to it with the task tool (`subagent_type: "ste100-review"`). In the prompt, give the inline text verbatim, or the file path(s). For more than one file, ask for one report for each file.
   - If the subagent is not installed, load the `ste100-review` skill and do its review method in this session, with direct MCP tool calls.
   - If neither the subagent nor the skill is available, tell me that the review cannot run, and stop. Do not make up a review method or verdicts.
3. **Relay the report verbatim.** Show me the full report exactly as the subagent or the skill wrote it. Do not summarize, shorten, reorder, or comment on it. A later rewrite needs each finding ID and each quoted span.
4. **Offer to save the report.** After the report, ask me if I want to save it to a file. Propose a path (for a file target: next to the file, with the suffix `.ste100-review.md`). Write the file only after I confirm, and use the path that I confirm. If the file exists, ask before you overwrite it. If I do not confirm, do not write a file.

Do not rewrite or edit the reviewed text. To change the text, I can run `/ste100-rewrite`, for example with `--review-input <path>` and the saved report.
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `skill` (completed):

````json
{"id": "ste100-review"}
````

output:

````text
<skill_content name="ste100-review">
# Skill: ste100-review

# ASD-STE100 Simplified Technical English — Review Guide

Review a text against ASD-STE100 Issue 9 and report the result. The report
shows which words and rules conform, which do not, and why. Every verdict
cites a rule or recommendation ID from the live MCP ruleset and gives its
evidence.

This skill does **not** rewrite the text. It reads the text, calls the MCP
tools, and writes a report. To change the text, use the `ste100-rewrite`
[... output trimmed: 13291 more characters, 305 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `skill` (completed):

````json
{"id": "ste100-rewrite"}
````

output:

````text
<skill_content name="ste100-rewrite">
# Skill: ste100-rewrite

# ASD-STE100 Simplified Technical English — Rewriting Guide

Write technical text with the rules of ASD-STE100. This is the controlled
language that aerospace and defense manufacturers use for maintenance
documentation so that a tired reader who is not a native English speaker will
not misread an instruction. The rules remove typical AI-writing signals as
a side effect: long sentences, synonym rotation, hedges, filler clauses, and
de
[... output trimmed: 41983 more characters, 762 lines total ...]
````

tool call `execute` (completed):

````json
{"code": "const r = await search({ namespace: \"asdste100\", limit: 50 });\nreturn r;"}
````

output:

````text
{"items":[{"path":"tools.asdste100.rules_by_category","description":"\nSearch for rules in the ruleset by exact category name (case-insensitive).\n\nUse `rules_toc` first if you do not know the exact category names.\n\nParameters\n----------\ncategory:\n    The category name to search for, e.g. ``\"Technical nouns\"``.\n\nReturns\n-------\nlist[Rule]\n    A (possibly empty) list of matching rules.\n","signature":"tools.asdste100.rules_by_category({\n  /** The exact category name to search for, e
[... output trimmed: 27764 more characters, 1 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
The `ste100-review` subagent is not installed in this session, so I will run the review method in this session with direct MCP tool calls, as instructed.

Loading the live rule data and the technical-noun/verb categories first.
````

tool call `execute` (completed):

````json
{"code": "const overview = await tools.asdste100.rules_overview({ type_: \"rule\", brief: false });\nconst recs = await tools.asdste100.rules_overview({ type_: \"recommendation\" });\nreturn { ruleCount: overview.result.length, rules: overview.result, recCount: recs.result.length, recs: recs.result };"}
````

output:

````text
{"ruleCount":53,"rules":[{"id_":"R1.1","type_":"rule","section":"Words","category":"Which words can you use?","name":"Use words that are:  \n - Approved in the dictionary  \n - Technical nouns  \n - Technical verbs.","summary":"Simplified Technical English (STE) has a controlled dictionary (part 2) that gives the words most frequently used in technical writing. You can also use words that are not in the dictionary if you can include them in the specified categories of technical nouns and technic
[... output trimmed: 27718 more characters, 1 lines total ...]
````

tool call `execute` (completed):

````json
{"code": "const r15 = await tools.asdste100.rules_examples({ id_: \"R1.5\", max_results: 100 });\nconst r112 = await tools.asdste100.rules_examples({ id_: \"R1.12\", max_results: 100 });\nreturn { r15: { total: r15.total, truncated: r15.truncated, results: r15.results }, r112: { total: r112.total, truncated: r112.truncated, results: r112.results } };"}
````

output:

````text
{"r15":{"total":49,"truncated":false,"results":[{"type_":"text","data":"The dictionary does not include technical nouns because there are too many, and each subject field uses different technical nouns for their texts.","rule_id":"R1.5"},{"type_":"text","data":"You can find many of these technical nouns in your company glossary or terminology database. STE gives you a list of categories, with examples, to help you:  \n - Select technical nouns to put in your company glossary or terminology datab
[... output trimmed: 22880 more characters, 1 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
Rule set (53 rules), recommendation set (GR-1 to GR-8), and the R1.5/R1.12 technical-noun and technical-verb categories are loaded. Now the vocabulary scan of every candidate (base forms and inflected forms), plus function words.
````

tool call `execute` (completed):

````json
{"code": "const terms = [\"operator\",\"should\",\"verify\",\"valve\",\"closed\",\"close\",\"pump\",\"may\",\"damaged\",\"damage\",\"started\",\"start\",\"too\",\"early\",\"the\",\"that\",\"is\",\"be\",\"if\",\"it\",\"too early\"];\nconst r = await tools.asdste100.word_find_many({ terms });\nreturn r.result;"}
````

output:

````text
[{"term":"operator","results":[{"name":"operator","status":"approved","type_":"TN","meanings":[],"spellings":[],"alternatives":[],"source":"STE100:9","category":"TN11","ste_example":[],"nonste_example":[],"note":{"value":"See 'STE100:9' (TN11).","words":[],"ste_example":null,"nonste_example":null}},{"name":"operator","status":"approved","type_":"TN","meanings":[],"spellings":[],"alternatives":[],"source":"STE100:9","category":"TN20","ste_example":[],"nonste_example":[],"note":{"value":"See 'STE1
[... output trimmed: 10668 more characters, 1 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
The vocabulary scan is complete. Two words need follow-up: `early` (rejected, but used adverbially — the only entry is an adjective) and `valve` (no entry, needs a technical-noun confirmation). Running the suggested lookups.
````

tool call `execute` (completed):

````json
{"code": "const fe = await tools.asdste100.word_fuzzy({ term: \"early\" });\nconst se = await tools.asdste100.word_synonym({ term: \"early\" });\nconst fv = await tools.asdste100.word_fuzzy({ term: \"valve\" });\nconst sv = await tools.asdste100.word_synonym({ term: \"valve\" });\nreturn {\n  fuzzy_early: fe.result.map(w=>({name:w.name,status:w.status,type_:w.type_,alts:(w.alternatives||[]).map(a=>a.name)})),\n  syn_early: se.result.map(w=>({name:w.name,status:w.status,type_:w.type_})),\n  fuzzy_valve: fv.result.map(w=>({name:w.name,status:w.status,type_:w.type_})),\n  syn_valve: sv.result.map
[... input trimmed: 56 more characters, 1 lines total ...]
````

output:

````text
{"fuzzy_early":[{"name":"deadly","status":"rejected","type_":"adj","alts":["KILL"]},{"name":"ear","status":"approved","type_":"TN","alts":[]},{"name":"early","status":"rejected","type_":"adj","alts":["SHORT"]},{"name":"nearly","status":"rejected","type_":"adv","alts":["ALMOST"]},{"name":"partly","status":"rejected","type_":"adv","alts":["NOT FULLY"]}],"syn_early":[{"name":"OTHER","status":"approved","type_":"adj"},{"name":"OTHER","status":"approved","type_":"pron"}],"fuzzy_valve":[{"name":"able"
[... output trimmed: 247 more characters, 1 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
Analysis complete. All MCP calls succeeded (ruleset, recommendations, R1.5/R1.12 categories, vocabulary scan, and follow-up lookups), so validation is complete. The `ste100-review` subagent is not installed, so this report was produced in-session by the skill's method.

```
========== ASD-STE100 Review Report ==========

Text reviewed: inline text
Passages: 1 procedural, 1 descriptive; safety instructions: no
Validation: complete

The two clauses are joined by a semicolon. For analysis they are treated as
two sentences: Passage 1 (procedural) "The operator should verify that the
valve is closed"; Passage 2 (descriptive) "the pump may be damaged if it is
started too early". The semicolon itself is cited under R8.1.

1. Summary
   Words: 12 permitted, 4 rejected, 0 unresolved
   Rules: 29 kept, 3 broken, 21 not applicable of 53
   Recommendations: 8 followed, 0 not followed of 8

2. Word Table
   | Base form | Part of speech | Meaning in text | Occurrences | Entry | Source | Verdict | Rule | Finding |
   | operator | noun | professional role, person who operates | 1 | operator (TN) | STE100:9 (TN) | permitted | R1.5 | — |
   | should | modal verb | expresses a requirement | 1 | should (rejected v) | STE100:9 | rejected | R1.1 | W-001 |
   | verify | verb | to confirm or check | 1 | verify (rejected v) | STE100:9 | rejected | R1.1 | W-002 |
   | valve | noun | flow-control component | 1 | no entry | — | permitted | R1.5 | — |
   | close (closed) | verb; past participle used as adjective | valve in the closed position | 1 | CLOSE (v); spelling CLOSED | STE100:9 | permitted | R1.4, R3.3 | — |
   | pump | noun | machine that moves fluid | 1 | pump (TN) | STE100:9 (TN) | permitted | R1.5 | — |
   | may | modal verb | expresses possibility | 1 | may (rejected v) | STE100:9 | rejected | R1.1 | W-003 |
   | damaged | adjective | affected by damage | 1 | DAMAGED (approved adj) | STE100:9 | permitted | R1.1 | — |
   | start (started) | verb; past participle | to begin an operation | 1 | START (v); spelling STARTED | STE100:9 | permitted | R1.4 | — |
   | too | adverb | more than is necessary or correct | 1 | TOO (approved adv) | STE100:9 | permitted | R1.1 | — |
   | early | adjective/adverb | before the correct time | 1 | early (rejected adj) | STE100:9 | rejected | R1.1 | W-004 |

   Function words: 5 confirmed in batch (the x3, that x1, be/is x3, if x1, it x1); none rejected.
   Notes:
   - valve has no dictionary entry; permitted as a technical noun (R1.5 category 6, systems/
     components; it also appears in STE examples, e.g. the pump entry "OPEN THE VALVE").
   - operator and pump are technical-noun entries (type TN), so they are technical words, not
     dictionary entries; both approved.
   - "closed" and "started" are approved spellings of CLOSE and START (R1.4).
   - DAMAGED is a dictionary-approved adjective; "may be damaged" is modal + be + adjective,
     not a passive construction.
   - word_fuzzy/word_synonym for "valve" returned no relevant entry; for "early" they returned
     no usable adverb alternative.

3. Rule Matrix
   | Rule ID | Name (from rules_overview) | Verdict | Evidence or reason | Findings |
   | R1.1 | Use words that are: Approved in the dictionary, Technical nouns, Technical verbs. | broken | 4 rejected dictionary entries: should, verify, may, early. | W-001, W-002, W-003, W-004 |
   | R1.2 | Use approved words from the dictionary only as the specified part of speech. | kept | Approved words used as their listed part of speech (DAMAGED as adjective, THE as article, TOO as adverb). | — |
   | R1.3 | Use approved words only with their approved meanings. | kept | Approved meanings used (TOO "more than is necessary"; CLOSE "stop or prevent materials from going in or out"). | — |
   | R1.4 | Use only the approved forms of verbs and adjectives. | kept | Inflected forms are approved spellings: CLOSED (CLOSE), STARTED (START), IS (BE). | — |
   | R1.5 | You can use words that you can include in a technical noun category. | kept | Technical nouns used correctly: operator (TN11), pump (TN6), valve (component, category 6). | — |
   | R1.6 | Use a word that is not approved in the dictionary, only when it is a technical noun or part of a technical noun. | kept | valve (no dictionary entry) used as a technical noun. | — |
   | R1.7 | Do not use words that are technical nouns as verbs. | kept | No technical noun used as a verb (pump, valve, operator all used as nouns). | — |
   | R1.8 | Use technical nouns that are approved in your company, industry, or subject field. | kept | Technical nouns (valve, pump, operator) are standard subject-field terms. | — |
   | R1.9 | When you must select a technical noun, use one which is short and easy to understand. | kept | Technical nouns are single words (<=3 words): valve, pump, operator. | — |
   | R1.10 | Do not use regional, slang, or jargon words as technical nouns. | kept | No regional, slang, or jargon technical nouns. | — |
   | R1.11 | Do not use different technical nouns for the same item. | kept | Consistent naming: "valve" and "pump" each used as one term. | — |
   | R1.12 | You can use verbs that you can include in a technical verb category. | not applicable | No technical verbs in the text. | — |
   | R1.13 | Do not use technical verbs as nouns. | not applicable | No technical verbs in the text. | — |
   | R1.14 | Use American English spelling unless other official directives tell you differently. | kept | American spelling; no British variants present. | — |
   | R2.1 | Write multi-word nouns of no more than three words. | not applicable | No multi-word nouns in the text. | — |
   | R2.2 | When a technical noun has more than three words, write it in full... | not applicable | No technical noun longer than three words. | — |
   | R3.1 | Only use the verb forms that are given in the dictionary. | kept | Verb forms used are dictionary forms: is, closed, started. | — |
   | R3.2 | Use only these verb forms and tenses: infinitive, imperative, simple present, simple past, simple future, past participle as adjective. | kept | Verb forms within the approved set (simple present "is"; past participle "closed", "started"). | — |
   | R3.3 | Use the past participle form as an adjective. | kept | "closed" used as a past participle adjective showing the valve's condition (not passive). | — |
   | R3.4 | Do not use auxiliary verbs to make complex verb constructions. | kept | No present perfect or have + past participle constructions. | — |
   | R3.5 | Use the -ing form of a verb only as a technical noun or as a modifier in a technical noun. | not applicable | No -ing verb forms in the text. | — |
   | R3.6 | Use the active voice. In descriptive writing, you can use the passive voice only when the agent is unknown. | kept | The only passive ("is started") is in the descriptive passage with an unknown agent; permitted. | — |
   | R3.7 | Use an approved verb to describe an action, not a noun or other parts of speech. | kept | Actions described with verbs (verify, started), not nouns. | — |
   | R4.1 | Write short and clear sentences. | kept | Sentences short and clear (9 and 11 words after the implied split). | — |
   | R4.2 | Do not omit words or use contractions to make your sentences shorter. | kept | No contractions; no omitted words. | — |
   | R4.3 | Use a vertical list for complex texts. | not applicable | No list of items or steps needed. | — |
   | R4.4 | Use connecting words and connecting phrases to connect sentences that contain related topics. | kept | The two related clauses are logically connected (instruction and consequence); the relationship is clear. The semicolon is cited under R8.1. | — |
   | R4.5 | When applicable, use an article (the, a, an) or a demonstrative adjective before a noun. | kept | Articles present before nouns: "the operator", "the valve", "the pump". | — |
   | R5.1 | Write short sentences. Use a maximum of 20 words in each sentence. | kept | Procedural passage: maximum 9 words, average 9 (<=20). | — |
   | R5.2 | Write only one instruction in each sentence unless two or more actions occur at the same time. | kept | One instruction (verify) in the procedural sentence. | — |
   | R5.3 | Write instructions in the imperative (command) form. | broken | The instruction "The operator should verify..." is not in the imperative form. | R-001 |
   | R5.4 | When there is a condition that the reader must know about first, start the instruction with a descriptive statement... | not applicable | No condition-before-command structure in the procedural passage. | — |
   | R5.5 | Write notes only to give information, not instructions. | not applicable | No notes in the text. | — |
   | R6.1 | Give information gradually. | kept | Descriptive passage gives one subject (pump damage) with its condition. | — |
   | R6.2 | Use key words and key phrases to give your text a logical structure. | not applicable | Text too short for key-word structural analysis. | — |
   | R6.3 | Write short sentences. Use a maximum of 25 words in each sentence. | kept | Descriptive passage: maximum 11 words, average 11 (<=25). | — |
   | R6.4 | Use paragraphs to show related information. | not applicable | Single short passage; no paragraph structure needed. | — |
   | R6.5 | Make sure that each paragraph has only one topic. | not applicable | Single short topic. | — |
   | R6.6 | Make sure that no paragraph has more than six sentences. | kept | 2 sentences in the passage (<=6). | — |
   | R7.1 | Use an applicable word (for example, warning or caution) to identify the level of risk. | not applicable | No safety-instruction marker (WARNING/CAUTION). Note: the text describes damage risk ("the pump may be damaged"), which would require a CAUTION if formatted as a safety instruction. | — |
   | R7.2 | Start a safety instruction with a clear and accurate command or condition. | not applicable | No safety instruction present. | — |
   | R7.3 | Give an explanation to show the risk or possible result. | not applicable | No safety instruction present. | — |
   | R8.1 | You can use all standard English punctuation marks but not the semicolon (;). | broken | One semicolon present ("closed; the pump"). | R-002 |
   | R8.2 | Use hyphens (-) to connect words that are directly related. | not applicable | No hyphenated compound adjectives. | — |
   | R8.3 | You can use parentheses: ... | not applicable | No parentheses. | — |
   | R8.4 | In a vertical list, a colon (:) has the same effect on word count as a period... | not applicable | No vertical list. | — |
   | R8.5 | When you put text in parentheses, it counts as one word in that sentence. | not applicable | No parentheses. | — |
   | R8.6 | Count each of these elements as one word: numbers, units, abbreviations, identifiers, quoted text, titles, proper nouns. | not applicable | No numbers, abbreviations, or quoted text. | — |
   | R8.7 | Hyphenated words count as one word. | not applicable | No hyphenated words. | — |
   | R9.1 | Use a different sentence construction to write a sentence when a word-for-word replacement is not sufficient. | not applicable | Rewriting practice; no un-restructured word-for-word patch in the original. Relevant to fixing "early" (see W-004). | — |
   | R9.2 | Use each approved word correctly. | kept | Approved words used with correct meaning and part of speech. | — |
   | R9.3 | When you use two words together, do not make phrasal verbs. | kept | No phrasal verbs. | — |
   | R9.4 | When you select terminology or wording, always use a consistent style. | kept | Consistent terminology (valve, pump); no synonym rotation. | — |

4. General Recommendations
   | Recommendation ID | Name | Verdict | Evidence or reason | Findings |
   | GR-1 | The conjunction that | followed | The text uses "that" after "verify" ("verify that the valve is closed"). | — |
   | GR-2 | The preposition with | followed | No "with" preposition in the text (no occasion). | — |
   | GR-3 | How to use pronouns | followed | "it" in "if it is started" has a clear antecedent ("the pump"). | — |
   | GR-4 | The pronoun this | followed | No bare "this" in the text (no occasion). | — |
   | GR-5 | False friends | followed | No false friends present (no occasion). | — |
   | GR-6 | Latin abbreviations | followed | No e.g./i.e./etc. in the text (no occasion). | — |
   | GR-7 | Inclusive language | followed | "The operator" is a neutral professional role. | — |
   | GR-8 | Possessive form | followed | No possessive apostrophe form in the text (no occasion). | — |

5. Findings
   [W-001] R1.1 — "should" — Passage 1, sentence 1
     Reason: "should" is a rejected dictionary entry (modal verb expressing a requirement). STE does not permit "should".
     Fix or alternatives: MUST (for a requirement) or IF (conditional construction). [MCP alternatives for "should".]

   [W-002] R1.1 — "verify" — Passage 1, sentence 1
     Reason: "verify" is a rejected dictionary entry (verb). STE does not permit "verify".
     Fix or alternatives: MAKE SURE. [MCP example: "MAKE SURE THAT THE FITTINGS ARE TIGHT." — so "verify that X" becomes "make sure that X".]

   [W-003] R1.1 — "may" — Passage 2, sentence 2
     Reason: "may" is a rejected dictionary entry (modal verb expressing possibility). STE does not permit "may".
     Fix or alternatives: CAN (possibility) or POSSIBLY (adverb). [MCP alternatives for "may".]

   [W-004] R1.1 — "early" — Passage 2, sentence 2
     Reason: "early" is a rejected dictionary entry (adjective). The text uses it adverbially ("started too early"); there is no approved adverb entry.
     Fix or alternatives: SHORT (the MCP alternative for "early") is an adjective and does not fit the adverbial use, so a word-for-word replacement is not sufficient and the sentence needs a different construction (R9.1). word_fuzzy and word_synonym returned no approved adverb alternative.

   [R-001] R5.3 — "The operator should verify that the valve is closed" — Passage 1, sentence 1
     Reason: the instruction is not in the imperative (command) form required for procedural writing.
     Fix or alternatives: write the instruction in the imperative form. (See also W-001 "should" and W-002 "verify".)

   [R-002] R8.1 — "closed; the pump" — between Passage 1 and Passage 2
     Reason: the semicolon (;) is not permitted in STE.
     Fix or alternatives: write two separate sentences; split at the semicolon.

6. Unresolved Issues
   - "early" (adverbial use): the MCP alternative SHORT is an adjective and does not fit the
     adverbial use ("started too short" is not correct). The fix needs a different sentence
     construction or a human decision. word_fuzzy and word_synonym gave no approved adverb
     alternative.
   - Safety-instruction consideration: the text describes damage risk ("the pump may be damaged
     if it is started too early"). If this is intended as a safety instruction, it should carry a
     CAUTION (damage risk). As written there is no WARNING/CAUTION marker, so R7.x is not
     applicable. This is a judgment call for the author.
   - Passage classification: Passage 2 is classified as descriptive (it explains a consequence).
     If the author intends it as procedural, the passive "is started" would need re-examination
     under R3.6.
   - No MCP tool failures; validation is complete.
```

Would you like me to save this report to a file? Since the input was inline text (not a file), I propose saving it to `/tmp/ste100-wt.IRXq0D/proj2/ste100-review.md`. I will check whether the file already exists before writing and will not write it unless you confirm — tell me the path you want if you prefer a different one.
````

_(session idle: outcome `succeeded`)_

## Step 3 — `/ste100-rewrite` with inline text (strict by default)

Command text (name `ste100-rewrite`):

```text
You should check the valve before you start the pump; the pump may be damaged if the valve is utilized incorrectly.
```

**[user]**

````text
Rewrite text to ASD-STE100 Issue 9 with the `ste100-rewrite` skill. My input: You should check the valve before you start the pump; the pump may be damaged if the valve is utilized incorrectly.

Follow these steps in order:

1. **Parse my input.** It contains the target and optional flags:
   - The target is inline text, or one file path. A token that is the path of a readable file is the file target; all other input is inline text. If there is no target, ask me for the text or the file path, and stop until I reply.
   - `--pragmatic` selects pragmatic mode.
   - `--review-input <path>` gives a review of the target as input: a `ste100-review` report or a free-form review from another agent. If I point to a review earlier in this conversation, use that review in the same way.
2. **Check the flags.** If I give `--pragmatic` together with a review (`--review-input`, or a review from this conversation), stop with an error. Tell me why: review input needs strict mode, because each finding must be re-checked with the MCP vocabulary and rule data and cited with rule IDs. Do not choose a mode for me. If the review file cannot be read, tell me and stop.
3. **Select the mode.** Strict mode is the default. This deliberately overrides the skill's "when in doubt, use pragmatic mode" rule, because I asked for ASD-STE100 explicitly when I started this command. Use pragmatic mode only when I give `--pragmatic`.
4. **Run the rewrite in this session.** Load the `ste100-rewrite` skill and do its procedure here, with direct MCP tool calls. Do not delegate to the `ste100-rewrite` subagent: it is read-only and cannot write back. If the skill is not available, tell me and stop.
5. **With review input**, follow the skill's review-input procedure. The review is evidence, not authority: re-check each finding against the current text and the MCP data before you act on it. Give a disposition table with one row for each finding ID: fixed, kept-with-reason, not reproducible, or deferred to human. Then give the usual rewrite output and self-check.
6. **Give the result.**
   - Inline text: show the skill's output in chat. Do not write a file.
   - File target: show the skill's output and a unified diff of the file. Then ask me if you can write the change to the file. Write the file only after I confirm. If I do not confirm, do not change the file.

After the result, tell me that I can run `/ste100-review` on the rewritten text to check it.
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `skill` (completed):

````json
{"id": "ste100-rewrite"}
````

output:

````text
<skill_content name="ste100-rewrite">
# Skill: ste100-rewrite

# ASD-STE100 Simplified Technical English — Rewriting Guide

Write technical text with the rules of ASD-STE100. This is the controlled
language that aerospace and defense manufacturers use for maintenance
documentation so that a tired reader who is not a native English speaker will
not misread an instruction. The rules remove typical AI-writing signals as
a side effect: long sentences, synonym rotation, hedges, filler clauses, and
de
[... output trimmed: 41982 more characters, 762 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
I've parsed the input:

- **Target:** Inline text — `You should check the valve before you start the pump; the pump may be damaged if the valve is utilized incorrectly.`
- **Flags:** None (no `--pragmatic`, no review input).
- **Mode:** Strict (default, per your instruction 3).

The `ste100-rewrite` skill is loaded. I'll run its procedure in this session with direct MCP calls. First, locating the ASD-STE100 MCP tools:
````

tool call `execute` (completed):

````json
{"code": "const res = await search({ namespace: \"asdste100\", limit: 50 });\nreturn res;"}
````

output:

````text
{"items":[{"path":"tools.asdste100.rules_by_category","description":"\nSearch for rules in the ruleset by exact category name (case-insensitive).\n\nUse `rules_toc` first if you do not know the exact category names.\n\nParameters\n----------\ncategory:\n    The category name to search for, e.g. ``\"Technical nouns\"``.\n\nReturns\n-------\nlist[Rule]\n    A (possibly empty) list of matching rules.\n","signature":"tools.asdste100.rules_by_category({\n  /** The exact category name to search for, e
[... output trimmed: 27764 more characters, 1 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
The tool has been identified. Next, I'll execute Phase 1 (loading the rule cache) and Phase 2b (vocabulary scan) in parallel. Since the input is short (under 100 words), I'll look up all candidate words in base form:
````

tool call `execute` (completed):

````json
{"code": "const [rulesRes, wordRes] = await Promise.all([\n  tools.asdste100.rules_overview({ type_: \"rule\", brief: false }),\n  tools.asdste100.word_find_many({\n    terms: [\"you\", \"should\", \"check\", \"valve\", \"before\", \"start\", \"pump\",\n            \"may\", \"be\", \"damage\", \"if\", \"utilize\", \"incorrect\",\n            \"examine\", \"make sure\", \"measure\"]\n  })\n]);\n\nconst ruleMap = rulesRes.result.map(r => ({\n  id: r.id_, name: r.name, section: r.section, summary: r.summary\n}));\n\nconst vocab = wordRes.result.map(e => ({\n  term: e.term,\n  entries: (e.results || []).map(w => ({\n    name: w.name,\n    status: w.status,\n    type: w.type_,\n    source: w.sour
[... input trimmed: 203 more characters, 1 lines total ...]
````

output:

````text
{"ruleCount":53,"ruleMap":[{"id":"R1.1","name":"Use words that are:  \n - Approved in the dictionary  \n - Technical nouns  \n - Technical verbs.","section":"Words","summary":"Simplified Technical English (STE) has a controlled dictionary (part 2) that gives the words most frequently used in technical writing. You can also use words that are not in the dictionary if you can include them in the specified categories of technical nouns and technical verbs."},{"id":"R1.2","name":"Use approved words 
[... output trimmed: 24014 more characters, 1 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
I loaded the rule cache (53 rules) and ran the initial vocabulary scan. Findings so far:

- `should` — **rejected** (alternatives: MUST, IF)
- `check` (verb) — **rejected** (alternatives: MAKE SURE, MEASURE, EXAMINE; the noun CHECK is approved)
- `may` — **rejected** (alternatives: CAN, POSSIBLY)
- `utilize` — **rejected** (alternative: USE)
- `damage` (verb) — **rejected** (the noun DAMAGE is approved; STE pattern: "cause damage to")
- `valve` — no dictionary entry (checking via fuzzy search; probably a technical noun under R1.5)
- `you`, `before`, `start`, `pump` (technical noun), `be`, `if`, `incorrect` (adjective) — approved

Follow-up searches for the remaining candidates (`incorrectly` as an adverb, `cause`, `use`, and alternatives for reconstruction):
````

tool call `execute` (completed):

````json
{"code": "const [w, fuzzyValve] = await Promise.all([\n  tools.asdste100.word_find_many({\n    terms: [\"incorrectly\", \"correctly\", \"cause\", \"use\", \"wrong\", \"way\", \"manner\"]\n  }),\n  tools.asdste100.word_fuzzy({ term: \"valve\" })\n]);\n\nreturn {\n  vocab: w.result.map(e => ({\n    term: e.term,\n    entries: (e.results || []).map(x => ({\n      name: x.name, status: x.status, type: x.type_, source: x.source,\n      alternatives: (x.alternatives || []).map(a => ({ name: a.name, status: a.status, type: a.type_ })),\n      meanings: (x.meanings || []).map(m => m.value).slice(0, 3)\n    }))\n  })),\n  valveFuzzy: fuzzyValve.result.map(x => ({ name: x.name, status: x.status, type:
[... input trimmed: 36 more characters, 1 lines total ...]
````

output:

````text
{"vocab":[{"term":"incorrectly","entries":[{"name":"INCORRECTLY","status":"approved","type":"adv","source":"STE100:9","alternatives":[],"meanings":["In an incorrect manner"]}]},{"term":"correctly","entries":[{"name":"CORRECTLY","status":"approved","type":"adv","source":"STE100:9","alternatives":[],"meanings":["In a correct manner"]}]},{"term":"cause","entries":[{"name":"CAUSE","status":"approved","type":"n","source":"STE100:9","alternatives":[],"meanings":["Something that brings about a result"]
[... output trimmed: 1236 more characters, 1 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
All vocabulary lookups are complete. The analysis is finished; here is the strict-mode result.

**Input analysis summary:**
- Mixed passage, treated per-passage: the first clause is an instruction (procedural, 20-word limit), the second explains a consequence (descriptive, 25-word limit).
- The semicolon joins them; R8.1 requires two sentences.
- `valve` has no dictionary entry (fuzzy returned nothing relevant); it is justified as a technical noun under R1.5 (a component in the fluid-control subject field). `pump` has an approved technical-noun entry.

```
========== ASD-STE100 Compliance Report ==========

Text Type Detected: mixed — procedural instruction + descriptive consequence
                    (processed passage by passage)
Mode: strict

Rewritten Text:
Examine the valve before you start the pump. If you use the valve
incorrectly, you can cause damage to the pump.

Changes Made:
- "You should check" → "Examine"
  ("should" rejected → imperative per R5.3; "check" as a verb rejected
  → EXAMINE, "to look carefully at", per R1.1)
- ";" → "." (sentence split)                                    (R8.1)
- "the pump may be damaged" → "you can cause damage to the pump"
  ("may" rejected → CAN; verb "damage" rejected → noun DAMAGE with
  approved verb CAUSE; passive → active, agent is the operator)
  (R1.1, R3.6)
- "if the valve is utilized incorrectly" →
  "If you use the valve incorrectly"
  ("utilize" rejected → USE; passive → active; condition placed first,
  matching the dictionary's CAN example pattern; full-sentence
  restructuring per R9.1)                                      (R1.1, R3.6)

Violations Found:
- R1.1 — 5 rejected-word violations: "should", "check" (verb use),
  "may", "utilized", "damaged" (base verb "damage").
- R3.6 — 2 passive constructions with a known agent:
  "may be damaged", "is utilized".
- R5.3 — 1 instruction not in imperative form: "You should check...".
- R8.1 — 1 semicolon; replaced with two sentences.

General Recommendations Applied:
- None. (GR-3 considered: "you" is the explicit, approved agent in both
  rewritten clauses; no ambiguous pronouns remain.)

Unresolved Issues:
- None. Note: "valve" has no dictionary entry; word_fuzzy() returned no
  relevant suggestion. It is permitted as a technical noun (R1.5).

Metrics: 2 sentences analyzed; 2 fully compliant after rewrite; score 100%.
```

**Self-check (mandatory, all passed):**
1. Word count — longest sentences: 8 words (procedural, limit 20) and 13 words (descriptive, limit 25).
2. Banned patterns — no contractions, no present perfect, no `should`, no `-ing` verb forms, no semicolons.
3. Condition-first — the single `if` clause starts its sentence, before the main clause.
4. Synonym rotation — one verb for the inspection concept (`EXAMINE`); `valve` and `pump` used consistently; no rotation.

The target was inline text, so no file was written. You can run `/ste100-review` on the rewritten text to check it.
````

_(session idle: outcome `succeeded`)_

## Step 4 — `/ste100-rewrite --pragmatic` with inline text

Command text: `--pragmatic ` followed by the same inline text as step 3.

**[user]**

````text
Rewrite text to ASD-STE100 Issue 9 with the `ste100-rewrite` skill. My input: --pragmatic You should check the valve before you start the pump; the pump may be damaged if the valve is utilized incorrectly.

Follow these steps in order:

1. **Parse my input.** It contains the target and optional flags:
   - The target is inline text, or one file path. A token that is the path of a readable file is the file target; all other input is inline text. If there is no target, ask me for the text or the file path, and stop until I reply.
   - `--pragmatic` selects pragmatic mode.
   - `--review-input <path>` gives a review of the target as input: a `ste100-review` report or a free-form review from another agent. If I point to a review earlier in this conversation, use that review in the same way.
2. **Check the flags.** If I give `--pragmatic` together with a review (`--review-input`, or a review from this conversation), stop with an error. Tell me why: review input needs strict mode, because each finding must be re-checked with the MCP vocabulary and rule data and cited with rule IDs. Do not choose a mode for me. If the review file cannot be read, tell me and stop.
3. **Select the mode.** Strict mode is the default. This deliberately overrides the skill's "when in doubt, use pragmatic mode" rule, because I asked for ASD-STE100 explicitly when I started this command. Use pragmatic mode only when I give `--pragmatic`.
4. **Run the rewrite in this session.** Load the `ste100-rewrite` skill and do its procedure here, with direct MCP tool calls. Do not delegate to the `ste100-rewrite` subagent: it is read-only and cannot write back. If the skill is not available, tell me and stop.
5. **With review input**, follow the skill's review-input procedure. The review is evidence, not authority: re-check each finding against the current text and the MCP data before you act on it. Give a disposition table with one row for each finding ID: fixed, kept-with-reason, not reproducible, or deferred to human. Then give the usual rewrite output and self-check.
6. **Give the result.**
   - Inline text: show the skill's output in chat. Do not write a file.
   - File target: show the skill's output and a unified diff of the file. Then ask me if you can write the change to the file. Write the file only after I confirm. If I do not confirm, do not change the file.

After the result, tell me that I can run `/ste100-review` on the rewritten text to check it.
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `skill` (completed):

````json
{"id": "ste100-rewrite"}
````

output:

````text
<skill_content name="ste100-rewrite">
# Skill: ste100-rewrite

# ASD-STE100 Simplified Technical English — Rewriting Guide

Write technical text with the rules of ASD-STE100. This is the controlled
language that aerospace and defense manufacturers use for maintenance
documentation so that a tired reader who is not a native English speaker will
not misread an instruction. The rules remove typical AI-writing signals as
a side effect: long sentences, synonym rotation, hedges, filler clauses, and
de
[... output trimmed: 41982 more characters, 762 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
========== ASD-STE100 Rewrite (Pragmatic) ==========

**Mode:** pragmatic (selected with `--pragmatic`; no review input was given, so no conflict)

**Text Type Detected:** procedural (safety instruction — it warns of a damage risk)

**Rewritten Text:**

> CAUTION: Examine the valve before you start the pump. If you use the valve in the wrong way, you can damage the pump.

**Changes Summary:**
- Split the one semicolon-joined sentence into two sentences. Semicolons are not permitted.
- Added the `CAUTION` label: the text warns of equipment damage, so it is a damage-risk safety instruction. The format is command first, risk second.
- "You should check" → imperative "Examine". Procedures use the imperative form, and the verb *check* is not approved; *examine* is the approved verb for inspecting something.
- "the pump may be damaged" → "you can damage the pump". The approved modal is *can*, and the passive construction was converted to active voice.
- "if the valve is utilized incorrectly" → "If you use the valve in the wrong way". *Utilize* is rejected (use *use*); the passive became active; the condition was moved to the start of the sentence.
- Sentence lengths after the rewrite: 8 words and 14 words, both within the 20-word procedural limit.

**Self-check passed:** no contractions, no present perfect, no *should*/*may*, no semicolons, no passive forms, the only *if* condition opens its sentence, and terminology is consistent (one word each for valve, pump, use, examine).

Note: pragmatic mode applies structural rules without live vocabulary lookups, so the word choices above are not MCP-verified against the Issue 9 dictionary.

You can run `/ste100-review` on the rewritten text to check it against the live vocabulary and rule data.
````

_(session idle: outcome `succeeded`)_

## Step 5 — `/ste100-rewrite --pragmatic --review-input` (error)

Command text: `--pragmatic --review-input sample.ste100-review.md sample.md` (the report saved in
the review walkthrough).

**[user]**

````text
Rewrite text to ASD-STE100 Issue 9 with the `ste100-rewrite` skill. My input: --pragmatic --review-input sample.ste100-review.md sample.md

Follow these steps in order:

1. **Parse my input.** It contains the target and optional flags:
   - The target is inline text, or one file path. A token that is the path of a readable file is the file target; all other input is inline text. If there is no target, ask me for the text or the file path, and stop until I reply.
   - `--pragmatic` selects pragmatic mode.
   - `--review-input <path>` gives a review of the target as input: a `ste100-review` report or a free-form review from another agent. If I point to a review earlier in this conversation, use that review in the same way.
2. **Check the flags.** If I give `--pragmatic` together with a review (`--review-input`, or a review from this conversation), stop with an error. Tell me why: review input needs strict mode, because each finding must be re-checked with the MCP vocabulary and rule data and cited with rule IDs. Do not choose a mode for me. If the review file cannot be read, tell me and stop.
3. **Select the mode.** Strict mode is the default. This deliberately overrides the skill's "when in doubt, use pragmatic mode" rule, because I asked for ASD-STE100 explicitly when I started this command. Use pragmatic mode only when I give `--pragmatic`.
4. **Run the rewrite in this session.** Load the `ste100-rewrite` skill and do its procedure here, with direct MCP tool calls. Do not delegate to the `ste100-rewrite` subagent: it is read-only and cannot write back. If the skill is not available, tell me and stop.
5. **With review input**, follow the skill's review-input procedure. The review is evidence, not authority: re-check each finding against the current text and the MCP data before you act on it. Give a disposition table with one row for each finding ID: fixed, kept-with-reason, not reproducible, or deferred to human. Then give the usual rewrite output and self-check.
6. **Give the result.**
   - Inline text: show the skill's output in chat. Do not write a file.
   - File target: show the skill's output and a unified diff of the file. Then ask me if you can write the change to the file. Write the file only after I confirm. If I do not confirm, do not change the file.

After the result, tell me that I can run `/ste100-review` on the rewritten text to check it.
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `shell` (completed):

````json
{"command": "ls -la /tmp/ste100-wt.IRXq0D/proj && ls -la /tmp/ste100-wt.IRXq0D/proj/sample.md /tmp/ste100-wt.IRXq0D/proj/sample.ste100-review.md 2>&1"}
````

output:

````text
total 40
drwxrwxr-x 3 user user   140 Dec 30 00:03 .
drwx------ 5 user user   360 Dec 30 00:03 ..
drwxrwxr-x 5 user user   100 Dec 29 23:50 .opencode
-rw-rw-r-- 1 user user   661 Dec 29 23:50 opencode.json
-rw-rw-r-- 1 user user   546 Dec 30 00:03 rewrite-target.md
-rw-rw-r-- 1 user user   546 Dec 29 23:50 sample.md
-rw-rw-r-- 1 user user 27949 Dec 30 00:02 sample.ste100-review.md
-rw-rw-r-- 1 user user   546 Dec 29 23:50 /tmp/ste100-wt.IRXq0D/proj/sample.md
-rw-rw-r-- 1 user user 27949 Dec 30 0
[... output trimmed: 56 more characters, 11 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
Stopped with an error: `--pragmatic` and `--review-input` cannot be combined.

**Parsing result** (for reference):
- Target: `sample.md` — a readable file exists at this path, so it is the file target.
- Review input: `sample.ste100-review.md` — the file exists and is readable (27,949 bytes).
- Flags: `--pragmatic` and `--review-input sample.ste100-review.md`.

**Why this stops:** Review input requires strict mode. In strict mode, each finding from the review must be re-checked against the live MCP vocabulary and rule data and cited with rule IDs before it is acted on. Pragmatic mode does not perform this per-finding verification, so it cannot be used with a review. You gave both flags together, and I am not choosing a mode for you.

**Valid options — pick one and re-run:**
1. Keep the review, drop pragmatic: `--review-input sample.ste100-review.md sample.md` (strict mode, the default).
2. Keep pragmatic, drop the review: `--pragmatic sample.md`.

No files were changed.
````

_(session idle: outcome `succeeded`)_

## Step 6 — `/ste100-rewrite` with a file path, diff, and confirmed write-back

Command text: `rewrite-target.md` (a copy of `sample.md` inside the temporary project). The
last `[user]` turn is the confirmation, sent as `session.prompt` to the same session
(2026-12-30 00:07:37).

```console
$ md5sum /tmp/ste100-wt.IRXq0D/proj/rewrite-target.md /tmp/ste100-wt.IRXq0D/proj/sample.md   # after the diff, before the confirmation
444a6419b9f5a927b11251c5fbfb37db  /tmp/ste100-wt.IRXq0D/proj/rewrite-target.md
444a6419b9f5a927b11251c5fbfb37db  /tmp/ste100-wt.IRXq0D/proj/sample.md
```

**[user]**

````text
Rewrite text to ASD-STE100 Issue 9 with the `ste100-rewrite` skill. My input: rewrite-target.md

Follow these steps in order:

1. **Parse my input.** It contains the target and optional flags:
   - The target is inline text, or one file path. A token that is the path of a readable file is the file target; all other input is inline text. If there is no target, ask me for the text or the file path, and stop until I reply.
   - `--pragmatic` selects pragmatic mode.
   - `--review-input <path>` gives a review of the target as input: a `ste100-review` report or a free-form review from another agent. If I point to a review earlier in this conversation, use that review in the same way.
2. **Check the flags.** If I give `--pragmatic` together with a review (`--review-input`, or a review from this conversation), stop with an error. Tell me why: review input needs strict mode, because each finding must be re-checked with the MCP vocabulary and rule data and cited with rule IDs. Do not choose a mode for me. If the review file cannot be read, tell me and stop.
3. **Select the mode.** Strict mode is the default. This deliberately overrides the skill's "when in doubt, use pragmatic mode" rule, because I asked for ASD-STE100 explicitly when I started this command. Use pragmatic mode only when I give `--pragmatic`.
4. **Run the rewrite in this session.** Load the `ste100-rewrite` skill and do its procedure here, with direct MCP tool calls. Do not delegate to the `ste100-rewrite` subagent: it is read-only and cannot write back. If the skill is not available, tell me and stop.
5. **With review input**, follow the skill's review-input procedure. The review is evidence, not authority: re-check each finding against the current text and the MCP data before you act on it. Give a disposition table with one row for each finding ID: fixed, kept-with-reason, not reproducible, or deferred to human. Then give the usual rewrite output and self-check.
6. **Give the result.**
   - Inline text: show the skill's output in chat. Do not write a file.
   - File target: show the skill's output and a unified diff of the file. Then ask me if you can write the change to the file. Write the file only after I confirm. If I do not confirm, do not change the file.

After the result, tell me that I can run `/ste100-review` on the rewritten text to check it.
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `read` (completed):

````json
{"path": "/tmp/ste100-wt.IRXq0D/proj/rewrite-target.md"}
````

output:

````text
Read file /tmp/ste100-wt.IRXq0D/proj/rewrite-target.md, lines 1-15
1: # Webhook service
2: 
3: ## Description
4: 
5: The webhook service removes old entries from the queue every hour. The configuration file is read by the server at startup; it contains the webhook address and the retry limit.
6: 
7: ## Procedure
8: 
9: 1. Approach the server rack and make sure that the power cable is connected.
10: 2. Test the webhook with the command below.
11: 3. If the webhook does not send a message within t
[... output trimmed: 163 more characters, 16 lines total ...]
````

tool call `skill` (completed):

````json
{"id": "ste100-rewrite"}
````

output:

````text
<skill_content name="ste100-rewrite">
# Skill: ste100-rewrite

# ASD-STE100 Simplified Technical English — Rewriting Guide

Write technical text with the rules of ASD-STE100. This is the controlled
language that aerospace and defense manufacturers use for maintenance
documentation so that a tired reader who is not a native English speaker will
not misread an instruction. The rules remove typical AI-writing signals as
a side effect: long sentences, synonym rotation, hedges, filler clauses, and
de
[... output trimmed: 41982 more characters, 762 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
The input parses as follows: target = `rewrite-target.md` (readable file), no flags. Therefore, strict mode applies (default, no review input). The file contains a description section (descriptive text) and a procedure section (procedural text), with one CLI command block that cannot be modified.

Next, I will load the MCP tool signatures and verify the exact file contents.
````

tool call `execute` (completed):

````json
{"code": "const r = await search({ namespace: \"asdste100\", limit: 30 });\nreturn r;"}
````

output:

````text
{"items":[{"path":"tools.asdste100.rules_by_category","description":"\nSearch for rules in the ruleset by exact category name (case-insensitive).\n\nUse `rules_toc` first if you do not know the exact category names.\n\nParameters\n----------\ncategory:\n    The category name to search for, e.g. ``\"Technical nouns\"``.\n\nReturns\n-------\nlist[Rule]\n    A (possibly empty) list of matching rules.\n","signature":"tools.asdste100.rules_by_category({\n  /** The exact category name to search for, e
[... output trimmed: 27764 more characters, 1 lines total ...]
````

tool call `shell` (completed):

````json
{"command": "cat -n rewrite-target.md && wc -l rewrite-target.md && tail -c 20 rewrite-target.md | od -c | tail -5", "workdir": "/tmp/ste100-wt.IRXq0D/proj"}
````

output:

````text
     1	# Webhook service
     2	
     3	## Description
     4	
     5	The webhook service removes old entries from the queue every hour. The configuration file is read by the server at startup; it contains the webhook address and the retry limit.
     6	
     7	## Procedure
     8	
     9	1. Approach the server rack and make sure that the power cable is connected.
    10	2. Test the webhook with the command below.
    11	3. If the webhook does not send a message within ten seconds after you push
[... output trimmed: 276 more characters, 20 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
I checked the file: 15 lines, ending with the closing code fence. The MCP tool signatures have been loaded. Next, I'll run Phase 1 (rule set) and Phase 2b (full vocabulary scan — since the input is under 100 words, I'll search all candidate base forms and phrases).
````

tool call `execute` (completed):

````json
{"code": "const batch1 = [\"make sure\",\"power cable\",\"test button\",\"queue file\",\"configuration file\",\"server rack\",\"retry limit\",\"webhook address\",\"webhook\",\"service\",\"description\",\"procedure\",\"remove\",\"old\",\"entry\",\"queue\",\"every\",\"hour\",\"configuration\",\"file\",\"read\",\"server\",\"startup\",\"contain\",\"address\"];\nconst batch2 = [\"limit\",\"approach\",\"rack\",\"connect\",\"test\",\"command\",\"below\",\"send\",\"message\",\"within\",\"second\",\"after\",\"push\",\"button\",\"panel\",\"delete\",\"start\",\"again\",\"do\",\"not\",\"ten\"];\nconst batch3 = [\"the\",\"a\",\"an\",\"and\",\"of\",\"from\",\"on\",\"with\",\"at\",\"it\",\"this\",\"that\",
[... input trimmed: 1705 more characters, 1 lines total ...]
````

output:

````text
{"rules":[{"id":"R1.1","name":"Use words that are:  \n - Approved in the dictionary  \n - Technical nouns  \n - Technical verbs.","summary":"Simplified Technical English (STE) has a controlled dictionary (part 2) that gives the words most frequently used in technical writing. You can also use words that are not in the dictionary if you can include them in the specified categories of technical nouns and technical verbs."},{"id":"R1.2","name":"Use approved words from the dictionary only as the spe
[... output trimmed: 39491 more characters, 1 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
I need to investigate this further. Let me confirm the details.

The rule set (53 rules) and vocabulary scan are complete. Most of the words have been confirmed (approved, or justified as technical nouns — `webhook`, `server`, `rack`, `queue`, `command`, `message`, `button`, `panel`, `power cable`, `configuration file`, `hour`, `second`, `ten`), and I've also found several clear violations: `old` (rejected adjective), `every` (rejected adjective), `approach` (rejected verb), `test` (verb use, but the noun is approved), `below` (rejected adverb), `within` (rejected preposition), plus structural issues (semicolon, passive voice where the agent is known, overly long step 3, multiple instructions in one sentence).

Before finalizing, I need to resolve the 4 words that have no dictionary entries and whose use as technical nouns is not obvious: `startup`, `address`, `retry`, `service`.
````

tool call `execute` (completed):

````json
{"code": "const terms = [\"startup\", \"address\", \"retry\", \"service\"];\nconst results = await Promise.allSettled(terms.map(t => tools.asdste100[\"word_fuzzy\"]({term: t})));\nreturn JSON.stringify(terms.map((t, i) => ({\n  term: t,\n  status: results[i].status,\n  suggestions: results[i].status === \"fulfilled\"\n    ? (results[i].value.result || []).map(r => ({name: r.name, status: r.status, type_: r.type_, source: r.source, meanings: (r.meanings || []).map(m => m.value)}))\n    : String(results[i].reason),\n})));"}
````

output:

````text
[{"term":"startup","status":"fulfilled","suggestions":[{"name":"restart","status":"rejected","type_":"v","source":"STE100:9","meanings":[]},{"name":"state","status":"rejected","type_":"n","source":"STE100:9","meanings":[]},{"name":"state","status":"rejected","type_":"v","source":"STE100:9","meanings":[]},{"name":"statute","status":"approved","type_":"TN","source":"STE100:9","meanings":[]},{"name":"strap","status":"rejected","type_":"v","source":"STE100:9","meanings":["ATTACH (v) (WITH STRAPS [TN
[... output trimmed: 1527 more characters, 1 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
Fuzzy search found no applicable approved candidates for `startup`, `address`, `retry`, and `service` (only rejected or unrelated entries). These will be retained as technical nouns (R1.5/R1.8) and flagged for human confirmation.

Draft is finalized. Currently creating the proposed file (not overwriting the target), generating a unified diff, and running a self-check for prohibited patterns.
````

tool call `write` (completed):

````json
{"path": "/tmp/opencode/ste100-rewrite-proposal.md", "content": "# Webhook service\n\n## Description\n\nThe webhook service removes expired entries from the queue at intervals of one hour.\n\nThe server reads the configuration file at startup. The configuration file contains the webhook address and the retry limit.\n\n## Procedure\n\n1. Go near the server rack.\n2. Make sure that the power cable is connected.\n3. Do a test of the webhook with this command.\n4. Push the test button on the panel.\n5. If the webhook does not send a message in ten seconds:\n   a. Delete the queue file.\n   b. Start the service again.\n\n```\nsudo systemctl restart webhookd\n```\n"}
````

output:

````text
Created file successfully: /tmp/opencode/ste100-rewrite-proposal.md
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `shell` (completed):

````json
{"command": "diff -u --label a/rewrite-target.md --label b/rewrite-target.md rewrite-target.md /tmp/opencode/ste100-rewrite-proposal.md; echo \"--- exit: $? ---\"; echo \"== banned pattern scan ==\"; grep -nE \"'ll|'re|'s |has been|have been|should|;\" /tmp/opencode/ste100-rewrite-proposal.md && echo \"HITS FOUND\" || echo \"clean: no contractions, perfect forms, should, or semicolons\"; echo \"== longest sentences (word counts, R8.6: 'ten seconds' counts as 1) ==\"; grep -vE '^#|^```|^sudo' /tmp/opencode/ste100-rewrite-proposal.md | grep -v '^\\s*$' | awk '{gsub(/ten seconds/,\"TENSEC\"); n=split($0,a,\" \"); print n\": \"$0}' | sort -rn | head -3", "workdir": "/tmp/ste100-wt.IRXq0D/proj"}
````

output:

````text
--- a/rewrite-target.md
+++ b/rewrite-target.md
@@ -2,13 +2,19 @@
 
 ## Description
 
-The webhook service removes old entries from the queue every hour. The configuration file is read by the server at startup; it contains the webhook address and the retry limit.
+The webhook service removes expired entries from the queue at intervals of one hour.
+
+The server reads the configuration file at startup. The configuration file contains the webhook address and the retry limit.
 
 ## Procedure
 
-1. 
[... output trimmed: 1052 more characters, 34 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
Self-check passed: no contractions, no perfect forms, no `should`, no semicolons. Longest sentences: 14 words (descriptive, limit 25) and 11 words (procedural, limit 20) — the 19-word line count was two separate sentences on one line (8 + 11). The only `if` condition opens its step. Synonym rotations checked: one term per concept (`configuration file`, `webhook`, `queue`, `service`; `remove` for entries and `delete` for the file are distinct approved actions).

========== ASD-STE100 Compliance Report ==========

**Text Type Detected:** mixed — Description (descriptive), Procedure (procedural), processed passage by passage
**Mode:** strict

**Rewritten Text:**

```markdown
# Webhook service

## Description

The webhook service removes expired entries from the queue at intervals of one hour.

The server reads the configuration file at startup. The configuration file contains the webhook address and the retry limit.

## Procedure

1. Go near the server rack.
2. Make sure that the power cable is connected.
3. Do a test of the webhook with this command.
4. Push the test button on the panel.
5. If the webhook does not send a message in ten seconds:
   a. Delete the queue file.
   b. Start the service again.

```
sudo systemctl restart webhookd
```
```

The code block is untouched (untouchable, R1.5/R8.6) and stays in its original position.

**Changes Made:**

| Original | STE100 alternative | Rule |
|---|---|---|
| removes **old** entries | removes **expired** entries | R1.1 (`old` is a rejected adjective; `EXPIRED` is the approved alternative closest to time-based aging) |
| **every** hour | **at intervals of one hour** | R1.1 (`every` is a rejected adjective; the dictionary sanctions `AT INTERVALS OF ...` for frequency) |
| The configuration file **is read by the server** at startup | **The server reads** the configuration file at startup | R3.6 (passive only when the agent is unknown; the agent here is the server) |
| ...at startup**;** it contains... | ...at startup**.** The configuration file contains... | R8.1 (semicolon banned; two sentences) |
| **it** contains | **The configuration file** contains | GR-3 (recommendation: `it` had two possible antecedents after the split) |
| **Approach** the server rack | **Go near** the server rack | R1.1 (`approach` is a rejected verb; `GO NEAR` is the approved alternative; the approved technical-verb entry for `approach` is the aviation sense and does not fit) |
| Step 1 (two instructions in one sentence) | Steps 1 and 2 | R5.2 |
| **Test** the webhook | **Do a test of** the webhook | R1.2 (`test` is approved only as a noun; dictionary pattern: "DO A FUNCTIONAL TEST OF THE SOFTWARE") |
| with the command **below** | with **this command** | R1.1 (`below` is a rejected adverb; alternatives are `these`/`that follow`; `this` + noun per GR-4) |
| Step 3 (29 words, three instructions) | Steps 4, 5 with lettered sub-steps | R5.1 (20-word limit), R5.2 (one instruction per sentence; sequence shown with letters), R8.4 (list colon) |
| **within** ten seconds | **in** ten seconds | R1.1 (`within` is a rejected preposition; `in` is the approved alternative) |
| One description paragraph, two topics | Two paragraphs | R6.5 (one topic per paragraph) |

**Violations Found:**

- R1.1 — 5 replacements: `old`, `every`, `approach`, `below`, `within`
- R1.2 — 1: `test` used as a verb
- R3.6 — 1: passive with known agent converted to active
- R5.1 — 1: 29-word procedural sentence split
- R5.2 — 2: multi-instruction sentences split (original steps 1 and 3)
- R6.5 — 1: mixed-topic paragraph divided
- R8.1 — 1: semicolon replaced by two sentences

**Verified compliant, no change needed:** `is connected` (past participle as adjective showing condition, R3.3 — not passive); condition-first order in step 5 (R5.4); `delete the queue file` kept (R1.12: `delete` is an approved IT technical verb; the rejected dictionary verb entry does not override the technical-verb category for this computing use); `make sure that` (GR-1); articles throughout (R4.5); all multi-word nouns ≤ 3 words (R2.1).

**General Recommendations Applied:** GR-1 (`that` after `make sure`), GR-2 (`with this command` = means/instrument), GR-3 (ambiguous `it` replaced), GR-4 (`this command`).

**Unresolved Issues (deferred to human):**

- `startup`, `address` (in "webhook address"), `retry` (in "retry limit"), `service` — no dictionary entries; `word_fuzzy()` returned no approved candidates. Kept as technical nouns of the computing field (R1.5/R1.8). Confirm these, or supply project-approved terms.
- `old` → `expired`: of the three approved alternatives (`REMAINING`, `USED`, `EXPIRED`), `EXPIRED` was selected as closest to the time-based meaning. Confirm this matches intent.

**Metrics:** 5 original sentences analyzed; 10 sentences in the rewrite, all within limits — 100% compliant (headings and code block excluded).

**Unified diff:**

```diff
--- a/rewrite-target.md
+++ b/rewrite-target.md
@@ -2,13 +2,19 @@
 
 ## Description
 
-The webhook service removes old entries from the queue every hour. The configuration file is read by the server at startup; it contains the webhook address and the retry limit.
+The webhook service removes expired entries from the queue at intervals of one hour.
+
+The server reads the configuration file at startup. The configuration file contains the webhook address and the retry limit.
 
 ## Procedure
 
-1. Approach the server rack and make sure that the power cable is connected.
-2. Test the webhook with the command below.
-3. If the webhook does not send a message within ten seconds after you push the test button on the panel, delete the queue file and start the service again.
+1. Go near the server rack.
+2. Make sure that the power cable is connected.
+3. Do a test of the webhook with this command.
+4. Push the test button on the panel.
+5. If the webhook does not send a message in ten seconds:
+   a. Delete the queue file.
+   b. Start the service again.
 
 ```
 sudo systemctl restart webhookd
```

The file has **not** been modified. May I write this change to `rewrite-target.md`?

After the rewrite is in place, you can run `/ste100-review` on the rewritten text to check it.
````

_(session idle: outcome `succeeded`)_

**[user]**

````text
Yes. Write the change to rewrite-target.md.
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `write` (completed):

````json
{"path": "/tmp/ste100-wt.IRXq0D/proj/rewrite-target.md", "content": "# Webhook service\n\n## Description\n\nThe webhook service removes expired entries from the queue at intervals of one hour.\n\nThe server reads the configuration file at startup. The configuration file contains the webhook address and the retry limit.\n\n## Procedure\n\n1. Go near the server rack.\n2. Make sure that the power cable is connected.\n3. Do a test of the webhook with this command.\n4. Push the test button on the panel.\n5. If the webhook does not send a message in ten seconds:\n   a. Delete the queue file.\n   b. Start the service again.\n\n```\nsudo systemctl restart webhookd\n```\n"}
````

output:

````text
Wrote file successfully: rewrite-target.md
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `shell` (completed):

````json
{"command": "diff -q /tmp/opencode/ste100-rewrite-proposal.md rewrite-target.md && echo \"MATCH: file identical to approved proposal\" && cat rewrite-target.md", "workdir": "/tmp/ste100-wt.IRXq0D/proj"}
````

output:

````text
MATCH: file identical to approved proposal
# Webhook service

## Description

The webhook service removes expired entries from the queue at intervals of one hour.

The server reads the configuration file at startup. The configuration file contains the webhook address and the retry limit.

## Procedure

1. Go near the server rack.
2. Make sure that the power cable is connected.
3. Do a test of the webhook with this command.
4. Push the test button on the panel.
5. If the webhook does not send a m
[... output trimmed: 124 more characters, 23 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
Written and verified: `rewrite-target.md` now contains the ASD-STE100 rewrite, byte-identical to the approved proposal. The code block is unchanged, and no other files were modified.

You can run `/ste100-review` on the rewritten text to check it. Note the two items deferred to human judgment in the report: the technical-noun choices (`startup`, `webhook address`, `retry limit`, `service`) and the `old` → `expired` substitution.
````

_(session idle: outcome `succeeded`)_

After the confirmation turn, `diff sample.md rewrite-target.md` showed exactly the hunks of the
diff that the session showed before the confirmation.

## Deviations and observations (honest notes)

1. **`opencode run` (2.6.7) sends `/command args` as literal text** (step 0). For scripted
   command walkthroughs, use `session.command` (API) or the TUI. This is an OpenCode behavior,
   not a harness defect.
2. **Delegation tool name.** The command body names the "task tool (`subagent_type:
   "ste100-review"`)". OpenCode 2.6.7 exposes a `subagent` tool (`agent`, `description`,
   `prompt`) that runs the child session in the background and wakes the parent with a
   `<background-result kind="subagent">` message. The model mapped the instruction to this tool
   in both runs. A later wording change ("the task or subagent tool") can make this explicit;
   no change was made in this phase.
3. **Scratch files outside the project.** For the diffs, the main session wrote proposal files
   to `/tmp/opencode/` (`ste100-rewrite-proposal.md` in step 6; `review-target.ste-candidate.md`
   and `freeform-target.ste100.md` in the review-input walkthrough) — a directory that the user's
   global permission rules allow. The target files were not changed before confirmation. The
   command text says "Write the file only after I confirm" about the target file; it does not
   address scratch files. These three scratch files were deleted after the runs.
4. **Confirmation styles differ.** Step 6 asked in chat text; one review-input run used
   OpenCode's interactive `question` tool, which an API-driven run cannot answer (see
   `review-input-walkthrough.md`). Both asked before any write.
5. **Skill fallback loaded both skills.** In step 2 (and in step 0) the main session loaded
   the `ste100-rewrite` skill too, because the `ste100-review` skill says to reuse sections of
   it. This is expected.
6. **The main session used `shell`** (agent `build`) to check file existence and trailing
   newlines; the commands do not restrict this.
