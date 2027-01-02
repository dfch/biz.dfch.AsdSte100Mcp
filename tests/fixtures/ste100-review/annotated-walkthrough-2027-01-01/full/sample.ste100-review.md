========== ASD-STE100 Review Report ==========

Text reviewed: /tmp/ste100-wt2/full/sample.md
Blocks: 3 headings, 1 paragraph, 1 list, 0 tables, 1 untouchable block
Passages: 1 procedural, 1 descriptive, 0 mixed blocks; safety instructions: no
Annotation: full — /tmp/ste100-wt2/full/sample.ste100-review-annotated.md
Previous annotation: none
Validation: complete

1. Summary
   Words: 31 permitted, 7 rejected, 0 unresolved word-table rows
   Word tags: 47 tags: 13 permitted, 5 technical, 22 possible technical,
     7 rejected, 0 unresolved, 0 borderline
   Rules: 35 kept, 5 broken, 13 not applicable of 53
   Recommendations: 8 followed, 0 not followed of 8
   STE lists: 1 correct, 0 not correct of 1 vertical list

2. Word Table
   | Base form | Part of speech | Meaning in text | Occurrences | Entry | Source | Verdict | Rule | Finding |
   |---|---|---|---|---|---|---|---|---|
   | webhook | n | HTTP callback of the service | 5 (H-001, P-001 S1, P-001 S2, L-001 I2, L-001 I3) | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (category 19) | — |
   | service | n | the software system that gives the webhook function | 3 (H-001, P-001 S1, L-001 I3) | Service (TN, TN7); service (TN, TN19) | CPRE:EN-202608; GOOGLE:2026 | permitted (TN) | R1.5, R1.6 (dictionary "service" is a rejected verb) | — |
   | description | n | section title | 1 (H-002) | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (category 15) | — |
   | remove | v | to take away (entries from the queue) | 1 ("removes") | REMOVE (v) | STE100:9 | permitted | R1.1, R1.4 ("REMOVES") | — |
   | old | adj | not recent | 1 | old (adj, rejected) | STE100:9 | rejected → REMAINING, USED, EXPIRED | R1.1 | W-001 |
   | entry | n | a record in the queue | 1 ("entries") | ENTRY (n) | STE100:9 | permitted | R1.1 | — |
   | queue | n | list of waiting items | 2 (P-001 S1, L-001 I3) | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (category 19) | — |
   | every | adj | each (hour) | 1 | every (adj, rejected) | STE100:9 | rejected → ALL, EACH, INTERVAL | R1.1 | W-002 |
   | hour | n | unit of time | 1 | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (category 9) | — |
   | configuration | n | settings (in "configuration file") | 1 | Configuration (TN, TN7) — meaning does not match (see Notes) | CPRE:EN-202608 | permitted, possible technical noun (TN?) | R1.5 (categories 7, 19) | — |
   | file | n | computer file | 2 (P-001 S2, L-001 I3) | file (v, rejected) only; no noun entry | STE100:9 (verb) | permitted, possible technical noun (TN?) | R1.5 (category 19), R1.6 | — |
   | read | v | to get information (electronically) | 1 ("read", past participle) | READ (v) | STE100:9 | permitted | R1.1, R1.4 ("READ") | — |
   | server | n | computer that runs the service | 2 (P-001 S2, L-001 I1) | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (category 19) | — |
   | startup | n | start of the server | 1 | startup (TN, TN19) | GOOGLE:2026 | permitted (TN) | R1.5 | — |
   | contain | v | to have in it | 1 ("contains") | CONTAIN (v) | STE100:9 | permitted | R1.1, R1.4 ("CONTAINS") | — |
   | address | n | network address | 1 | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (category 19) | — |
   | retry | n | repeated attempt (in "retry limit") | 1 | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (category 19) | — |
   | limit | n | maximum number (of retries) | 1 | LIMIT (n) | STE100:9 | permitted | R1.1 | — |
   | procedure | n | steps in a sequence (section title) | 1 (H-003) | PROCEDURE (n) | STE100:9 | permitted | R1.1 | — |
   | approach | v | to go near (the rack) | 1 | approach (v, rejected) | STE100:9 | rejected → GO NEAR | R1.1 | W-003 |
   | rack | n | equipment frame | 1 | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (categories 1, 3) | — |
   | make sure | v | to verify | 1 | MAKE SURE (v) | STE100:9 | permitted | R1.1 | — |
   | power | n | electrical power (in "power cable") | 1 | power (v, rejected) only; no noun entry | STE100:9 (verb) | permitted, possible technical noun (TN?) | R1.5 (categories 6, 7), R1.6 | — |
   | cable | n | electrical cable | 1 | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (category 1) | — |
   | connect | v | past participle as adjective ("is connected") | 1 | CONNECT (v) | STE100:9 | permitted | R1.1, R1.4 ("CONNECTED"), R3.3 | — |
   | test | v | to do a test of | 1 (L-001 I2) | test (v, rejected) | STE100:9 | rejected → TEST (n) | R1.1 | W-004 |
   | command | n | CLI command | 1 | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (category 19) | — |
   | below | adv | in the text that follows | 1 | below (adv, rejected) | STE100:9 | rejected → FOLLOW, THESE | R1.1 | W-005 |
   | send | v | to cause to go (a message) | 1 | SEND (v) | STE100:9 | permitted | R1.1 | — |
   | message | n | data that the webhook sends | 1 | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (category 19) | — |
   | within | prep | in (a time) or less | 1 | within (prep, rejected) | STE100:9 | rejected → IN, IN ... OR LESS, IN LESS THAN | R1.1 | W-006 |
   | push | v | to apply a force to (a button) | 1 | PUSH (v) | STE100:9 | permitted | R1.1 | — |
   | test | n | modifier in "test button" | 1 (L-001 I3) | TEST (n) | STE100:9 | permitted | R1.1 | — |
   | button | n | mechanical button | 1 | button (TN) | GOOGLE:2026 | permitted (TN) | R1.5 (category 1) | — |
   | panel | n | equipment panel | 1 | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (categories 1, 2) | — |
   | delete | v | to remove (the queue file) | 1 | delete (v, rejected) | STE100:9 | rejected → ERASE, REMOVE | R1.1 | W-007 |
   | start | v | to begin an operation | 1 | START (v) | STE100:9 | permitted | R1.1 | — |
   | again | adv | one more occurrence | 1 | AGAIN (adv) | STE100:9 | permitted | R1.1 | — |

   Function words: 16 confirmed in batch (the, a, from, by, at, on, with,
     after, and, that, if, it, you, be/is, do/does, not); rejected function
     words as rows: within (W-006).
   Notes:
   - Technical-word entries with another type (cannot justify a use; the
     STE100:9 dictionary entry decides): THE (art, EARS:2011, TV4), IF
     (conj, EARS:2011, TV4; conj, GOOGLE:2026), WITH (prep, GOOGLE:2026),
     YOU (pron, GOOGLE:2026).
   - Rejected technical-word entries: old (adj, GOOGLE:2026 → earlier,
     lower), below (adv, GOOGLE:2026 → earlier, later, following).
   - "configuration": the only entry (TN, CPRE:EN-202608) has the meaning
     "a consistent set of logically related items ... in at most one
     version"; this does not match "configuration file". The use is judged
     as a noun with no matching entry (TN?).
   - "delete" is named in the R1.12 category 2 b) example list. This is not
     an entry; the rejected STE100:9 dictionary entry decides (R1.1).
   - "approach" is named in the R1.12 category 3 d) (navigation) example
     list. This is not an entry, and the use is not navigation; the
     rejected STE100:9 dictionary entry decides (R1.1).
   R1.12 notes: none

