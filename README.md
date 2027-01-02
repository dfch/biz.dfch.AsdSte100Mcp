# biz.dfch.AsdSte100Mcp

<!-- mcp-name: io.github.dfch/biz-dfch-asdste100mcp -->

[![ASD-STE100: Issue 9](https://img.shields.io/badge/ASD--STE100-Issue%209-blue.svg)](https://www.asd-ste100.org/)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPLv3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)
![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue.svg)
[![Lint and Test](https://github.com/dfch/biz.dfch.AsdSte100Mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/dfch/biz.dfch.AsdSte100Mcp/actions/workflows/ci.yml)
[![TestPyPI version](https://img.shields.io/badge/dynamic/json?url=https://test.pypi.org/pypi/biz-dfch-asdste100mcp/json&label=TestPyPI&query=$.info.version&color=orange)](https://test.pypi.org/project/biz-dfch-asdste100mcp/)
[![PyPI version](https://img.shields.io/badge/dynamic/json?url=https://www.pypi.org/pypi/biz-dfch-asdste100mcp/json&label=PyPI&query=$.info.version&color=blue)](https://www.pypi.org/project/biz-dfch-asdste100mcp/)
[![PyPI downloads](https://img.shields.io/pypi/dm/biz-dfch-asdste100mcp.svg)](https://pypistats.org/packages/biz-dfch-asdste100mcp)
[![MCP Registry](https://img.shields.io/badge/MCP_Registry-io.github.dfch%2Fbiz--dfch--asdste100mcp-8A2BE2.svg)](https://registry.modelcontextprotocol.io/?q=io.github.dfch/biz-dfch-asdste100mcp)
[![Auth: none](https://img.shields.io/badge/auth-none-brightgreen.svg)](#authentication)

An MCP server for the [ASD-STE100 (Simplified Technical English) Issue 9 standard](https://www.asd-ste100.org/).

ASD-STE100: Copyright by (c) [ASD](https://www.asd-europe.org/).

I am in no way affiliated with ASD. ASD does not endorse my work.

## Table of Contents

- [Tools](#tools)
- [Resources](#resources)
- [Installation](#installation)
- [Usage](#usage)
- [Authentication](#authentication)
- [Add to OpenCode](#add-to-opencode)
- [Installing the harness files](#installing-the-harness-files)
- [Development](#development)
- [Related Projects](#related-projects)
- [Make a Release](#make-a-release)
- [License](#license)

## Authentication

This server exposes only read-only lookup tools and resources over
vocabulary and rules data that is bundled with the package; there is
nothing to authenticate against. No API keys, tokens, or credentials are
required or supported in either `stdio` or `sse` transport mode. If you
expose the `sse` transport beyond `localhost`, secure it at the network
layer (e.g. a reverse proxy) rather than expecting the server to
authenticate requests itself.

## Tools

### Vocabulary

| Tool | Description |
|---|---|
| `word_find`  | Search for a term by exact name (case-insensitive) in the ASD-STE100 Issue 9 vocabulary. Return approved/rejected status, part of speech, STE examples, and approved alternatives. Use this first when you know the exact word. Use `word_match` with a wildcard if this tool returns no items. |
| `word_find_many` | Search for multiple terms by exact name (case-insensitive) in a single call. Returns one `WordFindEntry` per input term (`term` + `results`), in the same order as the input, each holding 0, 1, or more matching vocabulary entries. |
| `word_match` | Search the vocabulary using a regular expression pattern. Return all entries whose term matches. Use it to find all words with a common prefix or pattern (e.g. ^de or .*tion$). Paginated (`max_results`/`offset`); returns a `WordResult`. |
| `word_fuzzy` | Search for a term with sequence-matching (Python difflib.get_close_matches). Results may not be obvious — use when `word_find` returns nothing and you want fuzzy suggestions. |
| `word_list` | Return all vocabulary entries. Only use when you need to process the full vocabulary. Use `word_count` instead if you only need the total. Paginated (`max_results`/`offset`); returns a `WordResult`. |
| `word_count` | Return the total number of entries in the vocabulary. Use instead of `word_list` when you only need the count. |
| `word_synonym` | Search for vocabulary entries that are WordNet synonyms of a word, via the `biz-dfch-asdste100nlp` library's `Nlp` class. Use this to find approved alternatives for a non-STE word. |

### Rules

| Tool | Description |
|---|---|
| `rules_find` | Search for rules in the ruleset by exact id (case-insensitive), e.g. `R1.1` or `GR-8`. Use this first when you know the exact id. |
| `rules_match` | Search rules using a regular expression matched against the rule `name` and `summary`. |
| `rules_search` | Full-text search across every text a rule carries (section, category, name, summary, and all content blocks: text, notes, examples, technical noun/verb lists). Optionally restrict to specific content types. Paginated (`max_results`/`offset`); returns a `SearchResult`. |
| `rules_by_section` | Search for rules by exact section name (case-insensitive), e.g. `Words`. |
| `rules_by_category` | Search for rules by exact category name (case-insensitive), e.g. `Technical nouns`. |
| `rules_examples` | Return content items across rules, optionally scoped by id/section/category and filtered by content type. Paginated (`max_results`/`offset`); returns a `RulesExamplesResult`. |
| `rules_overview` | Return a lightweight, per-rule overview (id, type, section, category, name, optional summary, and content counts/flags) without shipping every content item. |
| `rules_toc` | Return the distinct (section, category) pairs as a table-of-contents outline, optionally scoped to one section. |

## Resources

Read-only resources let a client browse or attach ruleset data directly (e.g. via
an "@mention" or resource picker), without going through a tool call.

| Resource URI | Description |
|---|---|
| `asdste100://rules/toc` | Table-of-contents outline of the ruleset: the distinct (section, category) pairs, each with the ids they contain. Mirrors the `rules_toc` tool with no `section` filter. |
| `asdste100://rules/rule/{id_}` | A single rule/recommendation/information item by exact id (case-insensitive), e.g. `asdste100://rules/rule/R1.1`. Mirrors the `rules_find` tool; an unknown id resolves to an empty list rather than an error. |
| `asdste100://version` | Installed version numbers of the MCP server itself and its three data-backing libraries: `biz-dfch-asdste100vocab`, `biz-dfch-asdste100rules`, and `biz-dfch-asdste100nlp`. |
| `asdste100://harness-bundle` | The packaged agent harness bundle (`application/json`): every markdown file under `.opencode/{agent,command,skill}/` with its `path`, `sha256`, and verbatim `content`, plus an `instructions` field carrying the complete agent-driven install protocol. See [Installing the harness files](#installing-the-harness-files). |

## Installation

```bash
pip install biz-dfch-asdste100mcp
```

Or with [uv](https://docs.astral.sh/uv/):

```bash
uv add biz-dfch-asdste100mcp
```

## Usage

### MCP Inspector

If you want to test the MCP server without a tool like `OpenCode`, you can do this with [`MCP Inspector`](https://modelcontextprotocol.io/docs/2026-07-28/tools/inspector).

`MCP Inspector` is part of the `mcp[cli]` package. When you install this project with `--extra dev` you can use `MCP Inspector`.

NOTE: The examples below use `bunx` instead of `npx` to launch `MCP Inspector`; `npx` has not been tested.

### stdio (OpenCode, Claude Code, and other MCP hosts)

```bash
asdste100-mcp
```

Run `MCP Inspector` against the server over `stdio`:

```bash
bunx @modelcontextprotocol/inspector uv run --frozen --directory . asdste100-mcp
```

![MCP Inspector with `stdio`](./assets/mcp-stdio.png)

NOTE: Sometimes, the MCP Inspector cannot connect to the MCP server via `stdio`. Use the `sse` option (see below) instead.

### SSE / network

```bash
asdste100-mcp --transport sse --host localhost --port 8000
```

NOTE: You do not have to supply the option `--port` to the MCP server. The default value of `port` is `8000`.

Start the server, then connect `MCP Inspector` to it — these are two separate commands, run in two separate terminals:

```bash
# terminal 1: start the server
uvx --from . asdste100-mcp -t sse
```

```bash
# terminal 2: launch the inspector and connect it to the running server
bunx @modelcontextprotocol/inspector
```

![Start the MCP server with `uvx` and then start the `MCP Inspector` with `bunx`](./assets/uvx-mcp-bunx-inspector.png)

![MCP Inspector with `sse`](./assets/mcp-sse.png)

### Protocol negotiation (MCP eras)

`asdste100-mcp` speaks both MCP protocol eras over `stdio`, via the Python `mcp` SDK
2.x dual-era stdio loop. The client's first request decides the era of a connection:

- **Legacy era** — the classic `initialize` handshake, protocol versions up to and
  including `2025-11-25`. A connection opens in the legacy era when its first request
  is the `initialize` handshake or any other legacy-era request.
- **Modern era** — the `2026-07-28` revision. A connection opens in the modern era when
  its first request carries the 2026-07-28 `_meta` protocol-version envelope
  (`io.modelcontextprotocol/protocolVersion`); the client then calls the enveloped
  `server/discover`, which reports `supportedVersions: ["2026-07-28"]`, and all tools
  and resources are served in that era.

Two behaviors are spec-designed and can look like failures:

- A **bare (unenveloped) `server/discover`** returns `-32601 Method not found`. The
  method is registered only for 2026-07-28-era peers, and a bare request opens a legacy
  connection, where the method is not registered. This is SDK version gating, not a
  missing feature — send `server/discover` enveloped (with the `io.modelcontextprotocol/protocolVersion`
  `_meta` key) to reach the modern era. Era routing keys off that version key alone, but
  `DiscoverRequest` validation requires the full envelope — `protocolVersion` plus
  `clientInfo` and `clientCapabilities`: a version-key-only envelope routes to the modern
  era but fails validation with `-32602`, so hand-written probes must stamp the full
  envelope (real clients do).
- An `initialize` handshake on a connection already locked to the modern era is refused
  with `-32022` (UNSUPPORTED_PROTOCOL_VERSION); the error data names the versions the
  server supports. The 2026-07-28 revision has no `initialize` handshake, so the refusal
  is correct, and a client that recovers by adopting a named version (as the Python `mcp`
  SDK's own auto mode does) connects at `2026-07-28`. Some clients do not recover — see
  the [OpenCode auto-negotiation caveat](#opencode-auto-negotiation-caveat) below.

### Options

| Option | Env var | Default | Description |
|---|---|---|---|
| `--transport` | `ASDSTE100_MCP_TRANSPORT` | `stdio` | Transport mode: `stdio` or `sse` |
| `--host` | `ASDSTE100_MCP_HOST` | `localhost` | Bind address (SSE only) |
| `--port` | `ASDSTE100_MCP_PORT` | `8000` | TCP port (SSE only) |
| `--env` | — | auto-discovered | Path to a `.env` file |
| `--file` / `-f` | `ASDSTE100_MCP_VOCAB_FILES` | _(empty)_ | Path to a vocabulary file (`*.jsonl`); repeatable; merged with the env var |
| `--rules-file` / `-r` | `ASDSTE100_MCP_RULES_FILES` | _(empty)_ | Path to a rules file (a single JSON array); repeatable; merged with the env var |

### Vocabulary configuration

| Env var | Default | Description |
|---|---|---|
| `ASDSTE100_MCP_VOCAB_FILES` | _(empty)_ | Paths to additional vocabulary files, separated by `:` (`;` on Windows), or a JSON list |
| `ASDSTE100_MCP_USE_ASDSTE100_VOCAB` | `true` | Load the built-in ASD-STE100 Issue 9 vocabulary |
| `ASDSTE100_MCP_USE_ASDSTE100_TECHNICAL_WORDS` | `false` | Also load the technical words vocabulary |

### Rules configuration

| Env var | Default | Description |
|---|---|---|
| `ASDSTE100_MCP_RULES_FILES` | _(empty)_ | Paths to additional rules files (each a single JSON array), separated by `:` (`;` on Windows), or a JSON list |
| `ASDSTE100_MCP_USE_ASDSTE100_RULES` | `true` | Load the built-in ASD-STE100 Issue 9 ruleset |

## Add to OpenCode

To add the ASD-STE100 (Simplified Technical English) MCP server to your OpenCode configuration:

1. Open your OpenCode config file (typically `~/.config/opencode/opencode.json` or `~/.config/opencode/opencode.jsonc`)

2. Add the following configuration to the `mcp` section (and use it via `stdio`):

```json
"asdste100": {
  "type": "local",
  "enabled": true,
  "command": ["uvx", "--from", "biz-dfch-asdste100mcp", "asdste100-mcp"]
}
```

3. Save the file and restart OpenCode

This enables OpenCode to access ASD-STE100 vocabulary and rules lookups for technical writing and documentation compliance.

### OpenCode auto-negotiation caveat

OpenCode (>= v2.4.0) defaults each server's `protocol` setting to `auto`: it probes the
server with `server/discover` (the MCP 2026-07-28 revision) before connecting and is meant
to fall back to the classic `initialize` handshake when the server does not support the
probe. Because `asdste100-mcp` [serves both protocol eras](#protocol-negotiation-mcp-eras),
the negotiation outcome has two paths:

- **Happy path (verified on the current release, v2.6.7):** the enveloped `server/discover`
  probe succeeds, OpenCode adopts the 2026-07-28 era directly — no `initialize` is sent on
  this path — and the connection succeeds with all tools loaded. Phase 120 verification
  observed this on 21/21 default-auto connects (key absent and explicit `"auto"`) plus 7
  reconnect cycles, with zero "initialize handshake is not accepted" occurrences
  ([`evidence/verification_2026-12-27.md`](./.specmgr/feat/feat-2-mcp-protocol/evidence/verification_2026-12-27.md)).
- **Failure path (intermittent, trigger-dependent):** when the probe fails or times out
  client-side — e.g. the issue's slow `uvx` cold start with extra vocabulary files —
  OpenCode's fallback/racing `initialize` lands on a connection already locked to the
  modern era and is refused with `-32022` ("connection is serving the 2026-07-28 protocol;
  the initialize handshake is not accepted") — a spec-correct refusal, since the 2026-07-28
  revision has no `initialize` handshake. OpenCode mishandles the refusal instead of
  adopting 2026-07-28 and fails the connect; correctly behaving clients (e.g. the Python
  `mcp` SDK's auto mode) recover by re-probing. This is an OpenCode-side negotiation
  defect, tracked upstream as
  [anomalyco/opencode#66577](https://github.com/anomalyco/opencode/issues/66577) and in
  this repository as [dfch/biz.dfch.AsdSte100Mcp#2](https://github.com/dfch/biz.dfch.AsdSte100Mcp/issues/2).

The happy path is verified for OpenCode v2.6.7 against this build; the slow-start and
probe-failure conditions remain dependent on that upstream fix shipping.

**Workaround:** set `"protocol": "legacy"` for the server in the OpenCode config. OpenCode
then skips the probe and connects via the `initialize` handshake, which the server supports:

```json
"asdste100": {
  "type": "local",
  "enabled": true,
  "command": ["uvx", "--from", "biz-dfch-asdste100mcp", "asdste100-mcp"],
  "protocol": "legacy"
}
```

An upstream fix — retrying stdio protocol negotiation
([anomalyco/opencode#70483](https://github.com/anomalyco/opencode/pull/70483)) — was merged
on 2026-12-27 but was not yet in a confirmed OpenCode release at the time of writing.

The full investigation record (probe outputs, SDK source references, probe scripts, and the
feature plan) lives in this repository under
[`.specmgr/feat/feat-2-mcp-protocol/`](./.specmgr/feat/feat-2-mcp-protocol/).

## Installing the harness files

Beyond the MCP server itself, this repo ships its agent harness files — every
markdown file under `.opencode/{agent,command,skill}/` (the subagents, slash
commands, and skills that pair with the server's tools) — as a single packaged
bundle: the `asdste100://harness-bundle` MCP resource (`application/json`),
whose `instructions` field carries the complete install protocol and whose
`files` array carries each file's `path` (relative to `.opencode/`), `sha256`,
and verbatim `content`. The bundle is generated from the repo's own tree by
the `asdste100-mcp harness-bundle` command and kept in sync by a pre-commit
hook and a CI parity check, so the published bundle always matches the
released `.opencode/` files exactly. The [Add to OpenCode](#add-to-opencode)
section above covers the MCP server setup the harness files pair with — it is
not repeated here.

**Agent-driven install (recommended).** Ask your agent to install the
ASD-STE100 harness files: it reads `asdste100://harness-bundle` (discoverable
via the MCP host's resource listing) and follows the bundle's `instructions`
field — picking its harness config root via the harness's own configuration
skill (OpenCode: `customize-opencode`), writing every file byte-exact
(skipping sha256-identical ones, asking you before overwriting a differing
one), re-verifying every write, and reporting installed/skipped/updated/failed
per file. The install never reads, writes, or merges `opencode.json`.

**What gets installed.** Eight files — the bundle is all-inclusive on
purpose, so the installed dependency closure stays complete as harness
content grows:

- the `ste100-review` skill (`.opencode/skill/ste100-review/SKILL.md`) —
  read-only ASD-STE100 conformance review with a verdict and rule citation
  for each word, rule, and general recommendation, and an annotated text
  (the original of each paragraph, list, and table, then a tag for each
  word, a line for each sentence, and an STE list check for each list);
- the `ste100-review` subagent (`.opencode/agent/ste100-review.md`) — runs
  the review in an isolated, read-only context and returns the full report
  and the annotated text;
- the `/ste100-review` command (`.opencode/command/ste100-review.md`) —
  reviews inline text or files, delegating to the subagent when installed
  (else the skill); for a file `<name>.md` it writes
  `<name>.ste100-review.md` and `<name>.ste100-review-annotated.md` next to it
  (`--annotate issues|full|off`; `--previous <annotation>` compares with a
  previous annotation); the reviewed file never changes;
- the `ste100-rewrite` skill (`.opencode/skill/ste100-rewrite/SKILL.md`) —
  rewrites text to ASD-STE100; accepts a review as input; in strict mode
  it also annotates its own result (source, rewritten text, tags, and
  changes for each block);
- the `ste100-rewrite` subagent (`.opencode/agent/ste100-rewrite.md`) —
  delegated, read-only strict-mode rewrites; returns the rewritten
  annotation after its report;
- the `/ste100-rewrite` command (`.opencode/command/ste100-rewrite.md`) —
  rewrites inline text or a file (strict by default; `--pragmatic`;
  `--review-input <path>`; `--annotate issues|full|off`); for a file
  `<name>.md` it shows a diff and writes `<name>.ste100-rewrite.md` and
  `<name>.ste100-rewrite-annotated.md` (a self-evaluation of the result);
  the source file never changes;
- the `/release` command (`.opencode/command/release.md`);
- the `release-process` skill (`.opencode/skill/release-process/SKILL.md`).

**Manual / Claude Code path.** Claude Code's structurally similar
conventions (one markdown file per agent, command, or skill, YAML
frontmatter plus prose body) make the bundle's files hand-portable: copy each
file's frontmatter and body into the matching `.claude/` file —
`agent/<name>.md` to `.claude/agents/<name>.md`, `command/<name>.md` to
`.claude/commands/<name>.md`, and `skill/<name>/SKILL.md` to
`.claude/skills/<name>/SKILL.md` — translating the OpenCode-only
frontmatter (`mode`, `permission`) by hand. The two permission models do not
map one-to-one — OpenCode carries per-pattern `bash`/`edit` permission rules
(last matching rule wins), while Claude Code's frontmatter takes a coarse
tool allow-list (`tools:`) — so a hand-ported file is a simplified
equivalent, not an automatic translation.

## Development

Local development uses Python 3.14 by default (pinned via `.python-version`);
`requires-python` remains `>=3.11`.

### Install dev dependencies

```bash
uv sync --all-extras
```

### Run linters

```bash
uv run --frozen ruff format --check
uv run --frozen ruff check
uv run --frozen pylint $(git ls-files '*.py')
```

### Run tests

```bash
uv run --frozen python -m unittest discover -v -s tests -t . -p "test_*.py"
```

## Related Projects

This server is part of the ASD-STE100 tooling family:

* [biz.dfch.AsdSte100Vocab](https://github.com/dfch/biz.dfch.AsdSte100Vocab) — the ASD-STE100 Issue 9 vocabulary library
* [biz.dfch.AsdSte100Rules](https://github.com/dfch/biz.dfch.AsdSte100Rules) — the ASD-STE100 Issue 9 ruleset library
* [biz.dfch.AsdSte100Nlp](https://github.com/dfch/biz.dfch.AsdSte100Nlp) — WordNet-based synonym lookup for ASD-STE100 words
* [biz.dfch.AsdSte100Lookup](https://github.com/dfch/biz.dfch.AsdSte100Lookup) — an interactive CLI to look up words and rules
* [biz.dfch.AsdSte100Mcp](https://github.com/dfch/biz.dfch.AsdSte100Mcp) — this repo: an MCP server exposing vocabulary and rules lookup tools

## Make a Release

Releases follow the normative SOP **"Perform a release of
biz.dfch.AsdSte100Mcp"**
(`docs/sop/en/ae/aefccaf9-f2f9-4dfd-a340-2366dd644fa0-perform-a-release-of-biz-dfch-asdste100mcp.md`),
implemented by the staged `scripts/release.sh` and driven by the
`/release` OpenCode command (shipped in the agent harness bundle). The
script is the single source of truth for release mechanics; the SOP wins
where the two ever disagree.

### Automated release (preferred)

Run `/release <version>` (or `/release minor`) in an OpenCode session:
the command drives the stages, performs the agent-judgment steps
(version confirmation, changelog curation, the merge gate, failure
triage), and stops at the maintainer gates. Or drive the stages by hand
from the repo root — every stage is idempotent, so a failed release
resumes from the failed stage:

```bash
bash scripts/release.sh resolve <X.Y.Z|patch|minor|major>  # confirm the target version
bash scripts/release.sh precheck <X.Y.Z>                   # gates (read-only; cleanup report-only under --dry-run)
# ... curate the CHANGELOG.md [Unreleased] section — the agent's/manual
#     step; the script never edits prose (SOP step 3) ...
bash scripts/release.sh bump <X.Y.Z>                       # pyproject.toml + uv lock
bash scripts/release.sh changelog <X.Y.Z>                  # dated section + compare links
bash scripts/release.sh commit-push <X.Y.Z>                # 3-file commit, push dev, wait for CI
bash scripts/release.sh pr-create <X.Y.Z>                  # dev->main PR with the changelog as body
# ... maintainer merge gate: review the PR, then ...
bash scripts/release.sh pr-merge <X.Y.Z>                   # ff-only merge + push, close the PR
bash scripts/release.sh tag-push <X.Y.Z>                   # tag + push (IRREVERSIBLE — publication starts)
bash scripts/release.sh publish-wait <X.Y.Z>               # all four publish.yml jobs
bash scripts/release.sh release-notes <X.Y.Z>              # verify sdist+wheel, set the notes
bash scripts/release.sh status <X.Y.Z>                     # read-only: where does the release stand?
```

`--dry-run` makes the mutating stages report-only; `resolve`,
`precheck --dry-run`, `bump --dry-run`, and `changelog --dry-run` are the
safe first contact with a candidate version.

The precheck gates (SOP step 2): clean `dev` in sync with `origin/dev`;
the fast-forward invariant (`main` an ancestor of `dev`); the latest
"Lint and Test" CI run on `dev` green; the tag absent; `uv lock --check`;
`uv`/`gh` present and `gh` authenticated; the feat closeout gate (every
feat shipped in the window closed out to `status: done`); and the
previous-release branch cleanup (guarded, report-only under `--dry-run`).

### Manual fallback

The same procedure reduced by hand — the SOP's per-step "Manual
fallback" blocks are normative. In short: green CI on `dev` → curate
`[Unreleased]` → bump `pyproject.toml` + `uv lock` → move the changelog
section + compare links → commit exactly `pyproject.toml`, `uv.lock`,
`CHANGELOG.md` as `chore(release): bump version to vX.Y.Z` → push `dev`
→ `git checkout main && git merge --ff-only dev && git push origin main`
→ `git tag vX.Y.Z && git push origin vX.Y.Z` → watch the four publish
jobs → verify the release assets and set the notes. Never use
`--no-ff`, squash, or rebase merges for `dev` → `main`, and never re-tag
to work around a failed publish run (for a transient external failure,
re-run its failed jobs on the same tag).

Pushing the tag triggers the `publish.yml` workflow:

1. Build the sdist and wheel.
2. Publish to **TestPyPI** (environment `testpypi`).
3. Publish to **PyPI** (environment `pypi`), only if TestPyPI succeeded.
4. In parallel (each needs PyPI only): create the **GitHub Release**
   (bare version as its name, sdist + wheel attached) and publish to the
   **MCP Registry** (`publish-to-mcp-registry` job, version patched into
   `server.json` from the tag). The `release-notes` stage then replaces
   the auto-generated release body with the curated changelog section.

Then switch back to `dev` to continue work:

```bash
git checkout dev
```

### Configure Trusted Publishing

The workflow uses OIDC Trusted Publishing — no API tokens or secrets are needed.

#### GitHub: create environments

Go to your repo → **Settings** → **Environments** and create two environments:

| Environment | Recommended protection |
|---|---|
| `testpypi` | None required |
| `pypi` | Add a required reviewer to prevent accidental production releases |

#### TestPyPI

Log in at [test.pypi.org](https://test.pypi.org) → **Your account** → **Publishing** → **Add a new pending publisher**:

| Field | Value |
|---|---|
| PyPI project name | `biz-dfch-asdste100mcp` |
| Owner | `dfch` |
| Repository | `biz.dfch.AsdSte100Mcp` |
| Workflow name | `publish.yml` |
| Environment | `testpypi` |

#### PyPI

Log in at [pypi.org](https://pypi.org) → **Your account** → **Publishing** → **Add a new pending publisher**:

| Field | Value |
|---|---|
| PyPI project name | `biz-dfch-asdste100mcp` |
| Owner | `dfch` |
| Repository | `biz.dfch.AsdSte100Mcp` |
| Workflow name | `publish.yml` |
| Environment | `pypi` |

### MCP Registry Publishing

The `publish-to-mcp-registry` job uses GitHub OIDC authentication and does not require additional setup — it will automatically publish to the [official MCP Registry](https://registry.modelcontextprotocol.io/) once the package is live on PyPI.

Verify your server is registered:

```bash
curl "https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.dfch/biz-dfch-asdste100mcp"
```

## License

[AGPL-3.0-or-later](LICENSE)
