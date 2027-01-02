# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [3.4.0] - 2027-01-02

### Added

- ASD-STE100 annotated text (issue #43). `/ste100-review` now also gives
  an annotated text: for each heading, paragraph, list, and table, the
  original first, then a tag for each word (permitted, technical, possible
  technical, rejected, unresolved, borderline), a line for each sentence
  (instruction or statement, active or passive voice, verb form, word
  count against the limit), the rules that the block keeps or breaks, and
  for each vertical list an STE list check against the live R4.3 rule
  text. The annotation is the source of the word table and the counts, so
  the counts are exact. For a file `<name>.md`, the review writes
  `<name>.ste100-review.md` and `<name>.ste100-review-annotated.md` next to it.
  New flags: `--annotate issues|full|off` (default `issues`) and
  `--previous <annotation>`, which compares with a previous annotation
  and shows what is resolved, still open, and new.
- `/ste100-rewrite` writes `<name>.ste100-rewrite.md` and
  `<name>.ste100-rewrite-annotated.md` (the annotation of its own
  result, with the source, the rewritten text, and the changes for each
  block). It is labeled a self-evaluation; check it with
  `/ste100-review <name>.ste100-rewrite.md --previous
  <name>.ste100-rewrite-annotated.md`. New flag: `--annotate`.

### Changed

- `/ste100-rewrite` no longer writes the rewritten text back into the
  source file. It shows the diff and writes the new files next to the
  source. `/ste100-review` writes its files without a question; both
  commands ask before they overwrite a file. Skills: `ste100-review`
  1.1.0, `ste100-rewrite` 1.3.0.
- Review and rewrite verdicts: a word that the R1.5 or R1.12 rule text
  only names in a category list or an example (for example `delete`) no
  longer overrides its rejected dictionary entry; a rule that gives a
  permission is never broken because the text does not use it; R1.4 applies
  to verbs and adjectives only (a regular plural noun is permitted); "be",
  "have", and "do" as main verbs are content words; when the alternatives
  of a rejected word give different meanings and the text does not show
  which one is intended, the rewrite does not choose one but defers it to
  you.
- Release process: the merge gate is a reply to the operator, never a
  merge on GitHub. Every GitHub merge method breaks the fast-forward
  invariant between `main` and `dev`, and a "Require linear history" rule
  on `main` cannot prevent it (it also rejects the `pr-merge` fast-forward,
  because `dev` carries feature-PR merge commits). The release SOP (Step 6)
  now states this and gives the repair procedure for a release PR merged
  on GitHub (used for v3.3.2). The `/release` command and the
  `release-process` skill (1.1.0) ask for the go-ahead as a reply and know
  the repair; the `precheck` and `pr-merge` error messages point to it.

## [3.3.2] - 2026-12-31

### Fixed

- Environment variable docs (issue #27): README, AGENTS.md, `server.json`
  (the MCP Registry manifest), and the `settings.py`/`cli.py` docstrings
  still named the variables from before the `Settings` field rename, which
  the server does not read: `ASDSTE100_MCP_FILES`,
  `ASDSTE100_MCP_USE_STE100`, `ASDSTE100_MCP_USE_STE100_TECHNICAL_WORDS`,
  and `ASDSTE100_MCP_USE_STE100_RULES`. They now name
  `ASDSTE100_MCP_VOCAB_FILES`, `ASDSTE100_MCP_USE_ASDSTE100_VOCAB`,
  `ASDSTE100_MCP_USE_ASDSTE100_TECHNICAL_WORDS`, and
  `ASDSTE100_MCP_USE_ASDSTE100_RULES`. The old names are not read and have
  no fallback: if you set an old name, rename it.
  A new test fails when one of these documents names a variable that the
  server does not read.
- `ASDSTE100_MCP_VOCAB_FILES` and `ASDSTE100_MCP_RULES_FILES` now accept
  what the docs always described: paths separated by `:` (`;` on Windows).
  Before, the server only accepted a JSON list, and a documented value such
  as `ASDSTE100_MCP_RULES_FILES=/data/custom_rules.json` stopped it at
  startup with a `SettingsError`. A JSON list still works.
- `scripts/release.sh bump`: the `uv.lock` check no longer prints
  `grep: warning: + at start of expression` (an unescaped `^+` in an
  extended regex), and it now compares the old and new versions as fixed
  strings, so the `.` in a version no longer matches any character.

## [3.3.1] - 2026-12-31

### Fixed

- `word_synonym` failed with `LookupError: Resource 'wordnet' not found`
  on fresh installs: they resolve `nltk` 3.10.4, which refuses the WordNet
  data that `biz-dfch-asdste100nlp` 0.1.0 bundles (hardlinked or
  group-writable files). `biz-dfch-asdste100nlp` 0.1.1 reads a private copy
  of the data when needed (in `~/.cache/biz-dfch-asdste100nlp/`).

### Security

- Raise the `mcp` floor to `>=2.2.0` (GHSA-qx49-fqc8-xw99,
  GHSA-w4fh-qvv9-3v23, GHSA-5h93-6whr-6q8j, GHSA-rwrf-2pqf-9j8j,
  GHSA-84m7-p3x7-pcfv).
- Lock patched versions of vulnerable dependencies: `mcp` 2.4.1, `pyjwt`
  2.15.1, `httpx2`/`httpcore2` 2.18.4, `opentelemetry-api` 1.46.2,
  `cryptography` 51.0.1, `certifi` 2026.11.20, `urllib3` 2.8.1, `docutils`
  0.23.2, `uv` 0.14.0, `pylint` 4.2.1, `setuptools` 84.2.1.
- Raise the `biz-dfch-asdste100nlp` floor to `>=0.1.1` and lock `nltk`
  3.10.4 (50 security advisories in `nltk` <= 3.10.3).

## [3.3.0] - 2026-12-31

### Added

- ASD-STE100 reviewer (issue #26): the `ste100-review` skill
  (`.opencode/skill/ste100-review/SKILL.md`, 1.0.0) reports which parts of
  a text conform to ASD-STE100 Issue 9 and why — a verdict with a rule
  citation and the entry `source` for each word in scope, a verdict (kept,
  broken, not applicable) for each rule that `rules_overview(type_="rule")`
  returns, and followed / not followed for each general recommendation,
  with one finding format (`W-`/`R-`/`G-` IDs, rule ID, quoted span,
  location, reason, fix). Read-only; vocabulary-agnostic (dictionary vs
  technical word by `source` and `type_`).
- `ste100-review` subagent (`.opencode/agent/ste100-review.md`) — runs the
  review in an isolated, read-only context and returns the full report
  verbatim.
- `/ste100-review` command (`.opencode/command/ste100-review.md`) — reviews
  inline text or files; delegates to the subagent when it is installed,
  otherwise runs the skill; relays the report verbatim and offers to save
  it to a file.
- `/ste100-rewrite` command (`.opencode/command/ste100-rewrite.md`) —
  rewrites inline text or a file with the `ste100-rewrite` skill in the
  main session; strict by default, `--pragmatic`, `--review-input <path>`
  (an error together with `--pragmatic`); a diff and confirmation before
  any write-back.
- Review input for the rewrite: the `ste100-rewrite` skill, subagent, and
  command accept a `ste100-review` report or a free-form review, re-check
  each finding against the text and the MCP data, and report one
  disposition per finding (fixed, kept-with-reason, not reproducible,
  deferred to human). The agent harness bundle now carries eight files.

### Changed

- `ste100-rewrite` skill 1.2.0: CHECK mode defers to the `ste100-review`
  skill (with a fallback when it is not installed); the "audit" wording
  moved to the reviewer; technical-word citations are R1.5/R1.6/R1.8
  (nouns) and R1.12 (verbs).
- `ste100-rewrite` skill and subagent Step 2b (vocabulary scan) use the
  reviewer's lookup rules — base form and `spellings`, multi-word phrases
  first, `word_find_many`, dictionary vs technical word, precedence by
  meaning — so a rewrite re-check agrees with a review. A technical noun or
  verb whose meaning and category match the use takes precedence over a
  rejected dictionary word, and the review adds an R1.12 note when an
  approved dictionary verb gives the same instruction.

### Fixed

- The MCP `initialize` response now reports the installed
  `biz-dfch-asdste100mcp` distribution version in `serverInfo.version`
  instead of an empty value (issue #23); the package's `__version__` is
  used only when distribution metadata is unavailable.

## [3.2.0] - 2026-12-28

### Added

- `release-process` skill (`.opencode/skill/release-process/SKILL.md`) —
  the model-invoked counterpart of the `/release` command (issue #14):
  when to use the release procedure, stage semantics, gate meanings,
  failure triage, and pointers to the SOP/script/command; the agent
  harness bundle now carries four files.
- `publish-wait` approval-gate surfacing (`scripts/release.sh`) —
  issue #16: while a publication run waits on a publish environment's
  required reviewers, the wait detects the pending deployment(s)
  (GET-only `gh api` query, fail-open) and prints the pending
  environment(s), reviewers, can-approve flag, and approval URL; a
  timeout with the gate outstanding names them plus the re-run remedy.
  Detection and surfacing only — the script never auto-approves. The
  release SOP step 8 documents the gate and the manual approval remedy.

## [3.1.0] - 2026-12-27

### Added

- Agent harness bundle mechanism: the `asdste100-mcp harness-bundle` CLI
  command generates `src/biz/dfch/asdste100mcp/data/harness_bundle.json`
  (deterministic, committed package-data `data/*.json`) from the canonical
  `.opencode/{agent,command,skill}/` markdown tree, which now carries the
  `ste100-rewrite` skill (`.opencode/skill/ste100-rewrite/SKILL.md`) and the
  `ste100-rewrite` subagent (`.opencode/agent/ste100-rewrite.md`).
- `asdste100://harness-bundle` MCP resource (`application/json`) — serves the
  packaged harness bundle; its `instructions` field is the complete
  agent-driven install protocol (byte-exact writes, sha256 skip/ask/verify,
  per-file report, never touches `opencode.json`). New
  `resources/harness_bundle.py`, registered in `resources/__init__.py`.
- Drift guards for the bundle: the `asdste100-harness-bundle` pre-commit hook
  (first `.pre-commit-config.yaml` for this repo) and a CI parity check on the
  3.13 matrix leg; `pre-commit` added to the `dev` extra.
- Release machinery: the staged `scripts/release.sh` (idempotent stages —
  resolve, precheck, bump, changelog, commit-push, pr-create, pr-merge,
  tag-push, publish-wait, release-notes, status, and the `all` chain —
  with `--dry-run` and a fake-`gh` test suite), the `/release` OpenCode
  command (ships in the agent harness bundle), and the release SOP (the
  repository's first `sop` document, under `docs/sop/en/`). The release
  commit is exactly three files: `pyproject.toml`, `uv.lock`, and
  `CHANGELOG.md`.
- README.md: new "Protocol negotiation (MCP eras)" and "OpenCode auto-negotiation
  caveat" sections — OpenCode auto-negotiation defect context and the
  `protocol: "legacy"` workaround.

### Changed

- The default Python version for local development is now 3.14 (pinned via
  `.python-version`), and the CI test matrix was extended to cover Python
  3.11, 3.12, 3.13, and 3.14. `requires-python` remains `>=3.11`.

### Fixed

- CI: duplicate Lint/Test runs on open pull requests — push runs are now
  restricted to `dev`/`main`, and a concurrency group keyed on workflow +
  head/ref short name (with `cancel-in-progress: true`) cancels superseded
  runs.

### Doc

- README: lead with OpenCode; replace `Claude Desktop` with `Claude Code`
  in the MCP host examples.
- CONTRIBUTING.md: close the unclosed bash code fence in the venv-setup
  block; update prerequisites to the Python 3.14 default.
- AGENTS.md: expand architecture and workflow documentation (server
  internals, resources, release chain, Common Tasks checklist, Git &
  Commits section) and sync the CI-trigger description with the new
  `ci.yml`.

## [3.0.0] - 2026-08-02

### Added

- `word_find_many` tool — exact-match search for multiple terms in a single
  call. Accepts a list of 1-25 terms and returns one `WordFindEntry`
  (`term` + `results`) per input term, in the same order as the input, so
  a term matching zero, one, or several vocabulary entries is always
  represented positionally rather than as a flattened, ambiguous list.
  New `models/word_find_entry.py` (`WordFindEntry` model) and
  `tools/words/word_find_many.py`, registered in `tools/words/__init__.py`.
- `asdste100://version` MCP resource — installed version numbers of the MCP
  server itself (`biz-dfch-asdste100mcp`) and its three data-backing
  libraries: `biz-dfch-asdste100vocab`, `biz-dfch-asdste100rules`, and
  `biz-dfch-asdste100nlp`. Backed by `importlib.metadata.version()`; no
  network calls. New `models/version_info.py` (`VersionInfo` model) and
  `resources/version.py`, registered in `resources/__init__.py`.
- MCP resource support, in addition to tools:
  - `asdste100://rules/toc` — table-of-contents outline of the ruleset (mirrors
    the `rules_toc` tool with no `section` filter).
  - `asdste100://rules/rule/{id_}` — a single rule/recommendation/information
    item by exact id, e.g. `asdste100://rules/rule/R1.1` (mirrors the
    `rules_find` tool).
  - New `resources/` package (mirroring the existing `tools/` package
    structure), with a `rules/` sub-package for the rules resources;
    registered in `server.py` alongside the existing `tools` import.
  - `tests/resources/rules/` — unit tests for both resource functions.

### Changed

- **Breaking**: Renamed the `Settings` fields `files`, `use_ste100`,
  `use_ste100_technical_words`, and `use_ste100_rules` to `vocab_files`,
  `use_asdste100_vocab`, `use_asdste100_technical_words`, and
  `use_asdste100_rules` respectively (`settings.py`). Because
  `Settings.model_config` derives environment variable names from the
  field name under the `ASDSTE100_MCP_` prefix, this also renames the
  corresponding environment variables: `ASDSTE100_MCP_FILES` →
  `ASDSTE100_MCP_VOCAB_FILES`, `ASDSTE100_MCP_USE_STE100` →
  `ASDSTE100_MCP_USE_ASDSTE100_VOCAB`,
  `ASDSTE100_MCP_USE_STE100_TECHNICAL_WORDS` →
  `ASDSTE100_MCP_USE_ASDSTE100_TECHNICAL_WORDS`, and
  `ASDSTE100_MCP_USE_STE100_RULES` → `ASDSTE100_MCP_USE_ASDSTE100_RULES`.
  Update any `.env` file, shell environment, or deployment config that
  sets these variables under their previous names. `server.py`'s lifespan
  function and `tests/settings/test_factory.py` were updated accordingly.
- Bumped the `biz-dfch-asdste100vocab` runtime dependency from `>=0.8.0`
  to `>=0.8.1`.
- Updated README.md wording in the Authentication section to mention
  resources alongside tools, and added a note about the MCP Inspector
  sometimes failing to connect over `stdio` (use `sse` instead).

## [2.0.0] - 2026-08-02

### Added

- New `word_synonym` read-only tool backed by the `biz-dfch-asdste100nlp`
  library's `Nlp` class: looks up WordNet synsets for a word and cross-
  references their lemma names against the ASD-STE100 Issue 9 vocabulary,
  returning approved/rejected entries that are synonyms of the input word.
  Registered in `tools/words/word_synonym.py`, following the same
  structure as `word_find`/`word_fuzzy`; the shared `Nlp` instance is
  created in `server.py`'s lifespan (`_nlp`/`_get_nlp()`), wrapping the
  same `Vocab` instance used by the other vocabulary tools.
- Runtime dependency on `biz-dfch-asdste100nlp>=0.1.0` in `pyproject.toml`.
- `tests/tools/words/test_word_synonym.py` — unit tests for the
  `Nlp.synonym` lookup and the `word_synonym` tool function.
- MCP Registry publishing support via new `publish-to-mcp-registry` GitHub Actions job:
  - Automatically publishes server metadata to the [official MCP Registry](https://registry.modelcontextprotocol.io/)
  - Uses GitHub OIDC authentication (zero secrets, consistent with PyPI Trusted Publishing)
  - Auto-patches `server.json` version fields from git tag at publish time
  - Runs after PyPI publication succeeds in the CI workflow
- `server.json` at repository root defining MCP Registry metadata:
  - Server identity: `io.github.dfch/biz-dfch-asdste100mcp` (GitHub OIDC namespace)
  - PyPI package configuration with `biz-dfch-asdste100mcp` identifier
  - Documentation of all 8 `ASDSTE100_MCP_*` environment variables with format hints
  - Conforms to MCP Registry schema v2025-12-11
- PyPI ownership verification marker in README.md long-description for registry discovery

### Changed

- Updated release workflow documentation in README.md to include MCP Registry publishing step
- Added "MCP Registry Publishing" section in README.md with setup and verification instructions
- **Breaking**: Upgraded MCP dependency to version 2.0.0, requiring MCP protocol 2.0 or newer
- **Breaking**: Renamed the `word_similar` vocabulary tool to `word_fuzzy` for clarity
  (`tools/words/word_similar.py` → `tools/words/word_fuzzy.py`). Any caller invoking the
  tool by its previous name must switch to `word_fuzzy`.
- **Breaking**: Renamed the console script entry point from `ste100-mcp` to
  `asdste100-mcp` (`[project.scripts]` in `pyproject.toml`), and the MCP
  server/Typer app name to match. Update any launch command, OpenCode
  `mcp` config, or shell alias that invokes `ste100-mcp` to use
  `asdste100-mcp` instead.
- **Breaking**: Renamed all `STE100_MCP_*` environment variables to
  `ASDSTE100_MCP_*` (`STE100_MCP_TRANSPORT`, `STE100_MCP_HOST`,
  `STE100_MCP_PORT`, `STE100_MCP_FILES`, `STE100_MCP_USE_STE100`,
  `STE100_MCP_USE_STE100_TECHNICAL_WORDS`, `STE100_MCP_RULES_FILES`,
  `STE100_MCP_USE_STE100_RULES`), matching the `asdste100-mcp` entry point
  name (`settings.py`'s `env_prefix`, `cli.py`'s `envvar=` bindings, and
  `server.json`). Update any `.env` file, shell environment, or deployment
  config that sets these variables under their previous names.


## [1.0.0] - 2026-08-01

### Added

- `max_results` (default 25) and `offset` (default 0) pagination parameters
  on `rules_search`, `rules_examples`, `word_list`, and `word_match` --
  the four tools whose unpaginated result can grow large enough (over a
  thousand items, for `rules_examples`; the full multi-thousand-entry
  vocabulary, for `word_list`/`word_match`) that a full page is otherwise
  ambiguous.
- New `PagedResult` base model (`src/biz/dfch/asdste100mcp/models/paged_result.py`)
  carrying the shared `total`, `offset`, `max_results`, and `truncated`
  pagination fields, plus three tool-specific subclasses built on it:
  `SearchResult` (`rules_search`, `results: list[Rule]`),
  `RulesExamplesResult` (`rules_examples`, `results: list[ContentItem]`),
  and `WordResult` (`word_list`/`word_match`, `results: list[Word]`).
  `truncated` tells callers whether a full page means "that's all the
  matches" or "there are more -- call again with a higher `offset`".
- `src/biz/dfch/asdste100mcp/tools/_pagination.py` -- shared `MaxResults`/
  `Offset` parameter types and a `paginate()` slicing helper used by all
  four paginated tools.

### Changed

- **Breaking**: `rules_search` now returns a `SearchResult` object instead
  of a bare `list[Rule]`; the page of matching rules is available at
  `result.results`.
- **Breaking**: `rules_examples` now returns a `RulesExamplesResult`
  object instead of a bare `list[ContentItem]`; the page of matching
  content items is available at `result.results`.
- **Breaking**: `word_list` and `word_match` now return a `WordResult`
  object instead of a bare `list[Word]`; the page of matching vocabulary
  entries is available at `result.results`.

## [0.2.0] - 2026-08-01

### Added

- Eight `rules_*` read-only tools backed by the `biz-dfch-asdste100rules` library:
  `rules_find`, `rules_match`, `rules_search`, `rules_by_section`,
  `rules_by_category`, `rules_examples`, `rules_overview`, `rules_toc`.
  Return types reuse the library's own pydantic models (`Rule`,
  `ContentItem`, `RuleOverview`, `ContentType`, `EntryType`) directly; a
  new `TocEntry` model wraps the plain tuples returned by `Rules.toc()`.
- `--rules-file / -r` CLI option on `ste100-mcp` (repeatable): pass one or
  more rules JSON files at startup, merged with `STE100_MCP_RULES_FILES`.
- `Settings.rules_files` and `Settings.use_ste100_rules` fields;
  `Factory.create_instance(extra_files, extra_rules_files)` now also
  merges rules file paths.
- `tests/tools/rules/` — unit tests for all eight new tools (via `Rules`
  directly, following the existing tool-test convention).
- `tests/models/test_toc_entry.py` — unit tests for the new `TocEntry` model.
- Python 3.14 to the list of supported and CI-tested versions.

### Changed

- Renamed the five vocabulary tools with a `word_` prefix and moved them
  into a new `tools/words/` sub-package: `word_find`, `word_match`,
  `word_similar`, `word_list`, `word_count` (was `find`, `match`,
  `similar`, `list`, `count`). **Breaking**: any caller invoking the
  tools by their previous names must switch to the new `word_*` names.

## [0.1.3] - 2026-07-30

### Changed

- Use new vocab package name: `biz-dfch-asdste100vocab`.

### Doc

- Fix README table formatting (pipe alignment in tool tables).
- Rename CI workflow from "Pylint and unittest" to "Lint and Test".

## [0.1.2] - 2026-07-30

### Added

- `--file / -f` CLI option on `ste100-mcp` (repeatable): pass one or more
  `*.jsonl` vocabulary files at startup.  Paths are merged with those from
  `STE100_MCP_FILES`; duplicates are removed while preserving order.
- `Factory` class in `settings.py` — thread-safe singleton for
  `Settings` using a double-checked lock.  Class-level state removes the
  need for a module-level `global` variable.
  - `Factory.create_instance(extra_files)` — creates the singleton, merges
    CLI-supplied paths with env-supplied paths, asserts it is called only once.
  - `Factory.get_instance()` — returns the singleton, asserts
    `create_instance` was called first.
- `tests/settings/test_factory.py` — 8 unit tests covering singleton
  creation, identity, deduplication, and both `AssertionError` guard paths.

### Changed

- `cli.py` calls `Factory.create_instance(files or [])` before `mcp.run()`
  so CLI-supplied paths are available to the server lifespan.
- `server.py` `_lifespan` calls `Factory.get_instance()` instead of
  constructing a new `Settings()` on every startup.

### Fixed

- Removed bogus `--file` validation block in `cli.py` that called
  `load_dotenv` instead of exiting on error (Typer's `exists=True` already
  rejects non-existent paths).
- Changed `--file` default from mutable `[]` to `None` to avoid the
  mutable-default-argument footgun.

## [0.1.1] - 2026-07-30

### Changed

- Extracted each MCP tool into its own module under the new
  `src/biz/dfch/asdste100mcp/tools/` sub-package (`find.py`, `match.py`,
  `similar.py`, `list.py`, `count.py`).  `server.py` now contains only the
  shared infrastructure (`mcp`, `_lifespan`, `_READ_ONLY`, `_Term`,
  `_get_vocab`) and imports the `tools` package at the bottom to trigger
  registration.  All nine unit tests continue to pass unchanged.
- Moved tool unit tests (`test_find.py`, `test_match.py`, `test_similar.py`,
  `test_count.py`) from `tests/` into the new `tests/tools/` sub-package to
  mirror the source layout.
- Moved `test_word.py` from `tests/` into the new `tests/models/` sub-package
  to mirror the source layout.

## [0.1.0] - 2026-07-28

### Added

- Initial project scaffold for `biz.dfch.AsdSte100Mcp`.
- AGPL-3.0-or-later license and SPDX headers in all Python source files.
- Runtime dependencies: `python-dotenv>=1.2.2`, `mcp`, `typer>=0.12`,
  `pydantic-settings`, `biz-dfch-ste100vocab>=0.7.1`.
- Console script entrypoint `ste100-mcp` pointing to `biz.dfch.asdste100mcp.cli:app`.
- `MCPServer` with five read-only tools: `find`, `match`, `similar`, `list`, `count`;
  backed by the `biz-dfch-ste100vocab` library.
- Typer CLI entry point with `--transport`, `--host`, and `--port` options for
  stdio and SSE transport modes.
- `Settings` class (`settings.py`) reading `STE100_MCP_*` environment variables
  via `pydantic-settings`.
- Pydantic models `Word`, `WordMeaning`, `WordNote` in `models/` package,
  mirroring the vocab library dataclasses.
- Unit tests for all five tools in `tests/` (one file per test class).
- GitHub Actions CI workflow (`ci.yml`) running ruff, pylint, and unit tests
  across Python 3.11, 3.12, and 3.13.
- GitHub Actions publish workflow (`publish.yml`) building and publishing to
  TestPyPI and PyPI on version tags, then creating a GitHub release.
- `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, and `NOTICE`.
- `CHANGELOG.md` following the Keep a Changelog 1.0.0 format.

### Fixed

- Replaced incorrect `dotenv` dependency with `python-dotenv`.
- Corrected stale `biz.dfch.AsdSte100Vocab` project name references in
  `README.md`, `pyproject.toml`, `cli.py`, `__main__.py`, and `__init__.py`.
- Fixed TOML syntax error (missing comma in `classifiers` array in `pyproject.toml`).
- Removed over-broad `pull-requests: write` permission from CI workflow.
- Pinned `pypa/gh-action-pypi-publish` from floating `release/v1` tag to full
  commit SHA.
- Removed unnecessary single-entry `strategy`/`matrix` from publish workflow jobs.
- Fixed pylint warnings: added missing docstrings, moved `import os` to top level
  in `cli.py`, and added targeted `pylint: disable` comments in `server.py` for
  justified suppressions (`invalid-name`, `global-statement`, `protected-access`).
- Replaced local editable path dependency on `biz-dfch-ste100vocab` with PyPI
  reference to fix CI failure on GitHub Actions runners.
- Let `uv` manage the Python version in CI by passing `python-version` to
  `astral-sh/setup-uv` instead of using `actions/setup-python`.

### Removed

- Removed `main.py` scaffold placeholder; the real entry point is `cli.py`.

[1.0.0]: https://github.com/dfch/biz.dfch.AsdSte100Mcp/compare/v0.2.0...v1.0.0
[0.2.0]: https://github.com/dfch/biz.dfch.AsdSte100Mcp/compare/v0.1.3...v0.2.0
[0.1.3]: https://github.com/dfch/biz.dfch.AsdSte100Mcp/compare/v0.1.2...v0.1.3
[Unreleased]: https://github.com/dfch/biz.dfch.AsdSte100Mcp/compare/v3.4.0...HEAD
[3.4.0]: https://github.com/dfch/biz.dfch.AsdSte100Mcp/compare/v3.3.2...v3.4.0
[3.3.2]: https://github.com/dfch/biz.dfch.AsdSte100Mcp/compare/v3.3.1...v3.3.2
[3.3.1]: https://github.com/dfch/biz.dfch.AsdSte100Mcp/compare/v3.3.0...v3.3.1
[3.3.0]: https://github.com/dfch/biz.dfch.AsdSte100Mcp/compare/v3.2.0...v3.3.0
[3.2.0]: https://github.com/dfch/biz.dfch.AsdSte100Mcp/compare/v3.1.0...v3.2.0
[3.1.0]: https://github.com/dfch/biz.dfch.AsdSte100Mcp/compare/v3.0.0...v3.1.0
[3.0.0]: https://github.com/dfch/biz.dfch.AsdSte100Mcp/compare/v2.0.0...v3.0.0
[2.0.0]: https://github.com/dfch/biz.dfch.AsdSte100Mcp/compare/v1.0.0...v2.0.0
[0.1.2]: https://github.com/dfch/biz.dfch.AsdSte100Mcp/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/dfch/biz.dfch.AsdSte100Mcp/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/dfch/biz.dfch.AsdSte100Mcp/compare/9c36e28...v0.1.0
