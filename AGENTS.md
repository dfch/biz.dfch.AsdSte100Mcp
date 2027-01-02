# AGENTS.md

Quick reference for OpenCode agents working on **biz.dfch.AsdSte100Mcp** — an MCP server for ASD-STE100 Issue 9 standard.

## Project Shape

- **Type**: Python package + MCP server
- **Namespace**: `biz.dfch.asdste100mcp` (located in `src/biz/dfch/asdste100mcp/`)
- **Entry point**: `asdste100-mcp` CLI command (defined in `pyproject.toml:97`)
- **License**: AGPL-3.0-or-later
- **Python**: `requires-python = ">=3.11"` (3.11–3.14 tested in CI); local dev
  defaults to 3.14 via `.python-version` — these are two separate settings,
  keep them in sync intentionally, not by accident
- **Package manager**: `uv` (not pip)

## Developer Commands

All commands use `uv run --frozen` to ensure reproducible environments.

### Run linters (ruff + pylint)
```bash
uv run --frozen ruff format --check
uv run --frozen ruff check
uv run --frozen pylint $(git ls-files '*.py')
```
In CI, pylint runs with `|| true` — it never fails the build. Ruff is the
only enforced linter/formatter; treat pylint output as advisory.

### Run all tests
```bash
uv run --frozen python -m unittest discover -v -s tests -t . -p "test_*.py"
```

### Regenerate the harness bundle
```bash
uv run --frozen asdste100-mcp harness-bundle
```
Rewrites `src/biz/dfch/asdste100mcp/data/harness_bundle.json` from the
repo-root `.opencode/{agent,command,skill}/` markdown tree. Run it (and
commit the regenerated bundle) after any change under that tree — see
"Harness bundle" under Key Architecture.

### Cut a release
```bash
bash scripts/release.sh <stage> [X.Y.Z | patch | minor | major] [--dry-run]
```
The normative procedure is the release SOP
(`docs/sop/en/ae/aefccaf9-f2f9-4dfd-a340-2366dd644fa0-perform-a-release-of-biz-dfch-asdste100mcp.md`);
`scripts/release.sh` is its staged, idempotent projection and the
`/release` OpenCode command (`.opencode/command/release.md`, shipped in
the harness bundle) drives it. See `README.md` § "Make a Release" and
"Release process" under Key Architecture. Stages: resolve, precheck,
bump, changelog, commit-push, pr-create, pr-merge, tag-push,
publish-wait, release-notes, status, all, help.

### Install dev dependencies
```bash
uv sync --all-extras
```

### Run the MCP server locally (stdio mode)
```bash
uv run --frozen asdste100-mcp
```

### Run the MCP server with extra vocabulary files
```bash
uv run --frozen asdste100-mcp --file /path/to/custom.jsonl --file /path/to/extra.jsonl
```

### Run the MCP server with extra rules files
```bash
uv run --frozen asdste100-mcp --rules-file /path/to/custom_rules.json
```

### Run the MCP server in SSE/network mode (development only)
```bash
uv run --frozen asdste100-mcp --transport sse --host localhost --port 8000
```

## Key Architecture

### MCP Server Structure
- **Server module**: `src/biz/dfch/asdste100mcp/server.py` — builds the `MCPServer`
  instance (from `mcp.server`, not `mcp.server.fastmcp`), the `_lifespan`
  context manager, and shared `_get_vocab()`/`_get_rules()`/`_get_nlp()`
  accessors. It imports `. import resources, tools` as its **last** line —
  that side-effecting import is what actually registers every tool/resource
  on `mcp`; forgetting to import a new tool/resource module there means it
  silently never gets registered.
- **CLI entry**: `src/biz/dfch/asdste100mcp/cli.py` — Typer CLI with dual-transport support (stdio/SSE).
  An `invoke_without_command` callback starts the server when no subcommand is
  given; the `harness-bundle` generator is registered as a subcommand (see
  "Harness bundle" below).
