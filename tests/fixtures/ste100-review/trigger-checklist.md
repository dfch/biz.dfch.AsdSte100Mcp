# Trigger checklist — `ste100-review` skill description (ACC-001)

Fixture record for REQ-001 / ACC-001 of `.specmgr/feat/feat-26-ste100-reviewer/README.md`
(Task 100.110). It records the result of a manual check of the `description` of
`.opencode/skill/ste100-review/SKILL.md` (`metadata.version` 1.0.0) against the ACC-001
phrase list. It is a reviewed record, not an automated eval; no eval scaffolding lives under
`.opencode/`.

## Method

For each phrase, read both skill descriptions as a harness skill router reads them, and
decide which skill the phrase routes to:

- **Routes to `ste100-review`**: the `ste100-review` description names the phrase (or its
  scenario) as a use case.
- **Stays with `ste100-rewrite`**: the `ste100-review` description does not claim the phrase,
  or explicitly sends it to `ste100-rewrite`, and the `ste100-rewrite` description names it.

## Description under check

```yaml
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
```

## Phrases that must route to `ste100-review`

| Phrase | Evidence in the `ste100-review` description | Result |
|---|---|---|
| review | "Review technical text or a document ..."; "asks to review" | PASS |
| check | "asks to review, check, audit, or assess text" | PASS |
| audit | "asks to review, check, audit, or assess text" | PASS |
| "does this conform" | `asks "does this conform to STE100?"`; "report which parts conform" | PASS |
| "is this STE" | `"is this STE?"` | PASS |

## Phrases that must stay with `ste100-rewrite`

| Phrase | Evidence | Result |
|---|---|---|
| rewrite | `ste100-review`: "Read-only: it never changes the text. To rewrite ... use the ste100-rewrite skill instead." `ste100-rewrite`: "Rewrite technical text ..."; `"rewrite this"` | PASS |
| de-slop | `ste100-review`: "To rewrite, de-slop, or make text readable, use the ste100-rewrite skill instead." `ste100-rewrite`: `"de-slop"` | PASS |
| make readable | `ste100-review`: "... or make text readable, use the ste100-rewrite skill instead." `ste100-rewrite`: `"make readable"` | PASS |

## Known overlap (resolved in Phase 130)

At the time of this check (Phase 100), the `ste100-rewrite` description (`metadata.version`
1.1.0) still says "Applies structural rules, vocabulary discipline, and a self-check pass".
The word "check" in "self-check" overlaps with the `check` trigger above. REQ-007 / Task
130.100 changes this text to "a mandatory final pass over the draft", so the rewrite
description has no review phrase (ACC-005). The `ste100-review` description routes `check`
explicitly, so the overlap does not change the results above.

## Result

8 of 8 phrases PASS. ACC-001 (description routing part) holds for `ste100-review` 1.0.0.
