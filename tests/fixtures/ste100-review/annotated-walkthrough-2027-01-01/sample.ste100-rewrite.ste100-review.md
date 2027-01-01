========== ASD-STE100 Review Report ==========

Text reviewed: /tmp/ste100-wt2/sample.ste100-rewrite.md
Blocks: 3 headings, 1 paragraph, 1 list, 0 tables, 1 untouchable block
Passages: 1 procedural, 1 descriptive, 0 mixed blocks; safety instructions: no
Annotation: issues — /tmp/ste100-wt2/sample.ste100-rewrite.ste100-review-annotated.md
Previous annotation: /tmp/ste100-wt2/sample.ste100-rewrite-annotated.md
Validation: complete

1. Summary
   Words: 37 permitted, 0 rejected, 0 unresolved word-table rows
   Word tags: 52 tags: 22 permitted, 5 technical, 25 possible technical,
     0 rejected, 0 unresolved, 0 borderline
   Rules: 40 kept, 0 broken, 13 not applicable of 53
   Recommendations: 8 followed, 0 not followed of 8
   STE lists: 1 correct, 0 not correct of 1 vertical list
   Delta (only with a previous annotation): 0 resolved, 25 still open, 0 new

2. Word Table
   | Base form | Part of speech | Meaning in text | Occurrences | Entry | Source | Verdict | Rule | Finding |
   |---|---|---|---|---|---|---|---|---|
   | webhook | n | HTTP callback of the service | 5 (H-001, P-001 S1, P-001 S3, L-001 I3, L-001 I5) | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (category 19) | — |
   | service | n | the software system that gives the webhook function | 3 (H-001, P-001 S1, L-001 I6) | Service (TN, TN7); service (TN, TN19) | CPRE:EN-202608; GOOGLE:2026 | permitted (TN) | R1.5, R1.6 | — |
   | description | n | section title | 1 (H-002) | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (category 15) | — |
   | remove | v | to take away (entries from the queue) | 1 ("removes") | REMOVE (v) | STE100:9 | permitted | R1.1, R1.4 ("REMOVES") | — |
   | expired | adj | more than the permitted life | 1 | EXPIRED (adj) | STE100:9 | permitted | R1.1 | — |
   | entry | n | a record in the queue | 1 ("entries") | ENTRY (n) | STE100:9 | permitted | R1.1 | — |
   | queue | n | list of waiting items | 3 (P-001 S1, L-001 I5, L-001 I6) | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (category 19) | — |
   | interval | n | gap in time | 1 ("intervals") | INTERVAL (n) | STE100:9 | permitted | R1.1 | — |
   | server | n | computer that runs the service | 2 (P-001 S2, L-001 I1) | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (category 19) | — |
   | read | v | to get information electronically | 1 ("reads") | READ (v) | STE100:9 | permitted | R1.1, R1.4 ("READS") | — |
   | configuration | n | settings (in "configuration file") | 2 (P-001 S2, S3) | Configuration (TN, TN7) — meaning does not match (see Notes) | CPRE:EN-202608 | permitted, possible technical noun (TN?) | R1.5 (categories 7, 19) | — |
   | file | n | computer file | 4 (P-001 S2, S3, L-001 I5, I6) | file (v, rejected) only; no noun entry | STE100:9 (verb) | permitted, possible technical noun (TN?) | R1.5 (category 19), R1.6 | — |
   | startup | n | start of the server | 1 | startup (TN, TN19) | GOOGLE:2026 | permitted (TN) | R1.5 | — |
   | contain | v | to have in it | 1 ("contains") | CONTAIN (v) | STE100:9 | permitted | R1.1, R1.4 ("CONTAINS") | — |
   | address | n | network address | 1 | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (category 19) | — |
   | retry | n | repeated attempt (in "retry limit") | 1 | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (category 19) | — |
   | limit | n | maximum number | 1 | LIMIT (n) | STE100:9 | permitted | R1.1 | — |
   | procedure | n | steps in a sequence (section title) | 1 (H-003) | PROCEDURE (n) | STE100:9 | permitted | R1.1 | — |
   | go | v | to move to (near the rack) | 1 | GO (v) | STE100:9 | permitted | R1.1 | — |
   | rack | n | equipment frame | 1 | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (categories 1, 3) | — |
   | make sure | v | to verify | 1 | MAKE SURE (v) | STE100:9 | permitted | R1.1 | — |
   | power | n | electrical power (in "power cable") | 1 | power (v, rejected) only; no noun entry | STE100:9 (verb) | permitted, possible technical noun (TN?) | R1.5 (categories 6, 7), R1.6 | — |
   | cable | n | electrical cable | 1 | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (category 1) | — |
   | connect | v | past participle as adjective ("is connected") | 1 | CONNECT (v) | STE100:9 | permitted | R1.1, R1.4 ("CONNECTED"), R3.3 | — |
   | do | v | to complete (a test) | 1 (L-001 I3) | DO (v), meaning 1 | STE100:9 | permitted | R1.1 | — |
   | test | n | the test procedure; modifier in "test button" | 2 (L-001 I3, I4) | TEST (n) | STE100:9 | permitted | R1.1 | — |
   | command | n | CLI command | 1 | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (category 19) | — |
   | follow | v | to come after | 1 ("follows") | FOLLOW (v) | STE100:9 | permitted | R1.1, R1.4 ("FOLLOWS") | — |
   | push | v | to apply a force to (a button) | 1 | PUSH (v) | STE100:9 | permitted | R1.1 | — |
   | button | n | mechanical button | 1 | button (TN) | GOOGLE:2026 | permitted (TN) | R1.5 (category 1) | — |
   | panel | n | equipment panel | 1 | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (categories 1, 2) | — |
   | send | v | to cause to go (a message) | 1 | SEND (v) | STE100:9 | permitted | R1.1 | — |
   | message | n | data that the webhook sends | 1 | no entry | no entry | permitted, possible technical noun (TN?) | R1.5 (category 19) | — |
   | less | adj | of smaller value ("in ten seconds or less") | 1 | LESS (adj) | STE100:9 | permitted | R1.1 | — |
   | erase | v | to remove data from a medium | 2 ("erase", "erased") | ERASE (v) | STE100:9 | permitted | R1.1, R1.4 ("ERASED") | — |
   | start | v | to begin an operation | 1 | START (v) | STE100:9 | permitted | R1.1 | — |
   | again | adv | one more occurrence | 1 | AGAIN (adv) | STE100:9 | permitted | R1.1 | — |

   Function words: 17 confirmed in batch (the, a, of, from, at, on, in,
     near, with, and, or, that, if, you, be/is, do/does, not); rejected
     function words as rows: none.
   Notes:
   - Technical-word entries with another type (cannot justify a use; the
     STE100:9 dictionary entry decides): THE (art, EARS:2011, TV4), IF
     (conj, EARS:2011, TV4; conj, GOOGLE:2026), WITH (prep, GOOGLE:2026).
   - "configuration": the only entry (TN, CPRE:EN-202608) has a
     configuration-management meaning that does not match "configuration
     file". The use is judged as a noun with no matching entry (TN?).
   R1.12 notes: none