- **Tools**: Each in `src/biz/dfch/asdste100mcp/tools/` — read-only search tools,
  grouped into two sub-packages
  - `words/` — vocabulary tools (`word_*`)
    - `word_find.py` — exact term lookup
    - `word_find_many.py` — same lookup for up to 25 terms in one call,
      returns one `WordFindEntry` (`term` + `results`) per input term
    - `word_match.py` — regex pattern search
    - `word_fuzzy.py` — fuzzy matching
    - `word_list.py` — all entries (expensive)
    - `word_count.py` — entry count only
    - `word_synonym.py` — WordNet synonym lookup, backed by the external
      `biz-dfch-asdste100nlp` library's `Nlp` class (wraps the same
      `Vocab` instance as the other word tools); cross-references synset
      lemma names against vocabulary entry names
  - `rules/` — ruleset tools (`rules_*`), backed by the external
    `biz-dfch-asdste100rules` library; return types reuse that library's
    own pydantic models (`Rule`, `ContentItem`, `RuleOverview`) directly
    instead of local wrappers
    - `rules_find.py` — exact id lookup
    - `rules_match.py` — regex over name/summary
    - `rules_search.py` — full-text search across all content
    - `rules_by_section.py` / `rules_by_category.py` — exact section/category lookup
    - `rules_examples.py` — content items, optionally scoped/filtered
    - `rules_overview.py` — lightweight per-rule overview
    - `rules_toc.py` — (section, category) table-of-contents outline
    - `_params.py` — shared `Annotated` parameter types for all rules tools
  - `_pagination.py` — shared `MaxResults`/`Offset` `Annotated` types and a
    `paginate()` helper (slice + `total` + `truncated`) used by every
    paginated `word_*`/`rules_*` tool; reuse it instead of re-implementing
    slicing when adding a new paginated tool.
- **Resources**: `src/biz/dfch/asdste100mcp/resources/` — read-only MCP
  *resources* (`@mcp.resource(...)`), distinct from tools; let a client
  attach data via URI (e.g. an "@mention") without a tool round-trip.
  Currently mirror a subset of the rules tools, a version check, and the
  harness bundle — there is no `words/` resources sub-package yet.
  - `resources/rules/rules_toc.py` — `asdste100://rules/toc`
  - `resources/rules/rules_find.py` — `asdste100://rules/rule/{id_}`
  - `resources/version.py` — `asdste100://version`, returns installed
    versions of this package plus `biz-dfch-asdste100vocab`,
    `biz-dfch-asdste100rules`, `biz-dfch-asdste100nlp` via
    `importlib.metadata.version(...)` (so it reflects installed wheels,
    not `pyproject.toml`)
  - `resources/harness_bundle.py` — `asdste100://harness-bundle`, serves
    the packaged harness bundle `data/harness_bundle.json` (package-data
    `data/*.json`) fresh from `importlib.resources` on every call; see
    "Harness bundle" below.

### Data Models
- `models/word.py`, `models/word_meaning.py`, `models/word_note.py` — vocabulary entry shape
- `models/word_result.py` — paginated page of `Word` entries (`word_match`/`word_list`)
- `models/word_find_entry.py` — one `word_find_many` input term + its matches
- `models/toc_entry.py` — TocEntry (wraps the plain tuples `Rules.toc()` returns)
- `models/search_result.py` — paginated page for `rules_search`
- `models/rules_examples_result.py` — paginated page for `rules_examples`
- `models/paged_result.py` — generic base the other paginated result models build on
- `models/version_info.py` — shape returned by the `asdste100://version` resource

### Configuration
- `settings.py` — Pydantic `Settings` model + `Factory` singleton:
  - `ASDSTE100_MCP_TRANSPORT` (stdio/sse)
  - `ASDSTE100_MCP_HOST`, `ASDSTE100_MCP_PORT` (SSE only)
  - `ASDSTE100_MCP_VOCAB_FILES` — custom vocabulary paths, `os.pathsep`-separated
    (`:`; `;` on Windows) or a JSON list (`Settings._split_path_list`)
  - `ASDSTE100_MCP_USE_ASDSTE100_VOCAB` (load built-in vocab)
  - `ASDSTE100_MCP_USE_ASDSTE100_TECHNICAL_WORDS` (load technical words)
  - `ASDSTE100_MCP_RULES_FILES` — custom rules-file paths, same format
  - `ASDSTE100_MCP_USE_ASDSTE100_RULES` (load built-in ruleset)
  - Env var names derive from the field names (`env_prefix="ASDSTE100_MCP_"`);
    renaming a field renames its env var. `tests/settings/test_env_var_docs.py`
    fails when README, AGENTS.md, `server.json`, or the `settings.py`/`cli.py`
    docstrings name a variable the server does not read.
