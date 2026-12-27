---
classification: null
created: '2026-12-27T09:37:54.791+01:00'
id: 734ba349-8430-47d8-bfdc-9be519fd7f57
status: draft
type: txt
updated: '2026-12-27T09:37:54.791+01:00'
version: 1.0.0
---

# Vector-based word similarity: candidate extension for the ASD-STE100 tooling

Informational candidate note — **not a decision**. Nothing is committed; the
capability described here is unimplemented and unscheduled. Extracted
2026-12-27 from `doc/todo-plan-synonym.md` (an obsolete two-phase plan,
deleted after extraction) before that file was removed.

## Background: what exists today

- `word_fuzzy` — difflib fuzzy string matching (`Vocab.similar()`),
  unconditional registration. Renamed from `word_similar` in commit
  `52f5fed` (breaking rename) to free the `word_similar` name.
- `word_synonym` — true WordNet synonymy, shipped via the third library
  `biz-dfch-asdste100nlp` (bundles its own `nltk_data`; wraps the same
  `Vocab` instance as the other word tools). Note: the original plan had
  this as `Vocab.synonym()` inside `biz-dfch-asdste100vocab`; the
  implementation diverged into a separate library.
- Neither tool provides distributional similarity. That gap is the
  candidate idea preserved here.

## The candidate idea

A `word_similar` MCP tool: vector/embedding-based similarity, restricted so
the comparison universe is only the STE100 vocabulary (approved + rejected
entries), not the backend's full vector table.

Why vectors remain interesting even though `word_synonym` shipped: only
vector backends can restrict the comparison universe as an input constraint
(custom subset `Vectors` table + `most_similar`, or gensim's
`restrict_vocab` parameter). WordNet synsets can only be post-filtered
after the fact, never scoped as an input constraint.

## Backend findings from the original analysis (durable)

- `en_core_web_lg` (382MB, 342,918 unique 300-dim vectors) preferred over
  `en_core_web_md`: md shares only ~20,000 unique vectors across 684,830
  keys (hash collisions) — a real quality risk for a restricted ~2.5k-word
  STE100 comparison.
- gensim + `glove-wiki-gigaword-100` (~214MB total) is a viable lighter
  alternative; GloVe data frozen ~2014, similar vintage issue.
- Training vectors from STE100's own example sentences was rejected: the
  corpus (a few thousand words, one short sentence each) is orders of
  magnitude too small — noise, not signal. `spacy.Vectors` is a plain
  key→row→vector store; `.add()` stores supplied vectors, it does not
  compute them.
- Total weight ~460MB (spaCy library + lg model) — too heavy as a default
  dependency; the plan treated it as an optional extra with conditional
  tool registration.
- OOV failure modes differ and must be handled explicitly either way (STE100
  technical nouns will hit OOV often): spaCy silently returns a zero vector
  (`has_vector=False`) — dangerous, looks like a valid low score; gensim
  raises `KeyError`; WordNet returns `[]` (cleanest).
- Package-provisioning wrinkle: `en_core_web_lg` ships as a GitHub Releases
  wheel, not on PyPI; a direct-URL dependency may be rejected by PyPI/TestPyPI
  publish validation — fallback is "install `spacy` only, document a manual
  `python -m spacy download en_core_web_lg` step".
- Stale note from the plan: the "no Python 3.14 wheels" blocker no longer
  applies — the CI matrix is 3.11–3.13 (3.14 removed in `fa08285`).

## Architecture principle the plan established (still valid)

Domain logic belongs in a plain-Python library, not in the MCP repo:
non-LLM consumers (e.g. the `AsdSte100Lookup` CLI) must be able to use a
capability without the `mcp`/`typer`/`pydantic-settings` dependency tree;
the MCP repo stays a thin wrapper. Caveat: the synonym capability actually
landed in a third library (`biz-dfch-asdste100nlp`) rather than
`biz-dfch-asdste100vocab` — if vector similarity is ever pursued, first
decide which library hosts it (the nlp library is the natural home: its
WordNet data and `Nlp` wrapper already live there).

## Conditional-registration design (if pursued)

- Capability probe on the library side (`has_vector_backend() -> bool`, or a
  well-defined exception that distinguishes "not installed" from "no
  matches" — never a silent empty list).
- MCP side: plain undecorated function; `_lifespan` calls
  `mcp.add_tool(...)` only when the probe succeeds; on failure the tool is
  simply absent from `list_tools()`. `MCPServer` exposes public
  `add_tool`/`remove_tool`; tool enumeration is computed live per request,
  so tools added inside `_lifespan` are correctly reflected to clients.
- No `import spacy` anywhere in the MCP repo; the concern is fully contained
  in the hosting library.
- Tests: a registration-absence test with the probe mocked (runs in the
  default CI matrix, no spaCy needed); real-model tests gated to run locally
  only (e.g. skip when `GITHUB_ACTIONS` is set).

## Stale details in the deleted plan (do not trust without re-checking)

- CI matrix was written as 3.11–3.14; it is now 3.11–3.13.
- Pagination was to "reuse the existing wrapper, no new model"; the repo now
  has `tools/_pagination.py` (`paginate()`, `MaxResults`, `Offset`) and
  `models/paged_result.py` — a new paginated tool must build on those.
- Version references are outdated (vocab 0.8.0, MCP 1.0.0); current:
  `biz-dfch-asdste100vocab>=0.8.1`, `biz-dfch-asdste100nlp>=0.1.0`, MCP
  package 3.0.0.

## Updates

<!-- Newest entry first -->

### 2026-12-27 09:45:00.000Z - Created

Extracted from `doc/todo-plan-synonym.md` ahead of deleting that file;
preserves the unimplemented vector-similarity idea, the backend-comparison
findings, the architecture principle, and the conditional-registration
design. Informational — not a decision.
