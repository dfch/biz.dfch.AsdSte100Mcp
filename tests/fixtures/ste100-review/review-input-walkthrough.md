# Review-input walkthrough — `/ste100-rewrite --review-input` (fixture transcript)

Fixture record for ACC-009 (REQ-011) of `.specmgr/feat/feat-26-ste100-reviewer/README.md`
(Task 150.115). Real OpenCode runs that feed reviews into `/ste100-rewrite`. Environment, active
harness files, server configuration, and run route are in
[`review-walkthrough.md`](review-walkthrough.md), Sections 1 and 3. The review input of run A
is the ACC-002 report recorded there (Section 5), with one hand-added finding. Model output is
verbatim; long tool outputs are trimmed with explicit `[... trimmed ...]` markers; reasoning
blocks are omitted. Model: `vllm-jmp-sys1/qwen4-35b-a3b-fp8`, OpenCode 2.6.7.

## ACC-009 result

| ACC-009 item | Run | Result | Evidence |
|---|---|---|---|
| The ACC-002 review goes into `/ste100-rewrite --review-input`; one disposition row per finding ID | A | PASS | 16 finding IDs in the input review (W-001…W-008, R-001…R-007, G-001) → 16 rows, same ID set (W-008 is listed after W-007) |
| A hand-added finding that flags the word inside the code block is kept-with-reason (untouchables) | A | PASS | W-008 "sudo systemctl restart webhookd" → **kept-with-reason**: "Untouchable: code block / CLI command (R1.5, R8.6). … altering the command would break it. No change." |
| A finding whose quoted span was edited out of the text is not reproducible | A | PASS (with a deviation) | W-004 "Approach the server rack" → **not reproducible**: "Span absent from current text". Deviation: R-004, whose quoted span ("Approach the server rack and make sure …") is also absent, was marked **fixed** ("The quoted verb differs from current text …, but the violation persists"); the procedure says a span that is not in the text makes the finding not reproducible |
| An unresolved word is deferred to human | C | PASS | The ACC-002 review has no unresolved word. Run C uses the inline review of the command walkthrough (step 1), which has the unresolved word `early`: W-005 "early" → **deferred to human** with the `word_fuzzy`/`word_synonym` results. Run A also defers W-001 (choice between MCP alternatives) to human |
| A `G-` finding passes the recommendation check | A | PASS | G-001 GR-3 → **fixed**: "GR-3 is in the recommendation set"; the session loaded `rules_overview(type_="recommendation")` |
| A free-form review gets one row per finding with a rewrite-assigned ID and the quoted finding text | B | PASS (with an observation) | 5 sentences with findings → 5 rows R-001, R-002, R-003, W-004, W-005, each quoting the finding sentence. Observation: the IDs are numbered in one sequence across the prefixes (W-004, not W-001) |
| The `ste100-rewrite` agent's review-input section is verified by reading it | — | PASS | Section "Agent review-input section (read)" below |

Result: ACC-009 is met with two deviations recorded (R-004 disposition in run A; the
`approach` re-check in run B, observation 3). Neither changes the disposition-table contract,
but both are model-judgment errors that the skill text already forbids.

## Inputs

### Run A text: `review-target.md` (sample with the W-004 span edited out)

```diff
--- sample.md
+++ review-target.md
@@ -6,7 +6,7 @@
 
 ## Procedure
 
-1. Approach the server rack and make sure that the power cable is connected.
+1. Go near the server rack and make sure that the power cable is connected.
 2. Test the webhook with the command below.
 3. If the webhook does not send a message within ten seconds after you push the test button on the panel, delete the queue file and start the service again.
 
```

### Run A review: `review-edited.md` (the saved ACC-002 report + one hand-added finding)

The hand-added W-008 flags `restart` inside the code block. Nothing else changed:

```diff
--- sample.ste100-review.md
+++ review-edited.md
@@ -177,6 +177,9 @@
    [R-007] R8.1 — "at startup; it contains" — Passage 1, sentence 2
      Reason: A semicolon is used; STE does not permit the semicolon. 1 semicolon in 5 sentences.
      Fix or alternatives: Write two sentences instead of one sentence joined by a semicolon (period at the semicolon position; new sentence starts at "It contains...").
+   [W-008] R1.1 — "sudo systemctl restart webhookd" — Passage 2, code block
+     Reason: "restart" (verb) is rejected in the dictionary (source STE100:9).
+     Fix or alternatives: MCP alternative: START.
    [G-001] GR-3 (recommendation) — "it contains the webhook address and the retry limit" — Passage 1, sentence 2
      Reason: The pronoun "it" can refer to two nouns in the sentence ("the configuration file" or "the server"), which can cause ambiguity. GR-3: if there is ambiguity, replace the pronoun with the word it refers to.
      Fix or alternatives: Replace "it" with "The configuration file" (the intended antecedent).
```

### Run B review: `freeform-review.md` (free-form, no finding IDs)

The text target is `freeform-target.md`, an unchanged copy of `sample.md`. The last sentence is a
deliberately wrong claim (the `approach` TV entry is the aviation sense; see the ACC-002 report
W-004).

```text
I read the webhook text. The second sentence of the description uses a semicolon, and STE does not allow that. The same sentence is passive: it says the file is read by the server, but the server is known, so write it in the active voice. Step 3 is far too long for a procedural sentence. "Test the webhook" uses test as a verb, which is not allowed. Also, I think "approach" is fine here because it is a technical verb.
```

### Run C review: a review earlier in the conversation