- `Factory.create_instance(extra_files, extra_rules_files)` — called once by
  the CLI before `mcp.run()`; merges CLI `--file`/`--rules-file` paths with
  `ASDSTE100_MCP_VOCAB_FILES`/`ASDSTE100_MCP_RULES_FILES`.
- `Factory.get_instance()` — called by `_lifespan` in `server.py`;
  asserts `create_instance` was called first.
- `_lifespan` also builds a shared `Nlp` instance (`_nlp`/`_get_nlp()` in
  `server.py`), constructed as `Nlp(_vocab)` — it wraps the same `Vocab`
  object as the other word tools, not a separate one.

**Gotcha**: `Factory` is a class-level singleton (`Factory._instance`), not
an instance. Tests that call `create_instance()` must reset it in
`tearDown()` via `Factory._instance = None`, or later tests will hit the
"already created" `AssertionError` — see `tests/settings/test_factory.py`.

### Harness bundle
- **Canonical tree**: `.opencode/{agent,command,skill}/` at the repo root —
  every `*.md` under it (recursively) is the canonical harness content
  (subagents, slash commands, skills). Stray top-level `*.md` files or files
  under other directories are never bundled. Markdown nested under a scoped
  directory (e.g. a stray `node_modules/` inside `agent/`) IS bundled — keep
  the canonical tree free of junk; the stray warnings cover only non-scoped
  top-level directories.
- **Generator**: `src/biz/dfch/asdste100mcp/harness_bundle.py` (`[cli]`-only,
  no `mcp` import) — the `asdste100-mcp harness-bundle` subcommand writes the
  deterministic bundle `src/biz/dfch/asdste100mcp/data/harness_bundle.json`
  (`{"instructions": ..., "files": [{"path", "sha256", "content"}]}`, sorted
  by path, no timestamps; the file is committed package-data `data/*.json`).
- **Resource**: `resources/harness_bundle.py` serves it as
  `asdste100://harness-bundle`; the top-level `instructions` field is the
  complete agent-driven install protocol.
- **Add/change procedure**: add or edit the markdown under
  `.opencode/{agent,command,skill}/` → run
  `uv run --frozen asdste100-mcp harness-bundle` → commit the regenerated
  bundle in the same commit.
- **Drift guards**: the `asdste100-harness-bundle` pre-commit hook
  (`.pre-commit-config.yaml`; set up once per clone with
  `uv run --frozen --all-extras pre-commit install`) and the CI parity step
  (`.github/workflows/ci.yml`, 3.13 matrix leg) both regenerate the bundle
  and fail on any diff.
- **Count-pin trap**: `tests/test_harness_bundle.py` pins the bundled file
  count — update the pin in the same commit as any harness content change,
  or the pre-commit hook, the CI parity step, and the test suite all fail.
