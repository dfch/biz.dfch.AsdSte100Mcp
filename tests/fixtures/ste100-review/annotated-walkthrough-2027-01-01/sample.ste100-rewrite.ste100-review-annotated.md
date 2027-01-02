========== ASD-STE100 Annotated Text ==========

Source: /tmp/ste100-wt2/sample.ste100-rewrite.md
Report: /tmp/ste100-wt2/sample.ste100-rewrite.ste100-review.md
Mode: issues
Previous annotation: /tmp/ste100-wt2/sample.ste100-rewrite-annotated.md
Legend:
  word[✓]            permitted: approved dictionary entry (R1.4 added when the form matches a `spellings` entry)
  word[TN], word[TV] permitted: technical noun or technical verb with an entry (R1.5/R1.6/R1.8, R1.12)
  word[TN?], word[TV?] permitted, possible technical noun or verb: no entry, the use fits a live R1.5/R1.12 category; a human must confirm it
  word[✗ <rule> <finding> → <alternatives>]  rejected, with the MCP alternatives
  word[? <rule> <finding>]  unresolved: human review
  word[⚠ <rule> <reason>]   borderline: a judgment call
  〔text〕           element with no vocabulary verdict (number, number with unit, abbreviation, identifier, quoted text, proper noun, inline untouchable); counts as one word
  word[·]            confirmed function word (full mode only)
Counts:
  Word tags: 52 tags: 22 permitted, 5 technical, 25 possible technical, 0 rejected, 0 unresolved, 0 borderline
  STE lists: 1 correct, 0 not correct of 1 vertical list
  Delta: 0 resolved, 25 still open, 0 new (all 25 are TN? tags); 0 verdicts changed; 0 removed blocks

### H-001 · lines 1–1 · (document title) · HEADING

Δ unchanged text: 1 still open

> # Webhook service

```text
S1    Webhook[TN?] service[TN]
      ▸ HEADING · counts as one word (R8.6 titles, headings) · 2 tags
Rules  ✓ R2.1 · ✓ R1.5 · ✓ R1.6 (service: rejected dictionary verb, used as a technical noun)
```

### H-002 · lines 3–3 · Webhook service › Description · HEADING

Δ unchanged text: 1 still open

> ## Description

```text
S1    Description[TN?]
      ▸ HEADING · counts as one word (R8.6 titles, headings) · 1 tag
Rules  ✓ R1.5 (possible technical noun, R1.5 category 15)
```

### P-001 · lines 5–5 · Webhook service › Description · DESCRIPTIVE

Δ unchanged text: 10 still open

> The webhook service removes expired entries from the queue at intervals of 1 hour. The server reads the configuration file at startup. The configuration file contains the webhook address and the retry limit.

```text
S1    The webhook[TN?] service[TN] removes[✓ R1.4] expired[✓] entries[✓] from the queue[TN?] at intervals[✓] of 〔1 hour〕.
      ▸ DESCRIPTIVE · ACTIVE · simple present · 13/25 (R6.3) · ✓ R6.3 · ✓ R3.6
S2    The server[TN?] reads[✓ R1.4] the configuration[TN?] file[TN?] at startup[TN].
      ▸ DESCRIPTIVE · ACTIVE · simple present · 8/25 (R6.3) · ✓ R6.3 · ✓ R3.6
S3    The configuration[TN?] file[TN?] contains[✓ R1.4] the webhook[TN?] address[TN?] and the retry[TN?] limit[✓].
      ▸ DESCRIPTIVE · ACTIVE · simple present · 11/25 (R6.3) · ✓ R6.3 · ✓ R6.2 key phrase "the configuration file" from S2
Rules  ✓ R6.3 max 13/25 · ✓ R6.4 · ✓ R6.5 · ✓ R6.6 3 sentences · ✓ R8.1 0 semicolons · 0 passive
```

### H-003 · lines 7–7 · Webhook service › Procedure · HEADING · ok: all words permitted, all rules kept

Δ unchanged text: 0 still open

> ## Procedure

### L-001 · lines 9–14 · Webhook service › Procedure · PROCEDURAL

Δ unchanged text: 13 still open

> 1. Go near the server rack.
> 2. Make sure that the power cable is connected.
> 3. Do a test of the webhook with the command that follows.
> 4. Push the test button on the panel.
> 5. If the webhook does not send a message in ten seconds or less, erase the queue file.
> 6. If you erased the queue file, start the service again.

```text
Lead  (no lead-in sentence: the list follows the heading H-003)
I1    Go[✓] near the server[TN?] rack[TN?].
      ▸ IMPERATIVE · ACTIVE · imperative · 5/20 · 1 instruction ✓ R5.2
I2    Make sure[✓] that the power[TN?] cable[TN?] is connected[✓ R1.4].
      ▸ IMPERATIVE · ACTIVE · imperative; "is connected" past participle as adjective (R3.3) · 8/20 · 1 instruction ✓ R5.2 · ✓ GR-1
I3    Do[✓] a test[✓] of the webhook[TN?] with the command[TN?] that follows[✓ R1.4].
      ▸ IMPERATIVE · ACTIVE · imperative · 11/20 · 1 instruction ✓ R5.2
I4    Push[✓] the test[✓] button[TN] on the panel[TN?].
      ▸ IMPERATIVE · ACTIVE · imperative · 7/20 · 1 instruction ✓ R5.2
I5    If the webhook[TN?] does not send[✓] a message[TN?] in 〔ten seconds〕 or less[✓], erase[✓] the queue[TN?] file[TN?].
      ▸ IMPERATIVE · ACTIVE · simple present (condition), imperative · 16/20 · 1 instruction ✓ R5.2 · ✓ R5.4
I6    If you erased[✓ R1.4] the queue[TN?] file[TN?], start[✓] the service[TN] again[✓].
      ▸ IMPERATIVE · ACTIVE · simple past (condition), imperative · 10/20 · 1 instruction ✓ R5.2 · ✓ R5.4

STE list check (R4.3)                                                        correct STE list
  – colon at the end of the first sentence, before the first item           no lead-in sentence (the heading introduces the list)
  ✓ each item identified with a number, letter, mark, or symbol              I1–I6 "1." to "6."
  ✓ each item starts with an uppercase letter                                "Go", "Make", "Do", "Push", "If", "If"
  – article before the noun that is the subject of each item                 imperative items, no subject noun
  ✓ period at the end of an item that is a full sentence                     I1–I6 are full sentences and end with "."
  – no period at the end of an item that is not a full sentence              no such item
  ✓ no comma or semicolon at the end of an item                              I1–I6 end with "."
  ✓ period at the end of the last item                                       I6 "."
  – refer to the applicable specifications and style guides for the marks    no project style guide given
  ✓ procedural and descriptive items not mixed                               I1–I6 are all instructions
  – negative commands (DO NOT) for each item of a safety instruction         no safety instruction
  – each item connects clearly to the text before the colon                  no lead-in sentence
  ✓ layout easy to read                                                      one numbered level, one item for each line
  ✓ same level for all items                                                 no nested items
  – an item with a verb that is not a full sentence has no period            no such item
  Additional check R5.2 (one instruction for each item): ✓ I1–I6
Rules  ✓ R5.1 max 16/20 · ✓ R5.2 · ✓ R5.3 · ✓ R5.4 · ✓ R4.3 · ✓ R8.6 ("ten seconds" = 1 word)
```

### U-001 · lines 16–18 · Webhook service › Procedure · UNTOUCHABLE · code block · untouchable, no tags · Δ unchanged text: 0 still open