3. Annotated Text
   File: /tmp/ste100-wt2/sample.ste100-rewrite.ste100-review-annotated.md
   | Block | Lines | Type | Sentences | Rejected | Unresolved | Possible technical | Verdict | Delta |
   |---|---|---|---|---|---|---|---|---|
   | H-001 | 1–1 | HEADING | 1 | 0 | 0 | 1 | ok | unchanged text: 1 still open |
   | H-002 | 3–3 | HEADING | 1 | 0 | 0 | 1 | ok | unchanged text: 1 still open |
   | P-001 | 5–5 | DESCRIPTIVE | 3 | 0 | 0 | 10 | ok | unchanged text: 10 still open |
   | H-003 | 7–7 | HEADING | 1 | 0 | 0 | 0 | ok | unchanged text: 0 still open |
   | L-001 | 9–14 | PROCEDURAL | 6 | 0 | 0 | 13 | ok | unchanged text: 13 still open |
   | U-001 | 16–18 | UNTOUCHABLE | 0 | 0 | 0 | 0 | ok | unchanged text: 0 still open |

4. Rule Matrix
   | Rule ID | Name (from rules_overview) | Verdict | Evidence or reason | Findings |
   |---|---|---|---|---|
   | R1.1 | Use words that are: Approved in the dictionary; Technical nouns; Technical verbs. | kept | 37 word-table rows, 0 rejected | |
   | R1.2 | Use approved words from the dictionary only as the specified part of speech. | kept | e.g. "test" only as a noun ("Do a test of the webhook") | |
   | R1.3 | Use approved words only with their approved meanings. | kept | e.g. "erase" = "to remove data from a medium" (L-001 I5) | |
   | R1.4 | Use only the approved forms of verbs and adjectives. | kept | every inflected verb form is in `spellings`: removes, reads, contains, connected, follows, erased | |
   | R1.5 | You can use words that you can include in a technical noun category. | kept | permission used correctly: "button" (TN, category 1); 25 TN? tags (14 word-table rows) listed in section 7 | |
   | R1.6 | Use a word that is not approved in the dictionary, only when it is a technical noun or part of a technical noun. | kept | "service", "file", "power" (rejected as verbs) are used only as nouns | |
   | R1.7 | Do not use words that are technical nouns as verbs. | kept | 0 technical nouns used as verbs in 52 tags | |
   | R1.8 | Use technical nouns that are approved in your company, industry, or subject field. | kept | subject-field nouns: webhook, queue, server | |
   | R1.9 | When you must select a technical noun, use one which is short and easy to understand. | kept | longest technical noun has 2 words | |
   | R1.10 | Do not use regional, slang, or jargon words as technical nouns. | kept | no regional or slang nouns | |
   | R1.11 | Do not use different technical nouns for the same item. | kept | one name for each item: "configuration file" (2), "queue file" (2), "service" (3) | |
   | R1.12 | You can use verbs that you can include in a technical verb category. | not applicable | no technical verb in the text; all verbs are dictionary verbs | |
   | R1.13 | Do not use technical verbs as nouns. | not applicable | no technical verb in the text | |
   | R1.14 | Use American English spelling unless other official directives tell you differently. | kept | 0 British spellings in 52 tagged words | |
   | R2.1 | Write multi-word nouns of no more than three words. | kept | max 2 words ("configuration file") | |
   | R2.2 | When a technical noun has more than three words, write it in full. ... | not applicable | no technical noun with more than three words | |
   | R3.1 | Only use the verb forms that are given in the dictionary. | kept | all verb forms in `spellings` or base form | |
   | R3.2 | Use only these verb forms and tenses of verbs: ... | kept | simple present, simple past ("erased"), imperative; 9 sentences | |
   | R3.3 | Use the past participle form as an adjective. | kept | "the power cable is connected" (L-001 I2) | |
   | R3.4 | Do not use auxiliary verbs to make complex verb constructions. | kept | 0 "have" + past participle in 9 sentences | |
   | R3.5 | Use the -ing form of a verb only as a technical noun or as a modifier in a technical noun. | kept | 0 -ing forms in 9 sentences | |
   | R3.6 | Use the active voice. ... | kept | 0 passive verb groups in 9 sentences | |
   | R3.7 | Use an approved verb to describe an action, not a noun or other parts of speech. | kept | actions given as verbs, e.g. "erase", "push"; "Do a test" uses the approved noun TEST | |
   | R4.1 | Write short and clear sentences. | kept | max 16 words, 9 sentences | |
   | R4.2 | Do not omit words or use contractions to make your sentences shorter. | kept | 0 contractions in 9 sentences | |
   | R4.3 | Use a vertical list for complex texts. | kept | 1 of 1 lists passes the STE list check | |
   | R4.4 | Use connecting words and connecting phrases to connect sentences that contain related topics. | kept | P-001 S3 continues S2 with the key phrase "the configuration file" (judgment, see section 7) | |
   | R4.5 | When applicable, use an article (the, a, an) or a demonstrative adjective (this, these) before a noun or a multi-word noun. | kept | articles before all countable nouns, e.g. "a test", "the queue file" | |
   | R5.1 | Write short sentences. Use a maximum of 20 words in each sentence. | kept | procedural: max 16/20, average 9.5 (6 sentences) | |
   | R5.2 | Write only one instruction in each sentence unless two or more actions occur at the same time. | kept | 6 of 6 items have 1 instruction | |
   | R5.3 | Write instructions in the imperative (command) form. | kept | 6 of 6 instructions imperative | |
   | R5.4 | When there is a condition that the reader must know about first, start the instruction with a descriptive statement. ... | kept | L-001 I5 and I6 start with "If ...", divided by a comma | |
   | R5.5 | Write notes only to give information, not instructions. | not applicable | no notes | |
   | R6.1 | Give information gradually. | kept | P-001: one fact for each sentence (3 sentences) | |
   | R6.2 | Use key words and key phrases to give your text a logical structure. | kept | key phrase "the configuration file" in S2 and S3 | |
   | R6.3 | Write short sentences. Use a maximum of 25 words in each sentence. | kept | descriptive: max 13/25, average 10.7 (3 sentences) | |
   | R6.4 | Use paragraphs to show related information. | kept | 1 descriptive paragraph, separate from the procedure | |
   | R6.5 | Make sure that each paragraph has only one topic. | kept | P-001 topic: the webhook service and its configuration | |
   | R6.6 | Make sure that no paragraph has more than six sentences. | kept | P-001 has 3 sentences | |
   | R7.1 | Use an applicable word (for example, warning or caution) to identify the level of risk. | not applicable | no safety instruction | |
   | R7.2 | Start a safety instruction with a clear and accurate command or condition. | not applicable | no safety instruction | |
   | R7.3 | Give an explanation to show the risk or possible result. | not applicable | no safety instruction | |
   | R8.1 | You can use all standard English punctuation marks but not the semicolon (;). | kept | 0 semicolons in 9 sentences | |
   | R8.2 | Use hyphens (-) to connect words that are directly related. | not applicable | no word group that needs a hyphen | |
   | R8.3 | You can use parentheses: ... | not applicable | no parentheses in the text | |
   | R8.4 | In a vertical list, a colon (:) has the same effect on word count as a period and shows the end of a sentence. | not applicable | the list has no lead-in colon | |
   | R8.5 | When you put text in parentheses, it counts as one word in that sentence. | not applicable | no parentheses in the text | |
   | R8.6 | Count each of these elements as one word: ... | kept | "1 hour" (P-001 S1) and "ten seconds" (L-001 I5) counted as one word | |
   | R8.7 | Hyphenated words count as one word. | not applicable | no hyphenated words | |
   | R9.1 | Use a different sentence construction to write a sentence when a word-for-word replacement is not sufficient. | not applicable | the current text has no word that needs a replacement; no occasion for the permission | |
   | R9.2 | Use each approved word correctly. | kept | no word finding | |
   | R9.3 | When you use two words together, do not make phrasal verbs. | kept | 0 phrasal verbs; "go near" is the MCP alternative of "approach" (GO v + NEAR prep) | |
   | R9.4 | When you select terminology or wording, always use a consistent style. | kept | "remove" for queue entries, "erase" for the file: one verb for each meaning | |