3. Annotated Text
   File: /tmp/ste100-wt2/full/sample.ste100-review-annotated.md
   | Block | Lines | Type | Sentences | Rejected | Unresolved | Possible technical | Verdict | Delta |
   |---|---|---|---|---|---|---|---|---|
   | H-001 | 1–1 | HEADING | 1 | 0 | 0 | 1 | ok | |
   | H-002 | 3–3 | HEADING | 1 | 0 | 0 | 1 | ok | |
   | P-001 | 5–5 | DESCRIPTIVE | 2 | 2 | 0 | 9 | R1.1, R3.6, R8.1 | |
   | H-003 | 7–7 | HEADING | 1 | 0 | 0 | 0 | ok | |
   | L-001 | 9–11 | PROCEDURAL | 3 | 5 | 0 | 11 | R1.1, R5.1, R5.2 | |
   | U-001 | 13–15 | UNTOUCHABLE | 0 | 0 | 0 | 0 | ok | |

4. Rule Matrix
   | Rule ID | Name (from rules_overview) | Verdict | Evidence or reason | Findings |
   |---|---|---|---|---|
   | R1.1 | Use words that are: Approved in the dictionary; Technical nouns; Technical verbs. | broken | 7 rejected words in the word table | W-001–W-007 |
   | R1.2 | Use approved words from the dictionary only as the specified part of speech. | kept | 38 word-table rows; each approved word is used as its part of speech, e.g. "test" (n) in "test button" | |
   | R1.3 | Use approved words only with their approved meanings. | kept | e.g. "push" = "to apply a force to something" (L-001 I3) | |
   | R1.4 | Use only the approved forms of verbs and adjectives. | kept | every inflected verb form is in `spellings`: removes, read, contains, connected, does | |
   | R1.5 | You can use words that you can include in a technical noun category. | kept | permission used correctly: "button" (TN, category 1); 22 TN? tags (15 word-table rows) listed in section 7 | |
   | R1.6 | Use a word that is not approved in the dictionary, only when it is a technical noun or part of a technical noun. | kept | "service", "file", "power" (rejected as verbs) are used only as nouns | |
   | R1.7 | Do not use words that are technical nouns as verbs. | kept | 0 technical nouns used as verbs in 47 tags | |
   | R1.8 | Use technical nouns that are approved in your company, industry, or subject field. | kept | subject-field nouns: webhook, queue, server | |
   | R1.9 | When you must select a technical noun, use one which is short and easy to understand. | kept | longest technical noun has 2 words ("retry limit") | |
   | R1.10 | Do not use regional, slang, or jargon words as technical nouns. | kept | no regional or slang nouns; "webhook" is the standard industry term | |
   | R1.11 | Do not use different technical nouns for the same item. | kept | "webhook service" / "service" is the same name for one item; "server" used for one item | |
   | R1.12 | You can use verbs that you can include in a technical verb category. | not applicable | no technical verb in the text; "delete" and "approach" are rejected dictionary verbs (R1.1) | |
   | R1.13 | Do not use technical verbs as nouns. | not applicable | no technical verb in the text | |
   | R1.14 | Use American English spelling unless other official directives tell you differently. | kept | 0 British spellings in 47 tagged words | |
   | R2.1 | Write multi-word nouns of no more than three words. | kept | 8 multi-word nouns, max 2 words ("configuration file") | |
   | R2.2 | When a technical noun has more than three words, write it in full. ... | not applicable | no technical noun with more than three words | |
   | R3.1 | Only use the verb forms that are given in the dictionary. | kept | all verb forms in `spellings` or base form | |
   | R3.2 | Use only these verb forms and tenses of verbs: ... | kept | simple present and imperative only, 5 sentences | |
   | R3.3 | Use the past participle form as an adjective. | kept | "the power cable is connected" (L-001 I1) | |
   | R3.4 | Do not use auxiliary verbs to make complex verb constructions. | kept | 0 "have" + past participle in 5 sentences | |
   | R3.5 | Use the -ing form of a verb only as a technical noun or as a modifier in a technical noun. | kept | 0 -ing forms in 5 sentences | |
   | R3.6 | Use the active voice. In descriptive writing, you can use the passive voice only when the agent is unknown. | broken | "is read by the server": passive, agent known | R-001 |
   | R3.7 | Use an approved verb to describe an action, not a noun or other parts of speech. | kept | actions given as verbs: "removes", "send", "start" | |
   | R4.1 | Write short and clear sentences. | kept | 5 sentences; the one long sentence is cited under R5.1 (R-004) | |
   | R4.2 | Do not omit words or use contractions to make your sentences shorter. | kept | 0 contractions in 5 sentences | |
   | R4.3 | Use a vertical list for complex texts. | kept | 1 of 1 lists passes the STE list check | |
   | R4.4 | Use connecting words and connecting phrases to connect sentences that contain related topics. | kept | P-001 S1 and S2 have different topics; no missing connection | |
   | R4.5 | When applicable, use an article (the, a, an) or a demonstrative adjective (this, these) before a noun or a multi-word noun. | kept | articles before all countable nouns, e.g. "the queue", "a message" | |
   | R5.1 | Write short sentences. Use a maximum of 20 words in each sentence. | broken | procedural: max 28/20, average 16.0 (3 sentences) | R-004 |
   | R5.2 | Write only one instruction in each sentence unless two or more actions occur at the same time. | broken | L-001 I1 and I3 have 2 instructions each | R-003, R-005 |
   | R5.3 | Write instructions in the imperative (command) form. | kept | 3 of 3 instructions imperative, e.g. "Test the webhook" | |
   | R5.4 | When there is a condition that the reader must know about first, start the instruction with a descriptive statement. ... | kept | L-001 I3 starts with the "If ..." condition, divided by a comma | |
   | R5.5 | Write notes only to give information, not instructions. | not applicable | no notes | |
   | R6.1 | Give information gradually. | kept | P-001: one subject for each sentence (service; configuration file) | |
   | R6.2 | Use key words and key phrases to give your text a logical structure. | kept | key word "webhook" in the heading, P-001, and L-001 | |
   | R6.3 | Write short sentences. Use a maximum of 25 words in each sentence. | kept | descriptive: max 19/25, average 15.0 (2 sentences) | |
   | R6.4 | Use paragraphs to show related information. | kept | 1 descriptive paragraph, separate from the procedure | |
   | R6.5 | Make sure that each paragraph has only one topic. | kept | P-001 topic: the webhook service (judgment, see section 7) | |
   | R6.6 | Make sure that no paragraph has more than six sentences. | kept | P-001 has 2 sentences | |
   | R7.1 | Use an applicable word (for example, warning or caution) to identify the level of risk. | not applicable | no safety instruction | |
   | R7.2 | Start a safety instruction with a clear and accurate command or condition. | not applicable | no safety instruction | |
   | R7.3 | Give an explanation to show the risk or possible result. | not applicable | no safety instruction | |
   | R8.1 | You can use all standard English punctuation marks but not the semicolon (;). | broken | 1 semicolon in 5 sentences | R-002 |
   | R8.2 | Use hyphens (-) to connect words that are directly related. | not applicable | no word group that needs a hyphen | |
   | R8.3 | You can use parentheses: ... | not applicable | no parentheses in the text | |
   | R8.4 | In a vertical list, a colon (:) has the same effect on word count as a period and shows the end of a sentence. | not applicable | the list has no lead-in colon | |
   | R8.5 | When you put text in parentheses, it counts as one word in that sentence. | not applicable | no parentheses in the text | |
   | R8.6 | Count each of these elements as one word: ... | kept | "ten seconds" counted as one word (L-001 I3); headings counted as one word | |
   | R8.7 | Hyphenated words count as one word. | not applicable | no hyphenated words | |
   | R9.1 | Use a different sentence construction to write a sentence when a word-for-word replacement is not sufficient. | not applicable | the review does not replace words; no occasion for the permission | |
   | R9.2 | Use each approved word correctly. | kept | no word finding cites R9.2 | |
   | R9.3 | When you use two words together, do not make phrasal verbs. | kept | 0 phrasal verbs in 5 sentences ("make sure" is an approved entry) | |
   | R9.4 | When you select terminology or wording, always use a consistent style. | kept | one name for each item: webhook, service, server, queue | |

