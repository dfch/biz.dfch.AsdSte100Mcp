========== ASD-STE100 Annotated Text ==========

Source: /tmp/ste100-wt2/full/sample.md
Report: /tmp/ste100-wt2/full/sample.ste100-review.md
Mode: full
Previous annotation: none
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
  Word tags: 47 tags: 13 permitted, 5 technical, 22 possible technical, 7 rejected, 0 unresolved, 0 borderline
  STE lists: 1 correct, 0 not correct of 1 vertical list
  Delta: none (no previous annotation)

### H-001 · lines 1–1 · (document title) · HEADING

> # Webhook service

```text
S1    Webhook[TN?] service[TN]
      ▸ HEADING · counts as one word (R8.6 titles, headings) · 2 tags
Rules  ✓ R2.1 (2-word noun) · ✓ R1.5 · ✓ R1.6 (service: rejected dictionary verb, used as a technical noun)
```

### H-002 · lines 3–3 · Webhook service › Description · HEADING

> ## Description

```text
S1    Description[TN?]
      ▸ HEADING · counts as one word (R8.6 titles, headings) · 1 tag
Rules  ✓ R1.5 (possible technical noun, R1.5 category 15, parts of documentation)
```

### P-001 · lines 5–5 · Webhook service › Description · DESCRIPTIVE

> The webhook service removes old entries from the queue every hour. The configuration file is read by the server at startup; it contains the webhook address and the retry limit.

```text
S1    The[·] webhook[TN?] service[TN] removes[✓ R1.4] old[✗ R1.1 W-001 → REMAINING, USED, EXPIRED] entries[✓] from[·] the[·] queue[TN?] every[✗ R1.1 W-002 → ALL, EACH, INTERVAL] hour[TN?].
      ▸ DESCRIPTIVE · ACTIVE · simple present · 11/25 (R6.3) · ✓ R6.3 · ✓ R3.6 · ✗ R1.1 W-001 W-002
S2    The[·] configuration[TN?] file[TN?] is[·] read[✓ R1.4] by[·] the[·] server[TN?] at[·] startup[TN]; it[·] contains[✓ R1.4] the[·] webhook[TN?] address[TN?] and[·] the[·] retry[TN?] limit[✓].
      ▸ DESCRIPTIVE · PASSIVE "is read by the server" agent known · ACTIVE "contains" · simple present · 19/25 (R6.3) · ✓ R6.3 · ✗ R3.6 R-001 · ✗ R8.1 R-002 · ✓ GR-3 ("it" → "the configuration file")
Rules  ✓ R6.3 max 19/25 · ✓ R6.4 · ✓ R6.5 (judgment: see report section 7) · ✓ R6.6 2 sentences · ✗ R3.6 R-001 · ✗ R8.1 R-002 · ✗ R1.1 W-001 W-002 · 1 passive
```

### H-003 · lines 7–7 · Webhook service › Procedure · HEADING

> ## Procedure

```text
S1    Procedure[✓]
      ▸ HEADING · counts as one word (R8.6 titles, headings) · 1 tag
Rules  all words permitted, all rules kept
```

### L-001 · lines 9–11 · Webhook service › Procedure · PROCEDURAL

> 1. Approach the server rack and make sure that the power cable is connected.
> 2. Test the webhook with the command below.
> 3. If the webhook does not send a message within ten seconds after you push the test button on the panel, delete the queue file and start the service again.

```text
Lead  (no lead-in sentence: the list follows the heading H-003)
I1    Approach[✗ R1.1 W-003 → GO NEAR] the[·] server[TN?] rack[TN?] and[·] make sure[✓] that[·] the[·] power[TN?] cable[TN?] is[·] connected[✓ R1.4].
      ▸ IMPERATIVE · ACTIVE "approach", "make sure" · imperative; "is connected" past participle as adjective (R3.3) · 13/20 · 2 instructions ✗ R5.2 R-003 · ✗ R1.1 W-003
I2    Test[✗ R1.1 W-004 → TEST (n): "do a test"] the[·] webhook[TN?] with[·] the[·] command[TN?] below[✗ R1.1 W-005 → FOLLOW, THESE].
      ▸ IMPERATIVE · ACTIVE · imperative · 7/20 · 1 instruction ✓ R5.2 · ✗ R1.1 W-004 W-005
I3    If[·] the[·] webhook[TN?] does[·] not[·] send[✓] a[·] message[TN?] within[✗ R1.1 W-006 → IN, IN ... OR LESS, IN LESS THAN] 〔ten seconds〕 after[·] you[·] push[✓] the[·] test[✓] button[TN] on[·] the[·] panel[TN?], delete[✗ R1.1 W-007 → ERASE, REMOVE] the[·] queue[TN?] file[TN?] and[·] start[✓] the[·] service[TN] again[✓].
      ▸ IMPERATIVE · ACTIVE · simple present (condition), imperative (commands) · 28/20 ✗ R5.1 R-004 · 2 instructions ✗ R5.2 R-005 · ✓ R5.4 condition first, comma · ✗ R1.1 W-006 W-007

STE list check (R4.3)                                                        correct STE list
  – colon at the end of the first sentence, before the first item           no lead-in sentence (the heading introduces the list)
  ✓ each item identified with a number, letter, mark, or symbol              I1–I3 "1." "2." "3."
  ✓ each item starts with an uppercase letter                                "Approach", "Test", "If"
  – article before the noun that is the subject of each item                 imperative items, no subject noun
  ✓ period at the end of an item that is a full sentence                     I1–I3 are full sentences and end with "."
  – no period at the end of an item that is not a full sentence              no such item
  ✓ no comma or semicolon at the end of an item                              I1–I3 end with "."
  ✓ period at the end of the last item                                       I3 "."
  – refer to the applicable specifications and style guides for the marks    no project style guide given
  ✓ procedural and descriptive items not mixed                               I1–I3 are all instructions
  – negative commands (DO NOT) for each item of a safety instruction         no safety instruction
  – each item connects clearly to the text before the colon                  no lead-in sentence
  ✓ layout easy to read                                                      one numbered level, one item for each line
  ✓ same level for all items                                                 no nested items
  – an item with a verb that is not a full sentence has no period            no such item
  Additional check R5.2 (one instruction for each item): ✗ I1 R-003, ✗ I3 R-005 (not a requirement of the R4.3 text; does not change the list verdict)
Rules  ✗ R5.1 max 28/20 R-004 · ✗ R5.2 R-003 R-005 · ✓ R5.3 · ✓ R5.4 · ✓ R4.3 · ✗ R1.1 W-003–W-007 · ✓ R8.6 ("ten seconds" = 1 word)
```

### U-001 · lines 13–15 · Webhook service › Procedure · UNTOUCHABLE · code block · untouchable, no tags

```
sudo systemctl restart webhookd
```