5. General Recommendations
   | Recommendation ID | Name | Verdict | Evidence or reason | Findings |
   |---|---|---|---|---|
   | GR-1 | The conjunction that | followed | "Make sure that the power cable is connected" | |
   | GR-2 | The preposition with | followed | "with the command" = means or instrument | |
   | GR-3 | How to use pronouns | followed | no "it"; "you" = the reader | |
   | GR-4 | The pronoun this | followed | no "this" in the text | |
   | GR-5 | False friends | followed | no false friends found | |
   | GR-6 | Latin abbreviations | followed | no Latin abbreviations | |
   | GR-7 | Inclusive language | followed | neutral language | |
   | GR-8 | Possessive form | followed | no possessive forms | |

6. Findings
   none

7. Unresolved Issues
   - Possible technical nouns (TN?, no entry; a human must confirm each):
     webhook (5), description, queue (3), server (2), configuration (2),
     file (4), address, retry, rack, power, cable, command, message, panel.
     These are the 25 "still open" delta items.
   - R4.4 (P-001 S2–S3): S3 has no connecting word; the review judges the
     repeated key phrase "the configuration file" as sufficient.
   - L-001 I3 and I4: a human must confirm that "Do a test of the webhook
     with the command that follows" and "Push the test button on the
     panel" are two separate actions (in the source text, the button push
     was part of the condition of step 3).
   - R4.3 (L-001): the list has no lead-in sentence; the colon requirement
     is judged not applicable.
   - MCP failures: none.