- **ste100 harness content** (issue #26; the reviewer and the rewriter form a
  review -> rewrite -> review loop):
  - `skill/ste100-review/SKILL.md` — read-only conformance review method and report contract (word table, live rule matrix, recommendations, `W-`/`R-`/`G-` findings); owns the Annotation Contract (issue #43: original first per block, word tags, sentence lines, STE list check; modes `issues`/`full`/`off`; output files; `--previous` delta) that the rewriter reuses.
  - `agent/ste100-review.md` — read-only subagent that runs the review in an isolated context and returns the full report verbatim, then the annotation after the `========== ASD-STE100 Annotated Text ==========` delimiter.
  - `command/ste100-review.md` — `/ste100-review`: delegates to the subagent (else the skill), relays the report; `--annotate`, `--previous`; writes `<name>.ste100-review.md` + `<name>.ste100-review-annotated.md` next to a file target (asks only before an overwrite).
  - `skill/ste100-rewrite/SKILL.md` — rewrite method (pragmatic/strict); CHECK mode defers to `ste100-review`; accepts a review as input; strict mode writes the Rewritten Annotation (reuses the review skill's Annotation Contract) and defines the output files `<name>.ste100-rewrite.md` + `<name>.ste100-rewrite-annotated.md`.
  - `agent/ste100-rewrite.md` — read-only strict-mode rewrite subagent; accepts the text plus a review in the caller's prompt; returns the rewritten annotation after its report.
  - `command/ste100-rewrite.md` — `/ste100-rewrite`: strict by default, `--pragmatic`, `--review-input <path>`, `--annotate`; diff in chat, writes `<name>.ste100-rewrite.md` + `<name>.ste100-rewrite-annotated.md`; never changes the source.

### Release process

- **SOP**: `docs/sop/en/ae/aefccaf9-f2f9-4dfd-a340-2366dd644fa0-perform-a-release-of-biz-dfch-asdste100mcp.md` — the normative procedure (this repo's first `sop` document; `status: draft` until the first release under it succeeds, then `active`).
- **`scripts/release.sh`**: the staged, idempotent projection of the SOP (stages: resolve, precheck, bump, changelog, commit-push, pr-create, pr-merge, tag-push, publish-wait, release-notes, status, all); the SOP wins where the two disagree. Tests: `tests/test_release_sh.py` (fake `gh` shim, no network; `tests/_git_env.py` cleans the `GIT_*` environment for the fixture repos).
- **`/release`**: `.opencode/command/release.md` — drives the stages with the agent-judgment steps (version confirmation, changelog curation, merge gate, failure triage); ships in the harness bundle (count pin 8).
- **`release-process` skill**: `.opencode/skill/release-process/SKILL.md` — the model-invoked counterpart of the `/release` command (issue #14): release-process knowledge for the agent — when to use the procedure, stage semantics, gate meanings, failure triage, pointers to the SOP/script/command; the SOP stays normative. Also ships in the harness bundle.
- **Release commit**: exactly `pyproject.toml` + `uv.lock` + `CHANGELOG.md`, message `chore(release): bump version to vX.Y.Z` — `uv.lock` pins the root package version, so `uv lock` must follow every bump and be committed together.
- **Publication**: the tag push triggers `publish.yml` — TestPyPI → PyPI → {GitHub Release ∥ MCP Registry} (the last two run in parallel, each needing only PyPI). The `release-notes` stage verifies the sdist + wheel assets and sets the release notes from the changelog section (the release name stays the bare version).
- Adapted from the `biz.dfch.SpecMgr` release machinery (its SOP `98537416-…`; feat-10-release-process / issue #10). The incident-hardened patterns (local `--ff-only` merge, pending-vs-failing check parsing, race-hardened PR close, same-tag rerun remedy) originate in its v0.15.0–v0.36.0 release runs.

## Common Tasks

### Adding a new tool or resource

Checklist for the dominant change type in this repo (new `word_*`/`rules_*`
tools, new resources); the underlying facts live in Key Architecture above:

1. **Module**: create it in `tools/words/`, `tools/rules/`, or `resources/`
   (follow the nearest existing module; there is no `words/` resources
   sub-package yet — create one following the `resources/rules/` pattern).
2. **Pagination**: paginated tools reuse `tools/_pagination.py`
   (`paginate()`, `MaxResults`, `Offset`) — never re-implement slicing.
3. **Models**: new result shapes go in `models/`; paginated results build on
   `models/paged_result.py`.
4. **Registration**: add the module to the side-effecting import block that
   must remain the last line of `server.py` — a module missing there never
   registers, with no error.
5. **Tests**: mirror the `src/` layout under `tests/`; reset
   `Factory._instance` in `tearDown()` when the test calls `create_instance()`.
6. **Gate**: ruff format/check + unittest on 3.11/3.12/3.13/3.14 (pylint advisory).

## Testing

- **Framework**: Standard Python `unittest` (not pytest)
- **Test layout**: `tests/` mirrors `src/` structure (`tests/models/`, `tests/settings/`, `tests/tools/`)
  including the `tools/words/` and `tools/rules/` sub-packages
- **Discovery**: `python -m unittest discover` (required pattern: `test_*.py`)
- **CI**: `.github/workflows/ci.yml` runs tests on Python 3.11, 3.12, 3.13, 3.14
- **Multi-version testing**: run the suite on each supported version before
  approval; swap the `--python` value (3.11/3.12/3.13/3.14):
  `uv run --python 3.11 --frozen python -m unittest discover -v -s tests -t . -p "test_*.py"`

## CI/Release Workflow

- **Branch strategy**: `dev` (feature branch) → `main` (stable) → tag → publish
- **CI trigger**: Pylint + ruff checks + unittest on every `pull_request` and on
  pushes to `dev`/`main` only, all Python versions; a workflow-level `concurrency`
  group keyed on workflow + head/ref short name (with `cancel-in-progress: true`)
  cancels superseded runs; plus a harness-bundle parity step on the 3.13 leg
- **Release**: the normative procedure is the release SOP +
  `scripts/release.sh` + the `/release` command (Key Architecture →
  "Release process"; `README.md` § "Make a Release"). Tag on `main` triggers
  `publish.yml`: TestPyPI → PyPI → GitHub Release ∥ MCP Registry (the last
  two run in parallel, each needing only PyPI)
- **Publishing**: OIDC Trusted Publishing (no secrets in repo)
- **Version bumps**: update `version` in `pyproject.toml` (single source) and
  move the `[Unreleased]` section in `CHANGELOG.md` into a new dated
  `## [x.y.z] - YYYY-MM-DD` section (plus compare-link footnotes) in the
  same commit — the `changelog` stage does both mechanically; the release
  commit is exactly `pyproject.toml` + `uv.lock` + `CHANGELOG.md` (`uv lock`
  after every bump — the lockfile pins the root version); see `README.md` §
  "Make a Release" for the full steps
- **`server.json`**: MCP Registry manifest; its `version` fields are
  placeholder `"0.0.0"` in the repo and get overwritten in-CI (`jq`, from the
  pushed tag) by the `publish-to-mcp-registry` job — do not hand-edit them

## Git & Commits

- **Commit style**: Conventional Commits — `type(scope): description`,
  lowercase imperative, no trailing period. Types in history: `feat`, `fix`,
  `refactor`, `docs`, `chore`, `ci`, `build`, `test`. Scope names the area
  touched, e.g. `words`, `resources`, `settings`, `cli`, `readme`, `release`.
- **Breaking changes**: mark with `!` after type/scope (e.g.
  `refactor(settings)!: rename ...`); list the changes as bullets in the
  body; end with a `BREAKING CHANGE:` paragraph giving concrete migration
  steps (old name → new name, files that must be updated).
- **Branches**: feature work lands on `dev`; `main` only receives release
  merges (see CI/Release Workflow above).

## Code Style

- **Formatter**: ruff (not black)
- **Line length**: 120 characters (`pyproject.toml:100`)
- **Linter**: pylint (as fallback; ruff is primary)
- **Lint rules**: E, F, W from ruff; tests ignore E501 (line length)

## Dependencies

- **Runtime**: `mcp`, `typer`, `pydantic-settings`, `biz-dfch-asdste100vocab`
  (vocabulary data), `biz-dfch-asdste100rules` (ruleset data),
  `biz-dfch-asdste100nlp` (WordNet-backed synonym lookup for `word_synonym`,
  wraps `nltk`)
- **Dev**: ruff, mcp[cli], build, twine, pyinstaller, coverage, pre-commit
  (harness-bundle drift hook); `pylint` lives in the `test` extra, not `dev`
  — `dev` depends on `[test]`
- **.env support**: `python-dotenv` with auto-discovery (walks upward from entry point)

## Important Gotchas

- **uv not pip**: Always use `uv` commands; `pip` is not the project standard
- **--frozen flag**: Lock file (`uv.lock`) is tracked; use `--frozen` to enforce reproducibility
- **Multi-version testing**: Agents must run tests on 3.11, 3.12, 3.13, 3.14 before approval
- **Vocab is external**: Actual vocabulary data lives in `biz-dfch-asdste100vocab` package (not in this repo)
- **Rules are external**: Ruleset data lives in `biz-dfch-asdste100rules` package (not in this repo)
- **WordNet data is bundled**: `biz-dfch-asdste100nlp` ships its own
  `nltk_data` (WordNet corpus) inside the package, so `word_synonym` needs
  no `nltk.download()` call and no network access at runtime
- **Lifespan pattern**: MCP server loads vocab, rules, and nlp once at startup via lifespan context manager (`server.py`)
- **Read-only tools**: All tools are read-only; no state modification
- **.env auto-loading**: CLI pre-loads `.env` before Typer parses args (`cli.py`)

## Package Publishing

- **Package name**: `biz-dfch-asdste100mcp` (PyPI, distinct from repo name)
- **Version**: Single source in `pyproject.toml:7`
- **Build system**: `setuptools` with `src/` layout
- **Data files**: Includes `*.jsonl` and `*.json` (the generated harness
  bundle) from `biz/dfch/asdste100mcp/data/` + `py.typed` marker

## Entry Points

- **CLI command**: `asdste100-mcp` (typer CLI app defined in `cli.py`)
- **Module entry**: `python -m biz.dfch.asdste100mcp` (runs `__main__.py`, which invokes `cli.app()`)