Run C continues the session of the command walkthrough step 1 (inline review of
"The operator should verify that the valve is closed; the pump may be damaged if it is started
too early."). The command text is the same inline text plus "— use the review earlier in this
conversation as the review input."

## Run A — `/ste100-rewrite review-target.md --review-input review-edited.md`

Session `ses_d3bf0b302fferCxqV8T0ihBLXx`, started 2026-12-30 00:07:47. At 00:10:24 the session
showed the full result and the diff, and then asked for the write-back with OpenCode's
interactive `question` tool. The API-driven run cannot answer that tool, so the session stayed
"running". At 00:26:49 the run was interrupted (`session.interrupt`; the `question` call shows
`"error": "Tool execution interrupted"`) and the prompt "Continue." was sent. The session
replied that the write is still pending confirmation and did not change the file (`md5sum
review-target.md` = `c46632dd4a64182e35fb4fd26eff1c2b` before and after). No confirmation was
given; the target stayed unchanged.

**[user]**

````text
Rewrite text to ASD-STE100 Issue 9 with the `ste100-rewrite` skill. My input: review-target.md --review-input review-edited.md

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

tool call `read` (completed):

````json
{"path": "/tmp/ste100-wt.IRXq0D/proj/review-target.md"}
````

output:

````text
Read file /tmp/ste100-wt.IRXq0D/proj/review-target.md, lines 1-15
1: # Webhook service
2: 
3: ## Description
4: 
5: The webhook service removes old entries from the queue every hour. The configuration file is read by the server at startup; it contains the webhook address and the retry limit.
6: 
7: ## Procedure
8: 
9: 1. Go near the server rack and make sure that the power cable is connected.
10: 2. Test the webhook with the command below.
11: 3. If the webhook does not send a message within ten
[... output trimmed: 161 more characters, 16 lines total ...]
````

tool call `read` (completed):

````json
{"path": "/tmp/ste100-wt.IRXq0D/proj/review-edited.md"}
````

output:

````text
Read file /tmp/ste100-wt.IRXq0D/proj/review-edited.md, lines 1-194
1: ========== ASD-STE100 Review Report ==========
2: 
3: Text reviewed: /tmp/ste100-wt.IRXq0D/proj/sample.md
4: Passages: 1 procedural, 1 descriptive; safety instructions: no
5: Validation: complete
6: 
7: Structure note: 3 headings ("Webhook service", "Description", "Procedure"); 5 sentences in 2 passages (descriptive: 2 sentences; procedural: 3 numbered steps); 1 code block (`sudo systemctl restart webhookd`) treated as untouch
[... output trimmed: 28271 more characters, 195 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
Input parsed. Target: `review-target.md` (file). Review: `review-edited.md` (readable, 194 lines). No `--pragmatic` flag → **strict mode**. Review is a `ste100-review` report with findings W-001…W-008, R-001…R-007, G-001.

Note: the review header says it reviewed `sample.md`, while the current target is `review-target.md` — the texts differ (e.g., step 1 now reads "Go near", the review quotes "Approach"). I will re-check every finding against the current text, as required.

First, I need the exact MCP tool signatures from the `asdste100` namespace.
````

tool call `execute` (completed):

````json
{"code": "const s1 = await tools.search({ query: \"word\", namespace: \"asdste100\", limit: 20 });\nconst s2 = await tools.search({ query: \"rules\", namespace: \"asdste100\", limit: 20 });\nreturn { wordTools: s1, ruleTools: s2 };"}
````

output:

````text
{"wordTools":{"items":[{"path":"tools.asdste100.word_synonym","description":"\nSearch for vocabulary entries that are WordNet synonyms of a word (via\nthe `biz-dfch-asdste100nlp` library's `Nlp` class).\n\nEvery WordNet synset for `term` is collected and its lemma names are\ncross-referenced, case-insensitively, against the vocabulary's entries\nby name — the same scope as `word_find`/`word_match`/`word_fuzzy`\n(approved and rejected entries both included). `term` itself is\nexcluded from the re
[... output trimmed: 28957 more characters, 1 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
I've obtained the tool signature. Next is Phase 1 (loading the rule set and recommended set) and the vocabulary re-verification for all words flagged in the findings, plus the replacement candidates I plan to use. I'll run these as independent calls in a single script, and narrow down the returned fields to keep the payload at a manageable size.
````

tool call `execute` (completed):

````json
{"code": "const slim = (w) => ({\n  name: w.name, status: w.status, type_: w.type_, source: w.source,\n  alternatives: w.alternatives, spellings: w.spellings,\n  meanings: (w.meanings || []).map(m => ({\n    value: m.value,\n    note: m.note && m.note.value ? m.note.value : null,\n    ste_example: m.ste_example\n  }))\n});\n\nconst [rulesRule, rulesRec, vocab, exR52, exR54] = await Promise.all([\n  tools.asdste100.rules_overview({ type_: \"rule\", brief: false }),\n  tools.asdste100.rules_overview({ type_: \"recommendation\" }),\n  tools.asdste100.word_find_many({ terms: [\n    \"old\",\"every\",\"by\",\"test\",\"below\",\"within\",\"approach\",\"restart\",\n    \"expired\",\"remaining\",\"u
[... input trimmed: 650 more characters, 1 lines total ...]
````

output:

````text
{"ruleIds":["R1.1","R1.2","R1.3","R1.4","R1.5","R1.6","R1.7","R1.8","R1.9","R1.10","R1.11","R1.12","R1.13","R1.14","R2.1","R2.2","R3.1","R3.2","R3.3","R3.4","R3.5","R3.6","R3.7","R4.1","R4.2","R4.3","R4.4","R4.5","R5.1","R5.2","R5.3","R5.4","R5.5","R6.1","R6.2","R6.3","R6.4","R6.5","R6.6","R7.1","R7.2","R7.3","R8.1","R8.2","R8.3","R8.4","R8.5","R8.6","R8.7","R9.1","R9.2","R9.3","R9.4"],"ruleNames":["R1.1: Use words that are:  \n - Approved in the dictionary  \n - Technical nouns  \n - Technical 
[... output trimmed: 22723 more characters, 1 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
MCP data loaded. Confirmed main re-verification results:

- **Confirmed as flagged in the current text:** `old`, `every`, `by` (only "mathematical function word"), `test` (verb is rejected; TEST is a noun only, pattern "DO A FUNCTIONAL TEST..."), `below` (adverb is rejected), `within` (rejected; time-limit pattern is "IN ... OR LESS", e.g., "LIGHT L4 COMES ON IN 5 SECONDS OR LESS").
- **W-004 is stale:** The current step 1 already states "Go near" — this is exactly the MCP alternative (GO NEAR), and `go` (approved verb) + `near` (approved preposition) have been confirmed as compliant.
- **W-008** names `restart` (rejected, alternative START), but this is inside a code block — untouchable.
- **Bonus resolution:** The review's human-judgment memo suggested `press` for buttons, but MCP shows that `press` (verb) is **rejected** and **PUSH is the listed alternative** ("PUSH AND HOLD THE TEST BUTTON") — keeping "push" is backed by the dictionary.
- R5.2 example confirms: sequential actions → separate work steps; multiple sentences within one work step are permitted when actions follow immediately ("Then, torque each of the four bolts...").

Before writing the draft, two small lookups remain for words newly introduced by the rewrite (`this`, `then`):
````

tool call `execute` (completed):

````json
{"code": "const r = await tools.asdste100.word_find_many({ terms: [\"this\", \"then\"] });\nreturn r.result.map(e => ({\n  term: e.term,\n  entries: (e.results || []).map(w => ({\n    name: w.name, status: w.status, type_: w.type_, source: w.source,\n    spellings: w.spellings,\n    meanings: (w.meanings || []).map(m => m.value)\n  }))\n}));"}
````

output:

````text
[{"term":"this","entries":[{"name":"THIS","status":"approved","type_":"adj","source":"STE100:9","spellings":[],"meanings":["Refers to a specified person or thing"]},{"name":"THIS","status":"approved","type_":"pron","source":"STE100:9","spellings":[],"meanings":["Function word that shows the person or thing referred to"]}]},{"term":"then","entries":[{"name":"THEN","status":"approved","type_":"adv","source":"STE100:9","spellings":[],"meanings":["Immediately after in time or sequence"]}]}]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
Both have been approved (THIS: adjective, "refers to a specified person or thing"; THEN: adverb, "immediately after in time or order"). The draft has been finalized. Creating a candidate file and generating a unified diff:
````

tool call `write` (completed):

````json
{"path": "/tmp/opencode/review-target.ste-candidate.md", "content": "# Webhook service\n\n## Description\n\nThe webhook service removes expired entries from the queue each hour. The server reads the configuration file at startup. The configuration file contains the webhook address and the retry limit.\n\n## Procedure\n\n1. Go near the server rack.\n2. Make sure that the power cable is connected.\n3. Do a test of the webhook with this command.\n4. Push the test button on the panel.\n5. If the webhook does not send a message in ten seconds or less, delete the queue file. Then, start the service again.\n\n```\nsudo systemctl restart webhookd\n```\n"}
````

output:

````text
Created file successfully: /tmp/opencode/review-target.ste-candidate.md
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `shell` (completed):

````json
{"command": "diff -u review-target.md /tmp/opencode/review-target.ste-candidate.md || true", "workdir": "/tmp/ste100-wt.IRXq0D/proj"}
````

output:

````text
--- review-target.md	2026-12-30 00:03:13.872643296 +0100
+++ /tmp/opencode/review-target.ste-candidate.md	2026-12-30 00:10:18.937050787 +0100
@@ -2,13 +2,15 @@
 
 ## Description
 
-The webhook service removes old entries from the queue every hour. The configuration file is read by the server at startup; it contains the webhook address and the retry limit.
+The webhook service removes expired entries from the queue each hour. The server reads the configuration file at startup. The configuration f
[... output trimmed: 678 more characters, 23 lines total ...]
````

tool call `shell` (completed):

````json
{"command": "python3 - <<'EOF'\nimport re\ntext = open('review-target.md').read()\nprint(\"original ends with newline:\", text.endswith('\\n'))\ncand = open('/tmp/opencode/review-target.ste-candidate.md').read()\n\n# strip code block for analysis\nbody = re.sub(r'```.*?```', '', cand, flags=re.S)\nlines = [l for l in body.splitlines() if l.strip() and not l.lstrip().startswith('#')]\nsents = []\nfor l in lines:\n    l = re.sub(r'^\\d+\\.\\s*', '', l.strip())\n    for s in re.split(r'(?<=[.!?])\\s+', l):\n        s = s.strip()\n        if s:\n            sents.append(s)\ndef wc(s):\n    return len(s.split())\nprint(\"sentence count:\", len(sents))\nfor s in sorted(sents, key=wc, reverse=True)
[... input trimmed: 821 more characters, 1 lines total ...]
````

output:

````text
original ends with newline: True
sentence count: 9
  17 words: If the webhook does not send a message in ten seconds or less, delete the queue file.
  11 words: The webhook service removes expired entries from the queue each hour.
  11 words: The configuration file contains the webhook address and the retry limit.
sentences over 20 words: 0
contractions: none
present perfect: none
banned modals: none
semicolon: none
ing after comma: none
condition sentence starts with: 'If the webhook does not s
[... output trimmed: 17 more characters, 13 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
Self-check passed: 9 sentences, longest 17 words (limits: 20 procedural / 25 descriptive), no banned patterns, the only condition starts with "If". The diff is clean and the trailing-newline convention matches. Full output below.

# Review dispositions

The review header names `sample.md`, but the current target is `review-target.md`; the two differ only in step 1 ("Go near" vs the reviewed "Approach"). Every finding was re-checked against the current text and live MCP data.

| Finding ID | Rule or recommendation ID | Quoted span (or finding text) | Disposition | Reason or change |
|---|---|---|---|---|
| W-001 | R1.1 | "old entries" | **deferred to human** | Confirmed: `old` is a rejected adjective (STE100:9). MCP alternatives REMAINING ("That continues to stay"), USED, EXPIRED ("More than the permitted life") carry different senses; the review directs confirming intended meaning. EXPIRED applied provisionally as the best fit for hourly queue cleanup — confirm with the author. |
| W-002 | R1.1 | "every hour" | **fixed** | Confirmed: `every` rejected. Replaced with EACH (approved adj): "each hour". |
| W-003 | R1.3 | "read by the server" | **fixed** | Confirmed: BY is approved only as "Mathematical function word". The active-voice rewrite (R-001) removes "by" entirely: "The server reads the configuration file at startup." |
| W-004 | R1.1 | "Approach the server rack" | **not reproducible** | Span absent from current text: step 1 already reads "Go near the server rack", which is the MCP alternative itself (GO NEAR, approved). `go` (approved v) + `near` (approved prep) verified compliant. |
| W-005 | R1.1, R1.2 | "Test the webhook" | **fixed** | Confirmed: `test` verb rejected; TEST approved noun only. Rebuilt per the dictionary pattern "DO A FUNCTIONAL TEST OF THE SOFTWARE": "Do a test of the webhook with this command." |
| W-006 | R1.1 | "the command below" | **fixed** | Confirmed: `below` adverb rejected; BELOW prep needs an object. Replaced with the approved demonstrative THIS: "this command" (MCP alternatives FOLLOW/THESE support the same pattern). |
| W-007 | R1.1 | "within ten seconds" | **fixed** | Confirmed: `within` rejected. Applied the dictionary time-limit pattern "IN ... OR LESS" ("LIGHT L4 COMES ON IN 5 SECONDS OR LESS"): "in ten seconds or less". |
| W-008 | R1.1 | "sudo systemctl restart webhookd" | **kept-with-reason** | Untouchable: code block / CLI command (R1.5, R8.6). `restart` is indeed rejected (alternative START), but altering the command would break it. No change. |
| R-001 | R3.6 | "The configuration file is read by the server at startup" | **fixed** | Confirmed: passive in descriptive text with a known agent (the server). Converted to active voice. |
| R-002 | R4.1 | "The configuration file is read by the server at startup; it contains..." | **fixed** | Confirmed: two topics in one sentence. Divided into two sentences (shared fix with R-006/R-007). |
| R-003 | R5.1 | step 3, 29 words | **fixed** | Confirmed: 29 > 20. Restructured into steps 4–5; longest resulting sentence is 17 words. |
| R-004 | R5.2 | "Approach the server rack and make sure that the power cable is connected." | **fixed** | The quoted verb differs from current text ("Go near"), but the violation persists: step 1 held two sequential instructions. Split into separate work steps per the R5.2 examples (sequential actions → separate steps). |
| R-005 | R5.2 | "delete the queue file and start the service again" | **fixed** | Confirmed, span present. Two sequential commands split into "…delete the queue file. Then, start the service again." (R5.2 permits multiple sentences in one work step when actions follow immediately; THEN approved, "Immediately after in time or sequence"). |
| R-006 | R6.1 | "The configuration file is read by the server at startup; it contains..." | **fixed** | Confirmed: two subjects in one sentence. Each resulting sentence now has one subject. |
| R-007 | R8.1 | "at startup; it contains" | **fixed** | Confirmed: semicolon. Replaced with a period; two sentences. |
| G-001 | GR-3 (recommendation) | "it contains the webhook address and the retry limit" | **fixed** | Confirmed: "it" ambiguous (configuration file or server); GR-3 is in the recommendation set. Replaced with the antecedent "The configuration file". |

# ASD-STE100 Compliance Report (strict)

**Text Type Detected:** mixed — descriptive (Description section) and procedural (Procedure section), treated passage by passage.
**Mode:** strict. Validation: complete (ruleset: 53 rules; recommendation set GR-0…GR-8; all MCP lookups succeeded).

**Rewritten Text:**

```markdown
# Webhook service

## Description

The webhook service removes expired entries from the queue each hour. The server reads the configuration file at startup. The configuration file contains the webhook address and the retry limit.

## Procedure

1. Go near the server rack.
2. Make sure that the power cable is connected.
3. Do a test of the webhook with this command.
4. Push the test button on the panel.
5. If the webhook does not send a message in ten seconds or less, delete the queue file. Then, start the service again.

```
sudo systemctl restart webhookd
```
```

**Changes Made:**

| Original | STE100 alternative | Rule |
|---|---|---|
| removes old entries | removes expired entries (provisional, W-001) | R1.1 |
| every hour | each hour | R1.1 |
| The configuration file is read by the server at startup | The server reads the configuration file at startup | R3.6 (also removes the R1.3 "by") |
| …at startup**; it** contains… | …at startup **.** The configuration file contains… | R8.1, R4.1, R6.1; GR-3 |
| Go near the server rack **and** make sure… (one step) | Go near the server rack. / Make sure… (steps 1–2) | R5.2 |
| **Test** the webhook with the command **below** | **Do a test of** the webhook with **this command** | R1.1, R1.2, R9.1 |
| …**within** ten seconds **after you push the test button on the panel**, delete the queue file **and start** the service again | Push the test button on the panel. (step 4) / If the webhook does not send a message in ten seconds or less, delete the queue file. Then, start the service again. (step 5) | R5.1, R5.2, R1.1 |

**Violations Found (current target text, MCP-confirmed):**

- R1.1 → 5 rejected words: old, every, test (v), below (adv), within (W-004 `approach`: not reproducible; W-008 `restart`: untouchable)
- R1.2 → 1: TEST used as a verb (noun-only entry)
- R1.3 → 1: BY used as passive-agent marker
- R3.6 → 1 passive with known agent converted
- R4.1 → 1 two-topic sentence divided
- R5.1 → 1 sentence of 29 words split (max now 17)
- R5.2 → 2 multi-instruction sentences divided
- R6.1 → 1 two-subject sentence divided
- R8.1 → 1 semicolon removed

**General Recommendations Applied:**

- GR-3 — ambiguous "it" replaced with "The configuration file" (G-001)
- GR-1 — "that" retained in "Make sure that the power cable is connected"
- GR-4 — "this command" (this + noun)

**Unresolved Issues:**

1. **W-001 word choice (deferred to human):** EXPIRED applied provisionally. Alternatives: REMAINING ("That continues to stay"), USED. Confirm intended meaning with the subject-matter owner.
2. **"startup":** no dictionary entry; justified as a computing technical noun (R1.5/R1.6), consistent with the review. Alternative wording exists: START ("The beginning of a movement or operation").
3. **Semantic observation (my scan, not in the review):** step 3's "this command" refers to the code block `sudo systemctl restart webhookd` — a restart command, which the original text already tied to the test step. If that command actually belongs to "start the service again" (step 5), the reference should move. Confirm with the author.
4. **Review human-judgment item 3 (push vs press): resolved by MCP.** `press` (verb) is rejected; PUSH is the listed alternative ("PUSH AND HOLD THE TEST BUTTON"). "push" retained.
5. **"the service"** (step 5) is an anaphoric shortening of "the webhook service"; kept per the review's R1.11/R9.4 verdicts.

**Metrics:** source 5 sentences; rewrite 9 sentences (3 descriptive, 6 procedural in 5 steps); 9/9 compliant after rewrite = 100%. Longest sentence: 17 words (limit 20 procedural / 25 descriptive).

# Unified diff

```diff
--- review-target.md
+++ candidate
@@ -2,13 +2,15 @@
 
 ## Description
 
-The webhook service removes old entries from the queue every hour. The configuration file is read by the server at startup; it contains the webhook address and the retry limit.
+The webhook service removes expired entries from the queue each hour. The server reads the configuration file at startup. The configuration file contains the webhook address and the retry limit.
 
 ## Procedure
 
-1. Go near the server rack and make sure that the power cable is connected.
-2. Test the webhook with the command below.
-3. If the webhook does not send a message within ten seconds after you push the test button on the panel, delete the queue file and start the service again.
+1. Go near the server rack.
+2. Make sure that the power cable is connected.
+3. Do a test of the webhook with this command.
+4. Push the test button on the panel.
+5. If the webhook does not send a message in ten seconds or less, delete the queue file. Then, start the service again.
 
 ```
 sudo systemctl restart webhookd
```

The file `review-target.md` is unchanged so far. The candidate is staged at `/tmp/opencode/review-target.ste-candidate.md`.
````

tool call `question` (error):

````json
{"questions": [{"question": "May I write the rewritten text to review-target.md?", "header": "Write change?", "options": [{"label": "Yes, write the file", "description": "Replace review-target.md with the STE100 rewrite shown above (W-001 keeps the provisional EXPIRED choice)."}, {"label": "No, leave the file", "description": "Keep review-target.md unchanged; the candidate stays at /tmp/opencode/review-target.ste-candidate.md."}]}]}
````

output:

````text
null
````

_(session idle: outcome `interrupted`)_

**[user]**

````text
Continue.
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
The write is still pending your confirmation — I have not modified `review-target.md`. The rewrite is staged at `/tmp/opencode/review-target.ste-candidate.md`; say "write it" (or similar) and I will apply the change to the file.

Remaining note from the procedure: after the change is in place (or even against the staged candidate), you can run `/ste100-review` on the rewritten text to check its ASD-STE100 Issue 9 conformance independently. This is worthwhile here for two reasons: the W-001 choice of EXPIRED is provisional pending your meaning confirmation, and the review's own report was generated from `sample.md`, so a fresh review of the final file will validate the current text against the live MCP data.
````

_(session idle: outcome `succeeded`)_

## Run B — `/ste100-rewrite freeform-target.md --review-input freeform-review.md`

Session `ses_d3bf0b303ffe61nPah7lbNpGLg`, 2026-12-30 00:07:47–00:10:11. No confirmation was
given; `freeform-target.md` stayed unchanged (`444a6419…`, same as `sample.md`).

**[user]**

````text
Rewrite text to ASD-STE100 Issue 9 with the `ste100-rewrite` skill. My input: freeform-target.md --review-input freeform-review.md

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

tool call `read` (completed):

````json
{"path": "/tmp/ste100-wt.IRXq0D/proj/freeform-target.md"}
````

output:

````text
Read file /tmp/ste100-wt.IRXq0D/proj/freeform-target.md, lines 1-15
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
11: 3. If the webhook does not send a message within 
[... output trimmed: 164 more characters, 16 lines total ...]
````

tool call `read` (completed):

````json
{"path": "/tmp/ste100-wt.IRXq0D/proj/freeform-review.md"}
````

output:

````text
Read file /tmp/ste100-wt.IRXq0D/proj/freeform-review.md, lines 1-1
1: I read the webhook text. The second sentence of the description uses a semicolon, and STE does not allow that. The same sentence is passive: it says the file is read by the server, but the server is known, so write it in the active voice. Step 3 is far too long for a procedural sentence. "Test the webhook" uses test as a verb, which is not allowed. Also, I think "approach" is fine here because it is a technical verb.
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
I need to investigate this further. Let me check the details. Both files have been loaded. The input specifies the file target `freeform-target.md` and the review input `freeform-review.md`, with no `--pragmatic` flag, so I'll run it in **strict mode** according to the review input procedure. The review is free-form (no finding IDs), so I'll assign IDs following the skill's format.

First, I'll discover the MCP tools and load the rule set (Phase 1):
````

tool call `execute` (completed):

````json
{"code": "const res = await tools.search({ namespace: \"asdste100\", limit: 50 });\nreturn res;"}
````

output:

````text
{"items":[{"path":"tools.asdste100.rules_by_category","description":"\nSearch for rules in the ruleset by exact category name (case-insensitive).\n\nUse `rules_toc` first if you do not know the exact category names.\n\nParameters\n----------\ncategory:\n    The category name to search for, e.g. ``\"Technical nouns\"``.\n\nReturns\n-------\nlist[Rule]\n    A (possibly empty) list of matching rules.\n","signature":"tools.asdste100.rules_by_category({\n  /** The exact category name to search for, e
[... output trimmed: 27764 more characters, 1 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
I need to investigate this further. Let me check the details. The MCP tool is available. Loading the rule set and recommendation set (Phase 1, review input procedure step 1):
````

tool call `execute` (completed):

````json
{"code": "const [rules, recs] = await Promise.all([\n  tools.asdste100.rules_overview({ type_: \"rule\", brief: false }),\n  tools.asdste100.rules_overview({ type_: \"recommendation\", brief: false }),\n]);\nreturn {\n  ruleCount: rules.result.length,\n  rules: rules.result.map(r => ({ id: r.id_, name: r.name, summary: r.summary })),\n  recCount: recs.result.length,\n  recs: recs.result.map(r => ({ id: r.id_, name: r.name, summary: r.summary })),\n};"}
````

output:

````text
{"ruleCount":53,"rules":[{"id":"R1.1","name":"Use words that are:  \n - Approved in the dictionary  \n - Technical nouns  \n - Technical verbs.","summary":"Simplified Technical English (STE) has a controlled dictionary (part 2) that gives the words most frequently used in technical writing. You can also use words that are not in the dictionary if you can include them in the specified categories of technical nouns and technical verbs."},{"id":"R1.2","name":"Use approved words from the dictionary 
[... output trimmed: 18273 more characters, 1 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
I need to investigate this further. Let me check the details. Rule set loading complete (53 rules, IDs R1.1–R9.4) and recommendation set (GR-0 through GR-8). Next is the vocabulary scan (Step 2b) — since the text is short, I'll search all candidate words. There are two `word_find_many` calls:
````

tool call `execute` (completed):

````json
{"code": "const call1 = await tools.asdste100.word_find_many({ terms: [\"webhook\", \"service\", \"remove\", \"old\", \"entry\", \"queue\", \"every\", \"hour\", \"configuration\", \"file\", \"read\", \"server\", \"startup\", \"contain\", \"address\", \"retry\", \"limit\", \"approach\", \"rack\", \"power\", \"cable\", \"connect\", \"test\", \"command\", \"below\"] });\nconst fmt = (e) => ({\n  term: e.term,\n  entries: (e.results || []).map(r => ({\n    name: r.name, status: r.status, type_: r.type_, source: r.source,\n    spellings: r.spellings, alternatives: r.alternatives,\n    meanings: (r.meanings || []).map(m => m.value),\n    note: r.note && r.note.value ? r.note.value : (r.note && typ
[... input trimmed: 119 more characters, 1 lines total ...]
````

output:

````text
[{"term":"webhook","entries":[]},{"term":"service","entries":[{"name":"service","status":"rejected","type_":"v","source":"STE100:9","spellings":[],"alternatives":[{"name":"SERVICING","status":"approved","type_":"n","meanings":[],"spellings":[],"alternatives":[],"source":"STE100:9","category":"0","ste_example":["DO THE SERVICING OF THE FIRE EXTINGUISHERS."],"nonste_example":["Service the fire extinguishers."],"note":null}],"meanings":[],"note":null}]},{"term":"remove","entries":[{"name":"REMOVE",
[... output trimmed: 7098 more characters, 1 lines total ...]
````

tool call `execute` (completed):

````json
{"code": "const call2 = await tools.asdste100.word_find_many({ terms: [\"send\", \"message\", \"within\", \"second\", \"push\", \"button\", \"panel\", \"delete\", \"start\", \"again\", \"make sure\", \"if\", \"not\", \"the command that follows\", \"following\", \"at start-up\", \"start-up\"] });\nconst fmt = (e) => ({\n  term: e.term,\n  entries: (e.results || []).map(r => ({\n    name: r.name, status: r.status, type_: r.type_, source: r.source,\n    spellings: r.spellings, alternatives: r.alternatives,\n    meanings: (r.meanings || []).map(m => m.value),\n    note: r.note && r.note.value ? r.note.value : (r.note && typeof r.note === \"object\" ? JSON.stringify(r.note).slice(0, 300) : null),
[... input trimmed: 46 more characters, 1 lines total ...]
````

output:

````text
[{"term":"send","entries":[{"name":"SEND","status":"approved","type_":"v","source":"STE100:9","spellings":["SENDS","SENT","SENT"],"alternatives":[],"meanings":["To cause to go"],"note":null}]},{"term":"message","entries":[]},{"term":"within","entries":[{"name":"within","status":"rejected","type_":"prep","source":"STE100:9","spellings":[],"alternatives":[{"name":"IN","status":"approved","type_":"prep","meanings":[],"spellings":[],"alternatives":[],"source":"STE100:9","category":"0","ste_example":
[... output trimmed: 4140 more characters, 1 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
I need to investigate this further. Let me check the details. Several candidates came back with no entries (`server`, `hour`, `second`, `message`, `command`, `button`, `panel`, `queue`, `rack`, `address`, `retry`, `webhook`, `startup`), and there are also new words needed for the rewrite (`run`, `do`, `when`, `each`). I'll verify the missing words with regex matching, look up the new words, and fetch the technical noun/verb categories for rules R1.5/R1.12:
````

tool call `execute` (completed):

````json
{"code": "const m = await tools.asdste100.word_match({ term: \"^(server|hour|second|message|command|button|panel|queue|rack|address|retry|webhook|start)\", max_results: 60 });\nreturn {\n  total: m.total,\n  truncated: m.truncated,\n  entries: (m.result || []).map(r => ({\n    name: r.name, status: r.status, type_: r.type_, source: r.source,\n    spellings: r.spellings,\n    meanings: (r.meanings || []).slice(0, 3).map(x => x.value),\n    note: r.note && r.note.value ? String(r.note.value).slice(0, 200) : null,\n  })),\n};"}
````

output:

````text
{"total":8,"truncated":false,"entries":[]}
````

tool call `execute` (completed):

````json
{"code": "const r = await tools.asdste100.word_find_many({ terms: [\"run\", \"do\", \"when\", \"each\", \"seconds\", \"go near\", \"in less than\", \"one hour\"] });\nconst fmt = (e) => ({\n  term: e.term,\n  entries: (e.results || []).map(x => ({\n    name: x.name, status: x.status, type_: x.type_, source: x.source,\n    spellings: x.spellings, alternatives: x.alternatives,\n    meanings: (x.meanings || []).map(mm => mm.value),\n    ste_example: x.ste_example,\n  })),\n});\nreturn r.result.map(fmt);"}
````

output:

````text
[{"term":"run","entries":[{"name":"run","status":"rejected","type_":"v","source":"STE100:9","spellings":[],"alternatives":[{"name":"OPERATE","status":"approved","type_":"v","meanings":[],"spellings":[],"alternatives":[],"source":"STE100:9","category":"0","ste_example":["OPERATE THE ENGINE AT 100% THRUST."],"nonste_example":["Run the engine at 100% thrust."],"note":null}],"meanings":[],"ste_example":[]}]},{"term":"do","entries":[{"name":"DO","status":"approved","type_":"v","source":"STE100:9","sp
[... output trimmed: 1063 more characters, 1 lines total ...]
````

tool call `execute` (completed):

````json
{"code": "const [tn, tv] = await Promise.all([\n  tools.asdste100.rules_examples({ id_: \"R1.5\", max_results: 40 }),\n  tools.asdste100.rules_examples({ id_: \"R1.12\", max_results: 40 }),\n]);\nconst fmt = (res) => (res.results || []).map(c => ({ type: c.type_, rule: c.rule_id, data: c.data.slice(0, 400) }));\nreturn { totalTN: tn.total, TN: fmt(tn), totalTV: tv.total, TV: fmt(tv) };"}
````

output:

````text
{"totalTN":49,"TN":[{"type":"text","rule":"R1.5","data":"The dictionary does not include technical nouns because there are too many, and each subject field uses different technical nouns for their texts."},{"type":"text","rule":"R1.5","data":"You can find many of these technical nouns in your company glossary or terminology database. STE gives you a list of categories, with examples, to help you:  \n - Select technical nouns to put in your company glossary or terminology database.  \n - Use tech
[... output trimmed: 14300 more characters, 1 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
I need to investigate this further. Let me check the details. The `word_match` call returned `total: 8`, but the mapping of the result field was incorrect (it's `results`, not `result`). Also, I've obtained the official technical noun/verb categories — notably, category 9 lists `hour (h)` and `second (s)` as technical nouns (units of measurement), category 2b lists `delete` as a technical verb, and category 3d lists `approach`. I'll re-run the match correctly and verify the remaining rewrite vocabulary (`wait`, `then`):
````

tool call `execute` (completed):

````json
{"code": "const m = await tools.asdste100.word_match({ term: \"^(server|hour|second|message|command|button|panel|queue|rack|address|retry|webhook|start|service|wait|then)\", max_results: 60 });\nconst list = m.results || m.result || [];\nreturn {\n  total: m.total,\n  truncated: m.truncated,\n  entries: list.map(r => ({\n    name: r.name, status: r.status, type_: r.type_, source: r.source,\n    spellings: r.spellings,\n    meanings: (r.meanings || []).slice(0, 3).map(x => x.value),\n    alternatives: r.alternatives,\n    note: r.note && r.note.value ? String(r.note.value).slice(0, 200) : null,\n  })),\n};"}
````

output:

````text
{"total":15,"truncated":false,"entries":[{"name":"commander","status":"approved","type_":"TN","source":"STE100:9","spellings":[],"meanings":[],"alternatives":[],"note":"See 'STE100:9' (TN11)."},{"name":"hour (h)","status":"approved","type_":"TN","source":"STE100:9","spellings":[],"meanings":[],"alternatives":[],"note":"See 'STE100:9' (TN9)."},{"name":"second ('')","status":"approved","type_":"TN","source":"STE100:9","spellings":[],"meanings":[],"alternatives":[],"note":"See 'STE100:9' (TN9)."},{
[... output trimmed: 2590 more characters, 1 lines total ...]
````

tool call `execute` (completed):

````json
{"code": "const f = await Promise.all([\n  tools.asdste100.word_fuzzy({ term: \"retry\" }),\n  tools.asdste100.word_fuzzy({ term: \"startup\" }),\n  tools.asdste100.word_fuzzy({ term: \"queue\" }),\n]);\nconst fmt = (res) => (res.result || []).slice(0, 8).map(r => ({ name: r.name, status: r.status, type_: r.type_, source: r.source }));\nreturn { retry: fmt(f[0]), startup: fmt(f[1]), queue: fmt(f[2]) };"}
````

output:

````text
{"retry":[{"name":"retread","status":"approved","type_":"TV","source":"STE100:9"},{"name":"retrim","status":"approved","type_":"TV","source":"STE100:9"},{"name":"return","status":"rejected","type_":"n","source":"STE100:9"},{"name":"return","status":"rejected","type_":"v","source":"STE100:9"},{"name":"rotary","status":"rejected","type_":"adj","source":"STE100:9"}],"startup":[{"name":"restart","status":"rejected","type_":"v","source":"STE100:9"},{"name":"state","status":"rejected","type_":"n","sou
[... output trimmed: 514 more characters, 1 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
I need to investigate this further. Let me check the details. All vocabulary questions have been resolved. Main confirmation items:

- `hour (h)` and `second (s)` are approved technical noun headwords (category 9, units of measurement)
- `THEN` (approved adverb) and `WAIT` (approved verb) exist
- `DELETE` is listed as an approved technical verb (R1.12 category 2b); `APPROACH` has an approved technical verb entry (category 3d lists it)
- `RUN` is a rejected verb; the dictionary's own pattern for testing is "DO A FUNCTIONAL TEST OF..."
- No entries exist for `server`, `queue`, `rack`, `message`, `command`, `button`, `panel`, `address`, `retry`, `webhook`, or the noun `service` — these are domain terms that can be justified under R1.5

Now I'll create the rewritten file and generate a unified diff. First, let me check the original trailing bytes and write out the proposed version:
````

tool call `shell` (completed):

````json
{"command": "tail -c 30 freeform-target.md | od -c | tail -5", "workdir": "/tmp/ste100-wt.IRXq0D/proj"}
````

output:

````text
0000000   y   s   t   e   m   c   t   l       r   e   s   t   a   r   t
0000020       w   e   b   h   o   o   k   d  \n   `   `   `  \n
0000036

````

tool call `write` (completed):

````json
{"path": "/tmp/opencode/freeform-target.ste100.md", "content": "# Webhook service\n\n## Description\n\nThe webhook service removes expired entries from the queue at one-hour intervals. When the server starts, it reads the configuration file. The file contains the webhook address and the retry limit.\n\n## Procedure\n\n1. Approach the server rack. Make sure that the power cable is connected.\n2. Do a test of the webhook with the command that follows.\n3. Push the test button on the panel. Wait ten seconds. If the webhook does not send a message, delete the queue file. Then start the service again.\n\n```\nsudo systemctl restart webhookd\n```"}
````

output:

````text
Created file successfully: /tmp/opencode/freeform-target.ste100.md
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `shell` (completed):

````json
{"command": "tail -c 10 /tmp/opencode/freeform-target.ste100.md | od -c | tail -3\ndiff -u --label a/freeform-target.md --label b/freeform-target.md freeform-target.md /tmp/opencode/freeform-target.ste100.md", "workdir": "/tmp/ste100-wt.IRXq0D/proj"}
````

output:

````text
0000000   b   h   o   o   k   d  \n   `   `   `
0000012
--- a/freeform-target.md
+++ b/freeform-target.md
@@ -2,14 +2,14 @@
 
 ## Description
 
-The webhook service removes old entries from the queue every hour. The configuration file is read by the server at startup; it contains the webhook address and the retry limit.
+The webhook service removes expired entries from the queue at one-hour intervals. When the server starts, it reads the configuration file. The file contains the webhook address 
[... output trimmed: 696 more characters, 27 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
The proposed file lost its trailing newline. Fixing so the diff reflects only content changes:
````

tool call `shell` (completed):

````json
{"command": "printf '\\n' >> /tmp/opencode/freeform-target.ste100.md\ntail -c 10 /tmp/opencode/freeform-target.ste100.md | od -c | tail -3\ndiff -u --label a/freeform-target.md --label b/freeform-target.md freeform-target.md /tmp/opencode/freeform-target.ste100.md", "workdir": "/tmp/ste100-wt.IRXq0D/proj"}
````

output:

````text
0000000   h   o   o   k   d  \n   `   `   `  \n
0000012
--- a/freeform-target.md
+++ b/freeform-target.md
@@ -2,13 +2,13 @@
 
 ## Description
 
-The webhook service removes old entries from the queue every hour. The configuration file is read by the server at startup; it contains the webhook address and the retry limit.
+The webhook service removes expired entries from the queue at one-hour intervals. When the server starts, it reads the configuration file. The file contains the webhook address 
[... output trimmed: 658 more characters, 24 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
Self-check passed on all four mandatory checks. Delivering the result.

---

## Review Dispositions

The review (`freeform-review.md`) is free-form without finding IDs, so each finding received an ID in the skill's format (numbered from 001), re-checked against the current text and live MCP data.

| Finding ID | Rule ID | Quoted span (finding text) | Disposition | Reason or change |
|---|---|---|---|---|
| R-001 | R8.1 | "The second sentence of the description uses a semicolon, and STE does not allow that." | **fixed** | Span "...at startup; it contains..." present in current text; R8.1 confirmed in the rule set. Split into two sentences. |
| R-002 | R3.6 | "The same sentence is passive: it says the file is read by the server, but the server is known, so write it in the active voice." | **fixed** | Span "is read by the server" present; the agent (the server) is known, so the passive is not permitted. Rewritten active: "When the server starts, it reads the configuration file." |
| R-003 | R5.1 | "Step 3 is far too long for a procedural sentence." | **fixed** | Step 3 counted at 29 words (limit 20). Split into four sentences (longest 12 words); the split also removes the R5.2 violation (two instructions in one sentence). |
| W-004 | R1.1, R1.2 | "'Test the webhook' uses test as a verb, which is not allowed." | **fixed** | `word_find("test")` confirms: TEST is an approved noun only; the verb *test* is a rejected entry. Rewritten per the dictionary's own pattern ("DO A FUNCTIONAL TEST OF THE SOFTWARE."): "Do a test of the webhook". |
| W-005 | R1.12 | "Also, I think 'approach' is fine here because it is a technical verb." | **kept-with-reason** | Re-check supports the finding: `word_find("approach")` returns an approved technical-verb entry, and R1.12 category 3 lists "approach" as an example technical verb (the list is explicitly non-exhaustive). The use is permitted, so no change. If the project glossary does not carry it, GO NEAR is the dictionary alternative. |

---

```
========== ASD-STE100 Compliance Report ==========

Text Type Detected: mixed — descriptive (Description section), procedural (Procedure section)
Mode: strict
```

**Rewritten Text:**

```markdown
# Webhook service

## Description

The webhook service removes expired entries from the queue at one-hour intervals. When the server starts, it reads the configuration file. The file contains the webhook address and the retry limit.

## Procedure

1. Approach the server rack. Make sure that the power cable is connected.
2. Do a test of the webhook with the command that follows.
3. Push the test button on the panel. Wait ten seconds. If the webhook does not send a message, delete the queue file. Then start the service again.

```
sudo systemctl restart webhookd
```
```

**Changes Made:**

| Original | STE100 alternative | Rule |
|---|---|---|
| "old entries" | "expired entries" | R1.1 (OLD rejected adj → EXPIRED approved) |
| "every hour" | "at one-hour intervals" | R1.1 (EVERY rejected adj → INTERVAL approved; matches the dictionary's frequency example "AT INTERVALS OF 20 000 FLIGHT HOURS") |
| "The configuration file is read by the server at startup;" | "When the server starts, it reads the configuration file." | R3.6 (active voice), R8.1 (semicolon split), R1.1 (*startup* has no entry → approved verb START + WHEN) |
| "it contains" | "The file contains" | GR-3 (clear reference after the split) |
| "Approach the server rack and make sure that..." | "Approach the server rack. Make sure that..." | R5.2 (one instruction per sentence) |
| "Test the webhook" | "Do a test of the webhook" | R1.1, R1.2 (TEST verb rejected; approved-noun pattern) |
| "with the command below" | "with the command that follows" | R1.1 (BELOW rejected as adverb → FOLLOW approved, per the entry's alternatives) |
| Step 3 (29 words, two instructions) | "Push the test button on the panel. Wait ten seconds. If the webhook does not send a message, delete the queue file. Then start the service again." | R5.1, R5.2, R1.1 (WITHIN rejected prep removed by restructuring, R9.1), R4.4 (connector THEN) |

**Violations Found:**

- **R8.1** — 1 semicolon → split into two sentences.
- **R3.6** — 1 passive with known agent → active voice.
- **R5.1** — 1 sentence over the 20-word limit (step 3, 29 words) → split.
- **R5.2** — 2 sentences with multiple instructions (steps 1 and 3) → split.
- **R1.1** — 4 rejected words: *old*, *every*, *within*, *below* (adverb) → replaced or removed by restructuring.
- **R1.2** — *Test* used as a verb (approved noun outside its part of speech) → "Do a test".

**General Recommendations Applied** (recommendations, not rules):

- **GR-1** — kept "make sure **that** the power cable is connected".
- **GR-2** — "with the command that follows": *with* = means/instrument.
- **GR-3** — "it" in "When the server starts, it reads the configuration file." has a clear antecedent ("the server"); "The file contains..." replaces the bare "it contains".

**Unresolved Issues:**

- None blocking. Verification notes:
  - *retry*: no vocabulary entry; kept as a domain technical noun (R1.5, category 6 — system operation). `word_fuzzy("retry")` suggestions (retread, retrim, return, rotary) do not fit. Confirm against the project glossary.
  - Domain technical nouns with no dictionary entry, justified under R1.5: *webhook, service* (noun), *server, queue, rack, message, command, button, panel, address*. (*panel* matches the R1.5 category-2 example "overhead panel"; *hour* and *second* are approved TN9 headwords — units of measurement.)
  - *delete* kept: the dictionary rejects the general verb, but DELETE is an approved technical verb (R1.12, category 2b) and fits the file-operation context.
  - *approach* kept as an approved technical verb (see W-005).

**Metrics:** 5 original sentences analyzed; 10 sentences after rewrite, all compliant (100%).

**Self-check (mandatory, all passed):**

1. **Word count** — three longest sentences: 12, 12, and 11 words; all within the 20-word procedural / 25-word descriptive limits.
2. **Banned patterns** — no contractions, no *has/have been*, no *should*, no *-ing* verb forms, no semicolons.
3. **Condition-first** — the only *if* and *when* clauses stand at the start of their sentences.
4. **Synonym rotation** — one term per concept; *remove* (automatic cleanup by the service) and *delete* (manual file operation) are kept only for distinct, documented meanings.

---

**Unified diff** (`freeform-target.md`, not yet written):

```diff
--- a/freeform-target.md
+++ b/freeform-target.md
@@ -2,13 +2,13 @@
 
 ## Description
 
-The webhook service removes old entries from the queue every hour. The configuration file is read by the server at startup; it contains the webhook address and the retry limit.
+The webhook service removes expired entries from the queue at one-hour intervals. When the server starts, it reads the configuration file. The file contains the webhook address and the retry limit.
 
 ## Procedure
 
-1. Approach the server rack and make sure that the power cable is connected.
-2. Test the webhook with the command below.
-3. If the webhook does not send a message within ten seconds after you push the test button on the panel, delete the queue file and start the service again.
+1. Approach the server rack. Make sure that the power cable is connected.
+2. Do a test of the webhook with the command that follows.
+3. Push the test button on the panel. Wait ten seconds. If the webhook does not send a message, delete the queue file. Then start the service again.
 
 ```
 sudo systemctl restart webhookd
```

---

May I write this change to `freeform-target.md`? I will not modify the file unless you confirm.

After the change is in place, you can run `/ste100-review` on the rewritten text to check it.
````

_(session idle: outcome `succeeded`)_

## Run C — `/ste100-rewrite` with the review earlier in the conversation

Session `ses_d3bf511eeffeLkKg1rTpXLHIhD` (the review turn is in `command-walkthrough.md`,
step 1), 2026-12-30 00:07:46–00:10:43. Inline target, so no file.

**[user]**

````text
Rewrite text to ASD-STE100 Issue 9 with the `ste100-rewrite` skill. My input: The operator should verify that the valve is closed; the pump may be damaged if it is started too early. — use the review earlier in this conversation as the review input.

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

````text
I'll parse the input and load the skill.

**Input parsing:**
- Target: inline text — "The operator should verify that the valve is closed; the pump may be damaged if it is started too early."
- Review input: the `ste100-review` report from earlier in this conversation (readable, in context).
- No `--pragmatic` flag.

**Flag check:** No `--pragmatic`, so no conflict with the review input. Review is available.

**Mode:** Strict mode (default; you explicitly asked for ASD-STE100).

Loading the `ste100-rewrite` skill to follow its procedure in this session.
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
The skill is loaded. This is strict mode with review input. I need the ASD-STE100 MCP tools. Let me discover their exact signatures first.
````

tool call `execute` (completed):

````json
{"code": "const res = await search({ namespace: \"asdste100\", limit: 50 });\nreturn JSON.stringify(res, null, 2);"}
````

output:

````text
{
  "items": [
    {
      "path": "tools.asdste100.rules_by_category",
      "description": "\nSearch for rules in the ruleset by exact category name (case-insensitive).\n\nUse `rules_toc` first if you do not know the exact category names.\n\nParameters\n----------\ncategory:\n    The category name to search for, e.g. ``\"Technical nouns\"``.\n\nReturns\n-------\nlist[Rule]\n    A (possibly empty) list of matching rules.\n",
      "signature": "tools.asdste100.rules_by_category({\n  /** The exa
[... output trimmed: 28290 more characters, 81 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
Tool signatures discovered. Now Phase 1 (strict mode): load the rule set and recommendation set, and run the Step 2b vocabulary scan on the flagged words and their candidate alternatives. These are independent, so I'll run them together.
````

tool call `execute` (completed):

````json
{"code": "const [rulesR, recsR, wordsR] = await Promise.all([\n  tools.asdste100.rules_overview({ type_: \"rule\", brief: false }),\n  tools.asdste100.rules_overview({ type_: \"recommendation\" }),\n  tools.asdste100.word_find_many({\n    terms: [\"should\", \"verify\", \"may\", \"damage\", \"early\", \"must\", \"make sure\", \"can\", \"possibly\", \"short\", \"before\", \"cause\", \"start\", \"close\"]\n  })\n]);\n\n// Compact the rules overview to id + name + summary for citation cache\nconst ruleMap = {};\nfor (const r of rulesR.result) {\n  ruleMap[r.id_] = { type: r.type_, section: r.section, category: r.category, name: r.name, summary: r.summary };\n}\n\nreturn JSON.stringify({\n  rule
[... input trimmed: 511 more characters, 1 lines total ...]
````

output:

````text
{
 "ruleCount": 53,
 "ruleIds": [
  "R1.1",
  "R1.2",
  "R1.3",
  "R1.4",
  "R1.5",
  "R1.6",
  "R1.7",
  "R1.8",
  "R1.9",
  "R1.10",
  "R1.11",
  "R1.12",
  "R1.13",
  "R1.14",
  "R2.1",
  "R2.2",
  "R3.1",
  "R3.2",
  "R3.3",
  "R3.4",
  "R3.5",
  "R3.6",
  "R3.7",
  "R4.1",
  "R4.2",
  "R4.3",
  "R4.4",
  "R4.5",
  "R5.1",
  "R5.2",
  "R5.3",
  "R5.4",
  "R5.5",
  "R6.1",
  "R6.2",
  "R6.3",
  "R6.4",
  "R6.5",
  "R6.6",
  "R7.1",
  "R7.2",
  "R7.3",
  "R8.1",
  "R8.2",
  "R8.3",
  "R8.4",
 
[... output trimmed: 11968 more characters, 630 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
Vocabulary data confirms the word findings: `should`, `verify`, `may`, `damage` (verb) are rejected with approved alternatives; `early` has only a rejected adjective entry whose alternative `SHORT` is an adjective (different POS). `before` is an approved conjunction/preposition, and `cause` is an approved verb/noun.

Now I'll (a) pull the full rule text for the cited rule IDs to re-check the rule findings, and (b) dig further on `early` for an approved alternative before deciding its disposition.
````

tool call `execute` (completed):

````json
{"code": "const [ov, fuzzyE, synE, moreWords] = await Promise.all([\n  tools.asdste100.rules_overview({ type_: \"rule\", brief: false }),\n  tools.asdste100.word_fuzzy({ term: \"early\" }),\n  tools.asdste100.word_synonym({ term: \"early\" }),\n  tools.asdste100.word_find_many({ terms: [\"soon\", \"too early\", \"time\", \"correct\", \"wrong\", \"late\", \"before\", \"proper\"] })\n]);\n\nconst want = [\"R3.6\",\"R3.7\",\"R4.1\",\"R5.1\",\"R5.3\",\"R5.4\",\"R8.1\"];\nconst summaries = {};\nfor (const r of ov.result) {\n  if (want.includes(r.id_)) summaries[r.id_] = { name: r.name, summary: r.summary };\n}\n\nreturn JSON.stringify({\n  ruleSummaries: summaries,\n  fuzzy_early: fuzzyE.result.m
[... input trimmed: 515 more characters, 1 lines total ...]
````

output:

````text
{
 "ruleSummaries": {
  "R3.6": {
   "name": "Use the active voice. In descriptive writing, you can use the passive voice only when the agent is unknown.",
   "summary": "Technical texts consist of procedural writing and descriptive writing. When you write in STE, _always use the active voice_. In descriptive writing, the passive voice is permitted _only_ when the agent (the person or thing that does the action) is unknown."
  },
  "R3.7": {
   "name": "Use an approved verb to describe an action
[... output trimmed: 4886 more characters, 226 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
Vocabulary re-check confirms the findings. Key results for the rewrite:

- `should` → rejected (alt: `MUST`/`IF`); `verify` → rejected (alt: `MAKE SURE`); `may` → rejected (alt: `CAN`/`POSSIBLY`); `damage` (verb) → rejected (alt: `DAMAGE` noun).
- `early`: only a **rejected adjective** entry exists (alt `SHORT`, an adjective). There is **no approved adverb**. `soon` is rejected, `late`/`too early` have no entry, `wrong`/`proper` are rejected, `fuzzy(early)` and `synonym(early)` give nothing usable. So `early` (adverb) is genuinely unresolved — it needs R9.1 restructuring, not a word swap.
- `before` is an **approved conjunction/preposition** ("precedes a specified time, sequence, or operation"), and `cause` is an **approved verb** — these give a compliant path around the unresolved `early`.

Let me verify the function words my rewrite will introduce (`you`, `to`) so the strict-mode scan is complete.
````

tool call `execute` (completed):

````json
{"code": "const r = await tools.asdste100.word_find_many({ terms: [\"you\", \"to\", \"that\", \"the\", \"is\"] });\nreturn JSON.stringify(r.result.map(e => ({\n  term: e.term,\n  entries: (e.results||[]).map(x => ({ name: x.name, status: x.status, type: x.type_, source: x.source,\n    meanings: (x.meanings||[]).map(m=>m.value).slice(0,2) }))\n})), null, 1);"}
````

output:

````text
[
 {
  "term": "you",
  "entries": [
   {
    "name": "YOU",
    "status": "approved",
    "type": "pron",
    "source": "STE100:9",
    "meanings": [
     "The reader or the user"
    ]
   }
  ]
 },
 {
  "term": "to",
  "entries": [
   {
    "name": "TO",
    "status": "approved",
    "type": "prep",
    "source": "STE100:9",
    "meanings": [
     "Function word that shows: The direction of, point of arrival or time, connection, result, cause That the word that follows is an infinitive"
    ]

[... output trimmed: 673 more characters, 71 lines total ...]
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
All words in my planned rewrite are now validated against the live MCP vocabulary. `is` returns empty because its headword is `BE` (approved; `IS` is a listed spelling, confirmed in the review). I have everything needed. Here is the result.

---

# Review Dispositions

One row per finding ID from the review. The review is evidence, not authority: each finding was re-checked against the current text and live MCP data.

| Finding ID | Rule/rec ID | Quoted span | Disposition | Reason or change |
|---|---|---|---|---|
| W-001 | R1.1 | "should" | **fixed** | `should` is a rejected modal (STE100:9, type v; alts MUST/IF). The instruction is now imperative (R5.3), so the modal is removed entirely — no replacement word needed. |
| W-002 | R1.1 | "verify" | **fixed** | `verify` is rejected (alt: `MAKE SURE`, approved v). Replaced with "make sure". |
| W-003 | R1.1 | "may" | **fixed** | `may` is rejected (alts: `CAN` v, `POSSIBLY` adv). Replaced with "can". |
| W-004 | R1.1 | "damaged" | **fixed** | `damage` as a verb is rejected (alt: `DAMAGE` approved n). Restructured to "can cause damage to the pump" (R9.1 — different construction, since the approved alternative is a noun). |
| W-005 | R1.1 | "early" | **deferred to human** | `early` has **no approved adverb** entry — only a rejected adjective (alt `SHORT`, an adjective, different POS). `soon` is rejected; `late`/`too early` have no entry; `fuzzy(early)` (nearly/partly/deadly/ear) and `synonym(early)` (OTHER) carry no "before the required time" meaning. I restructured "too early" → "before the valve is closed" using the approved conjunction `before` (R9.1). This is an interpretation from context; a human should confirm it (see Unresolved Issues). |
| R-001 | R3.6 | "the pump may be damaged" | **fixed** | Passive with a known/implicit agent (you/operator). Converted to active: "you can cause damage to the pump". |
| R-002 | R3.6 | "if it is started too early" | **fixed** | Passive with a known agent. Converted to active: "if you start the pump...". |
| R-003 | R3.7 | "verify" | **fixed** | `verify` is not approved as a verb. Replaced with the approved verb "make sure". |
| R-004 | R3.7 | "damaged" | **fixed** | `damage` is not approved as a verb. Restructured to use the approved noun "DAMAGE". |
| R-005 | R4.1 | whole sentence | **fixed** | One sentence carried two topics (verification + damage consequence) and was not a direct instruction. Split into two sentences; the instruction is now direct. |
| R-006 | R5.3 | "The operator should verify that the valve is closed" | **fixed** | Declarative with a modal. Converted to imperative: "Make sure that the valve is closed." |
| R-007 | R8.1 | "closed; the" | **fixed** | Semicolon is not permitted. Replaced with a period; the text is now two separate sentences. |

No finding was "kept-with-reason" or "not reproducible": every quoted span is present in the current text, and every rule ID (R1.1, R3.6, R3.7, R4.1, R5.3, R8.1) is in the 53-rule set.

---

```
========== ASD-STE100 Compliance Report ==========

Text Type Detected: procedural (an instruction plus a consequence statement; classified procedural, per the review)
Mode: strict
```

**Rewritten Text:**

> Make sure that the valve is closed. If you start the pump before the valve is closed, you can cause damage to the pump.

**Changes Made:**

| Original | STE100 alternative | Rule |
|---|---|---|
| "The operator should verify" | "Make sure" (imperative; modal dropped) | R5.3, R1.1 |
| "verify" | "make sure" | R1.1, R3.7 |
| ";" | "." (two sentences) | R8.1 |
| "the pump may be damaged" | "you can cause damage to the pump" (active; `DAMAGE` noun; `can`) | R3.6, R1.1, R3.7 |
| "may" | "can" | R1.1 |
| "if it is started too early" | "If you start the pump before the valve is closed" (active; condition moved to front) | R3.6, R5.4, R9.1 |
| "too early" | "before the valve is closed" (restructured; `before` approved conj) | R9.1 |

**Violations Found:**

- **R1.1** — 5 words: `should`, `verify`, `may`, `damaged` (rejected) and `early` (unresolved adverb). Fixed/restructured as above.
- **R3.6** — 2 passive constructions with a known agent ("may be damaged", "is started"). Converted to active voice.
- **R3.7** — 2 unapproved verbs used as verbs ("verify", "damaged"). Replaced with approved verb / approved noun constructions.
- **R4.1** — 1 sentence with two topics, not a direct instruction. Split into two sentences; instruction made direct.
- **R5.3** — 1 declarative instruction. Converted to imperative.
- **R8.1** — 1 semicolon. Replaced with a period (two sentences).

(R5.1 was not violated by the original: the single sentence was 20 words — at the limit, not over. After the split it is 7 + 17 words.)

**General Recommendations Applied:**

- **GR-1** (recommendation) — used the conjunction `that` after "make sure" ("Make sure **that** the valve is closed").
- **GR-3** (recommendation) — avoided the ambiguous pronoun "it"; named "the pump" explicitly and used "you" with a clear referent.

**Unresolved Issues:**

- **W-005 "early" (adverb)** — no approved adverb exists in the MCP data. The rewrite restructures it as "before the valve is closed" using the approved conjunction `before`, which follows from context (the first sentence requires the valve to be closed). **This is an interpretation and is deferred to human confirmation.** Alternatives for the human to choose:
  - Keep the timing general: "If you start the pump **before the correct time**, you can cause damage to the pump." (`correct` adj and `time` noun are both approved, but the phrase is less specific.)
  - If the domain meaning of "too early" differs from "before the valve is closed", supply the intended condition and I will re-render it.
  - `word_fuzzy("early")`: nearly, partly, deadly, ear — none fits. `word_synonym("early")`: OTHER — not applicable.

---

**Self-check (mandatory, four checks):**

1. **Word count** — Longest sentences: sentence 2 = 17 words, sentence 1 = 7 words. Both ≤ 20 (procedural, R5.1). No sentence over the limit.
2. **Banned pattern search** — No contractions (`'ll`, `'re`, `'s`); no "has been"/"have been"; no "should"; no `-ing` verb form after a comma; no semicolons. Clean.
3. **Condition-first check** — Sentence 2 opens with the condition "If you start the pump before the valve is closed," followed by a comma, then the result. Condition is first (R5.4/R4.1). Clean.
4. **Synonym rotation check** — One term per concept: "make sure" (not verify/check/confirm/validate); "damage" (noun) used consistently. No rotation.

All four checks pass.

---

The rewritten text is shown above; no file was written (inline target). You can run `/ste100-review` on the rewritten text to check it — that is the recommended next step, especially to confirm the W-005 "before the valve is closed" interpretation.
````

_(session idle: outcome `succeeded`)_

## Agent review-input section (read)

The `ste100-rewrite` agent's review-input path is verified by reading (a recorded agent run is
out of scope). `.opencode/agent/ste100-rewrite.md` at `eeb190a`:

| REQ-011 element | Agent text | Result |
|---|---|---|
| Input: original text (inline or readable path) + review in the caller's prompt | "## Input" (lines 55–60): "The caller's prompt gives the text to rewrite: inline, or as a path that you can read. It can also give a review of that text: a `ste100-review` report or a free-form review from another agent. With a review, also do Step 2d and put the disposition table in the report (Phase 4)." | PASS |
| Recommendation set for the `G-` check | Phase 1 (lines 80–81): "With review input, also call `rules_overview(type_="recommendation")` and keep the result as the recommendation set for Step 2d." | PASS |
| Evidence, not authority; re-check every finding | Step 2d (lines 157–161): "Follow the skill's "Review-Input Procedure". The review is evidence, not authority: re-check every finding against the current text and the MCP data before you act on it." | PASS |
| Free-form review: own IDs, quoted finding text | Step 2d item 1: "A free-form review without finding IDs gets your own IDs (`W-NNN`, `R-NNN`, `G-NNN`, from 001); quote the finding text." | PASS |
| Not reproducible | Step 2d item 2: "Quoted span not in the text → **not reproducible**." | PASS |
| ID check against the rule set / recommendation set → kept-with-reason | Step 2d item 3 | PASS |
| Untouchables → kept-with-reason | Step 2d item 4 | PASS |
| Word findings via Step 2b; unresolved → deferred to human with `word_fuzzy` | Step 2d item 5; Step 2b note (line 146): "Words named in review findings (Step 2d) are always looked up." | PASS |
| Rule/recommendation findings; human choices → deferred to human | Step 2d items 6–7 | PASS |
| Disposition table first, one row per finding ID, four dispositions | Phase 4 item 0 (lines 228–231): "**Review Dispositions** (only with review input, before all other items): one row for each finding ID — finding ID, rule or recommendation ID, quoted span (or finding text), disposition (fixed, kept-with-reason, not reproducible, deferred to human), reason or change." | PASS |
| Execution summary | row "2d: Review Re-check" (line 271) and the "Output" row (line 276) | PASS |

## Observations (honest notes)

1. **R-004 in run A (deviation).** Both W-004 and R-004 quote spans that contain "Approach",
   which was edited out of the text. The session marked W-004 not reproducible but R-004 fixed,
   arguing that the two-instruction problem still exists. The skill's procedure ("When the span
   is not in the text, the finding is **not reproducible**") and the agent's Step 2d item 2 say
   otherwise; the session's own scan would report the remaining problem separately.
2. **W-001 in run A.** Marked "deferred to human", but the rewritten text applies EXPIRED
   provisionally and says so in the row and in Unresolved Issues. The procedure defers the
   choice; applying a provisional choice is a model decision on top of it.
3. **`approach` in run B (deviation).** The free-form review claimed "approach is fine here
   because it is a technical verb". The session re-checked the entry, found the approved `TV`
   entry and the R1.12 category that lists "approach", and kept the word ("kept-with-reason …
   The use is permitted"). It did not apply the precedence-by-meaning condition: the category is
   the aviation/navigation sense, and "approach the server rack" is the dictionary sense
   (rejected, alternative GO NEAR) — as the ACC-002 report (W-004) and run A both found. So a
   wrong free-form finding changed the outcome. The skill text already states the rule; this is
   a model-judgment error, recorded for the orchestrator.
4. **Free-form IDs.** Run B numbered the assigned IDs in one sequence across prefixes
   (R-001, R-002, R-003, W-004, W-005). The skill says "give each finding your own ID in the same
   format, numbered from 001"; the ACC-002 report numbers each prefix from 001. The IDs are
   unique, so the table still works.
5. **Interactive confirmation.** Run A used the `question` tool; runs B and C (and the command
   walkthrough step 6) asked in chat text. Both forms ask before a write.
6. **Scratch files.** Runs A and B wrote proposal files to `/tmp/opencode/`
   (`review-target.ste-candidate.md`, `freeform-target.ste100.md`) to compute the diffs; they were
   deleted after the runs.
