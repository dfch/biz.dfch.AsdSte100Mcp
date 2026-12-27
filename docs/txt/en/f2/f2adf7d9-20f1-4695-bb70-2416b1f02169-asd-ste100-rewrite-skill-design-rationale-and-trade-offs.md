---
classification: null
created: '2026-12-27T09:43:51.681+01:00'
id: f2adf7d9-20f1-4695-bb70-2416b1f02169
status: draft
type: txt
updated: '2026-12-27T09:43:51.681+01:00'
version: 1.0.0
---

# ASD-STE100 rewrite skill: design rationale and trade-offs

Informational note — **not a decision**. Extracted 2026-12-27 from
`doc/ste100-skill-agent-design-plan.md` (deleted after extraction) before
removing that file. It preserves the design rationale for two artifacts that
live in `doc/` and are **not deployed anywhere yet**:

- `doc/ste100-skill.md` — the `ste100-rewrite` skill (required artifact;
  self-contained rewriting guide + full rule catalog + execution protocol)
- `doc/ste100-agent.md` — the `ste100-rewrite` subagent template (optional
  artifact; isolated strict-mode pipeline)

The operational content of the deleted plan is fully materialized in those
two files; this note keeps only what existed nowhere else: deployment
targets, trade-off reasoning, and the comparison with the inspiration
project.

## Deployment targets (from the plan's File Locations section)

- Skill: `~/.config/opencode/skill/ste100-rewrite/SKILL.md` (global) or
  `.opencode/skill/ste100-rewrite/SKILL.md` (project-local). Auto-discovered
  by OpenCode's skill loader (scans `**/SKILL.md` under configured skill
  paths); no `AGENTS.md` or `opencode.json` entry required beyond the
  default scan.
- Subagent: `~/.config/opencode/agent/ste100-rewrite.md` (global) or
  `.opencode/agent/ste100-rewrite.md` (project-local). Invoked only
  explicitly via the `task` tool (`subagent_type: "ste100-rewrite"`), never
  automatically.
- The two are **independent artifacts in separate directory trees** —
  OpenCode has no mechanism that auto-invokes an agent file just because it
  sits next to a skill.

## Trade-offs behind the skill's shape

### Batch `rules_overview` + lazy `word_find` (instead of loading everything)

- `rules_overview(type_="rule", brief=False)` for the 53 numbered rules =
  one manageable payload per session. Filtering on `type_="rule"` also
  excludes the 9 `GR-*` recommendations and the 4 `*.0` informational blocks
  (`R4.0`, `R6.0`, `R7.0`, `R8.0`) from the citation cache, so the
  compliance report never mislabels a recommendation or section-intro text
  as a violated rule.
- Loading only flagged words via `word_find()` = O(V) where V = violations
  found (rarely > 20). No expensive full-vocab dump (2,562 entries, many
  irrelevant). Note: `word_find()` returns a **list** per term (one entry
  per part of speech/meaning) — matching must be on part of speech, never
  "take the first entry".
- `word_fuzzy()` fallback when `word_find()` returns nothing = handles
  domain jargon absent from the standard vocabulary. An empty `word_find()`
  result is also the expected, non-error outcome for generic AI-slop filler
  (`leverage`, `robust`, ...) already handled by the static substitution
  table — it does not by itself mean escalation.

### Why pragmatic mode exists at all

SimpleEnglish proved that structural rules alone (sentence limits, active
voice, condition-first, no banned modals) achieve ~73% fewer violations with
no vocabulary or MCP tool calls. Pragmatic mode delivers that result
instantly — zero MCP latency, zero rate concerns. Strict mode is opt-in when
authoritative citations must back every claim (audits, certification prep).

### Why not load all 2,562 vocabulary entries into prompt context

Expensive and unnecessary: the skill only rewrites words it **already
flagged** as violations from the slop table or structural analysis;
`word_find()` on those specific words gives authoritative approved/rejected
status + alternatives in one call per word.

## Comparison with AminBlg/SimpleEnglish

| | SimpleEnglish (prompt-only) | This approach (skill + MCP, optional subagent) |
|---|---|---|
| Rule accuracy | Paraphrased; agents invent rule IDs | `rules_overview(type_="rule")` → real IDs (53), no hallucination |
| Vocabulary truth | Partial known-rulings table (~40 entries) | Full live Issue 9 dictionary via MCP (2,562 entries) |
| Alternatives discovery | Static substitution table | `word_find()` returns approved alternatives dynamically (list per part of speech) |
| Self-updating | Manual file edits for new standard issues | MCP server always serves current data |
| Zero-latency mode | Yes (prompt only) | Pragmatic mode is prompt-only with the same pattern |
| Benchmark data | 72.9% fewer violations on 6 models | Not yet benchmarked — SimpleEnglish's eval harness can be reused |

## References

- [ASD-STE100 Issue 9 (2025)](https://www.asd-ste100.org/) — official
  standard; free download available
- [AminBlg/SimpleEnglish](https://github.com/AminBlg/SimpleEnglish) —
  open-source skill that inspired the classification-first,
  structural-rules-only approach and provided the benchmark data
- ASD-STE100 MCP Server (`biz.dfch.AsdSte100Mcp`) — live vocabulary +
  ruleset tools powering strict mode

## Updates

<!-- Newest entry first -->

### 2026-12-27 09:50:00.000Z - Created

Extracted from `doc/ste100-skill-agent-design-plan.md` ahead of deleting
that file; preserves the deployment targets, the trade-off reasoning, and
the SimpleEnglish comparison. Informational — not a decision.