5. General Recommendations
   | Recommendation ID | Name | Verdict | Evidence or reason | Findings |
   |---|---|---|---|---|
   | GR-1 | The conjunction that | followed | "make sure that the power cable is connected" | |
   | GR-2 | The preposition with | followed | "with the command" = means or instrument | |
   | GR-3 | How to use pronouns | followed | "it" (P-001 S2) refers to "the configuration file" in the same sentence | |
   | GR-4 | The pronoun this | followed | no "this" in the text | |
   | GR-5 | False friends | followed | no false friends found | |
   | GR-6 | Latin abbreviations | followed | no Latin abbreviations | |
   | GR-7 | Inclusive language | followed | neutral language; "you" for the reader | |
   | GR-8 | Possessive form | followed | no possessive forms | |

6. Findings
   [W-001] R1.1 — "removes old entries" — P-001 S1, line 5
     Reason: "old" (adj) is a rejected STE100:9 dictionary word.
     Fix or alternatives: REMAINING, USED, EXPIRED (MCP alternatives).
   [W-002] R1.1 — "every hour" — P-001 S1, line 5
     Reason: "every" (adj) is a rejected STE100:9 dictionary word.
     Fix or alternatives: ALL, EACH, INTERVAL (MCP alternatives; STE example "AT INTERVALS OF ...").
   [W-003] R1.1 — "Approach the server rack" — L-001 I1, line 9
     Reason: "approach" (v) is a rejected STE100:9 dictionary word. Its R1.12 navigation example does not apply to this use.
     Fix or alternatives: GO NEAR (MCP alternative).
   [W-004] R1.1 — "Test the webhook" — L-001 I2, line 10
     Reason: "test" as a verb is a rejected STE100:9 dictionary word; TEST is approved only as a noun.
     Fix or alternatives: TEST (n), for example "do a test of".
   [W-005] R1.1 — "the command below" — L-001 I2, line 10
     Reason: "below" (adv) is rejected; BELOW is approved only as a preposition of physical position.
     Fix or alternatives: FOLLOW ("that follows"), THESE (MCP alternatives).
   [W-006] R1.1 — "within ten seconds" — L-001 I3, line 11
     Reason: "within" (prep) is a rejected STE100:9 dictionary word (function word).
     Fix or alternatives: IN, IN ... OR LESS, IN LESS THAN (MCP alternatives).
   [W-007] R1.1 — "delete the queue file" — L-001 I3, line 11
     Reason: "delete" (v) is a rejected STE100:9 dictionary word. There is no technical-verb entry; the R1.12 category example is not an entry.
     Fix or alternatives: ERASE, REMOVE (MCP alternatives).
   [R-001] R3.6 — "is read by the server" — P-001 S2, line 5
     Reason: passive voice with a known agent ("the server") in descriptive text.
     Fix or alternatives: active voice with "the server" as the subject.
   [R-002] R8.1 — "at startup; it contains" — P-001 S2, line 5
     Reason: semicolon.
     Fix or alternatives: write two sentences.
   [R-003] R5.2 — "Approach the server rack and make sure that the power cable is connected." — L-001 I1, line 9
     Reason: two instructions in one sentence; the actions do not occur at the same time.
     Fix or alternatives: one step for each instruction.
   [R-004] R5.1 — "If the webhook does not send a message within ten seconds" — L-001 I3, line 11
     Reason: 28 words in a procedural sentence (limit 20).
     Fix or alternatives: divide the sentence (for example, one step for each command).
   [R-005] R5.2 — "delete the queue file and start the service again" — L-001 I3, line 11
     Reason: two instructions in one sentence; the actions occur in sequence.
     Fix or alternatives: one step for each instruction.

7. Unresolved Issues
   - Possible technical nouns (TN?, no entry; a human must confirm each):
     webhook (5), description, queue (2), hour, configuration, file (2),
     server (2), address, retry, rack, power, cable, command, message,
     panel. Categories from the live R1.5 data are in the word table.
   - R6.5 (P-001): S1 is about the webhook service, S2 about the
     configuration file. The review judges one topic (the webhook
     service); a human can decide to divide the paragraph.
   - R4.3 (L-001): the list has no lead-in sentence; the heading "Procedure"
     introduces it. The colon requirement and the "connects to the text
     before the colon" requirement are judged not applicable.
   - MCP failures: none.
