---
classification: null
created: '2026-12-27T09:53:57.379+01:00'
id: feat-3-agent-harness-bundle
status: done
type: feat
updated: '2026-12-27T14:34:23.482+01:00'
version: 1.0.0
---

# Feature: Agent harness bundle

## Plan

### Overview

Port the agent harness deployment mechanism from the sibling repo `biz.dfch.SpecMgr` (feat-167-mcp-lifecycle-commands-2, Phase 130) to this repo: package every markdown file under `.opencode/{agent,command,skill}/` into one deterministic, committed bundle that the `asdste100://harness-bundle` MCP resource serves verbatim; an agent in the consuming harness installs the files into its config root by following the bundle's `instructions` protocol. The seed content is the `ste100-rewrite` skill and subagent, committed verbatim on this branch's setup commit (`2fb223e`); their former `doc/` location was untracked and no longer exists anywhere. Tracking issue: #3.

### Requirements

- REQ-001: The harness tree `.opencode/{agent,command,skill}/` is the canonical, tracked content. Seed: `.opencode/skill/ste100-rewrite/SKILL.md` and `.opencode/agent/ste100-rewrite.md`, committed verbatim on this branch's setup commit (`2fb223e`); the former `doc/` source was untracked and no longer exists, so no removal work remains. During implementation the agent's "Deployment note" is adapted to the bundle install flow (Task 100.100).

- REQ-002: Generator CLI: a `[cli]`-only module (`src/biz/dfch/asdste100mcp/harness_bundle.py`, no `mcp` import) providing `asdste100-mcp harness-bundle`: enumerates every `*.md` recursively under exactly `.opencode/{agent,command,skill}/` (exact singular top-level names, sorted by `.opencode/`-relative path); stray `*.md` at the `.opencode/` top level or under non-scoped directories (e.g. `node_modules/`) is never bundled, and each stray top-level entry yields at most one bounded stderr warning carrying its recursive markdown count (one warning per directory, never per file — the list stays bounded regardless of tree size); writes the deterministic bundle `{"instructions": <module constant>, "files": [{"path", "sha256", "content"}]}` (`json.dumps(indent=2, ensure_ascii=False)` + trailing newline, no timestamps; each `sha256` is the hex digest of the UTF-8 bytes of the file's verbatim text) to `src/biz/dfch/asdste100mcp/data/harness_bundle.json`, creating the output path's parent directories when missing (the `data/` directory does not exist on a fresh checkout), plus a summary line. A scoped subdirectory that does not exist (the seed tree has no `command/`) contributes nothing — silent skip; only a missing `.opencode/` root is a usage error. Usage errors (missing `.opencode/`, undecodable scoped file, unwritable output) each produce one deterministic stderr message, exit 2, nothing written.

- REQ-003: CLI wiring without breaking the server surface: restructure `cli.py` to `@app.callback(invoke_without_command=True)` carrying the existing server options (transport/host/port/env/file/rules-file incl. their envvar bindings); when no subcommand is invoked the server starts exactly as before; register the generator via `app.command()(harness_bundle)`.

- REQ-004: MCP resource `asdste100://harness-bundle` (`application/json`, `resources/harness_bundle.py`): reads the packaged bundle fresh on every call via `importlib.resources`, guards with a fail-fast `json.loads` (no dedicated model), returns the raw text unchanged; registered in `resources/__init__.py` so the existing side-effecting import chain in `server.py` loads it.

- REQ-005: Packaging: `pyproject.toml` `[tool.setuptools.package-data]` gains `"data/*.json"` for `biz.dfch.asdste100mcp`; the generated bundle is committed.

- REQ-006: Drift guards: a first-ever `.pre-commit-config.yaml` for this repo with an `asdste100-harness-bundle` hook (entry: `bash -c 'uv run --frozen asdste100-mcp harness-bundle && git diff --exit-code -- src/biz/dfch/asdste100mcp/data/harness_bundle.json'`, `language: system`, `pass_filenames: false`, `files: ^\.opencode/(agent|command|skill)/.*\.md$`) plus a CI parity step on one matrix leg of `.github/workflows/ci.yml`; `pre-commit` added to the dev extra and `uv.lock` regenerated (`uv lock`), because CI installs with `uv sync --frozen --all-extras` and a stale lock breaks every matrix leg.

- REQ-007: Tests (unittest, mirroring `tests/` layout): generator contract (determinism across two runs, enumeration completeness and ordering, exclusions incl. `node_modules/`/`package.json`/stray top-level `*.md`, bounded stray-warning behavior, bundle shape incl. the sha256 hashing basis, usage errors exit 2, first run creating a missing output directory, silent skip of an absent scoped subdirectory), a file-count pin (updated in the same commit as any harness content change), a drift pin (committed bundle byte-identical to a fresh generation), the resource (serves the on-disk bundle byte-identically, parseable), and CLI dispatch (no-args callback starts the server; `harness-bundle` generates).

- REQ-008: Docs: README gains an "Installing the harness files" section after "Add to OpenCode" (agent-driven install, what gets installed, manual/Claude-Code hand-port path), adds the section to the README Table of Contents, and gains a Resources table row; AGENTS.md documents the new module/resource/data file/CLI change/hook; CHANGELOG `[Unreleased]` entry. No `server.json` change (env-var-only manifest, per the SpecMgr finding).

- REQ-009: (discretionary) a `justfile` following the GraphMgr convention (one recipe per gate: `default`, `lint`, `test`, `harness-bundle`); CI integration optional for now.

- REQ-010: An end-to-end install walkthrough, led by the user in a fresh agent session, demonstrates installing the bundle into a temporary harness config root following only the `instructions` field: byte-exact writes verified by sha256, skip behavior against a pre-identical file, ask-before-overwrite against a pre-differing file; the session transcript is committed as a fixture under `tests/fixtures/` (SpecMgr Task 130.150 precedent).

### Acceptance Criteria

- [x] ACC-001: for REQ-001 — `git ls-files .opencode/` on the branch lists exactly the two seed files under their scoped paths; the agent file's Deployment note references the bundle install flow and the seeded skill path (`.opencode/skill/ste100-rewrite/SKILL.md`).

- [x] ACC-002: for REQ-002 — two consecutive runs over an unchanged tree produce a byte-identical `src/biz/dfch/asdste100mcp/data/harness_bundle.json`; the JSON has the required shape with `files` sorted by path and each `sha256` equal to the hex digest of the UTF-8 bytes of its `content`; stray warnings number at most one per stray top-level entry; each usage error exits 2 with one deterministic stderr message and writes nothing.

- [x] ACC-003: for REQ-003 — `asdste100-mcp` (no args), `asdste100-mcp --transport sse --host localhost --port 8000`, and the `--file`/`--rules-file`/env-var invocations behave exactly as before (server starts); `asdste100-mcp harness-bundle` regenerates the bundle; `--help` lists both surfaces.

- [x] ACC-004: for REQ-004 — an MCP client listing resources sees `asdste100://harness-bundle` (`application/json`); reading it returns the on-disk bundle byte-identically and the returned text `json.loads`-parses.

- [x] ACC-005: for REQ-005 — a built wheel / non-editable install contains `biz/dfch/asdste100mcp/data/harness_bundle.json`, reachable via `importlib.resources`.

- [x] ACC-006: for REQ-006 — the pre-commit hook passes on a clean tree and fails when the bundle drifts; the CI parity step runs the same regenerate + diff check on one matrix leg; `pre-commit` is in the dev extra and `uv.lock` is refreshed (`uv sync --frozen --all-extras` succeeds).

- [x] ACC-007: for REQ-007 — the unittest suite covers all pinned behaviors and passes on Python 3.11, 3.12, and 3.13.

- [x] ACC-008: for REQ-008 — README, AGENTS.md, and CHANGELOG carry the documented updates; `server.json` is unchanged.

- [x] ACC-009: for REQ-009 — if adopted: `just --list` shows the gate recipes and `just lint`/`just test`/`just harness-bundle` run the corresponding commands; otherwise the plan records the deferral.

- [x] ACC-010: for REQ-010 — the committed fixture transcript shows a fresh agent session installing both seed files byte-exact into a temp harness root (each written file's sha256 matching the bundle's), skipping a pre-identical file, and asking before overwriting a differing one.

### Scope

#### Included

- The generator module, CLI command wiring, package-data entry, and the committed generated bundle.

- The `asdste100://harness-bundle` resource and its registration.

- The two seed harness files (ste100-rewrite skill + agent) — already committed on this branch — and the Deployment-note adaptation.

- The pre-commit drift hook, the CI parity step, and the test suite.

- README/AGENTS.md/CHANGELOG documentation updates.

- The discretionary justfile (REQ-009).

#### Explicitly Out Of Scope

- An SOP for adding/changing harness files (follow-up feat; `biz.dfch.SpecMgr` feat-0-harness-bundle-sop precedent).

- Bundling non-markdown assets (the enumeration carries `*.md` only — a recorded design gap, not fixed here).

- An install CLI, `--force`, or sibling-directory detection (deliberately rejected in the SpecMgr 2026-10-31 re-scope: the agent-driven install over the resource replaces it).

- MCP prompts for the install flow (OpenCode exposes MCP tools but not prompts to the agent — verified in SpecMgr).

- Restructuring CI into GraphMgr's one-recipe-per-job gate model (the justfile is a local entry point unless extended later).

- Release, version bump, or publish (separate release SOP domain).

### Dependencies

#### Depends On

- None — the mechanism is self-contained on `dev` (7cb4b59).

#### Blocks

- Follow-up feats that add harness content (e.g. the harness-files SOP), which need the bundle/generator/guard machinery in place.

### Design Notes

Source pattern: SpecMgr feat-167-mcp-lifecycle-commands-2 Phase 130 (REQ-007/008/009, Tasks 130.100–130.170) plus the feat-0-harness-bundle-sop findings. Carried-over design facts:

- Root-canonical, single generated bundle file: the wheel only ships `src/`, so the installable harness files are a generated package-data artifact; the repo's `.opencode/` tree stays the canonical working copy.

- Agent-driven install over the resource's `instructions` field is the entire install protocol: config root via the harness's own configuration skill, target = root + `path` (existing plural-variant directory wins, ask on ambiguity), byte-exact writes, sha256 skip/ask/verify loop, per-file installed/skipped/updated/failed report, never touch `opencode.json`. The bundle is all-inclusive by design (dependency closure across agents/commands/skills).

- Known trap (from the SpecMgr SOP feat): the file-count pin test must be updated in the same commit as any harness content change, or the pre-commit hook, the CI parity step, and the test suite all fail.

- The E2E install walkthrough fixture requires a user-led fresh agent session (SpecMgr Task 130.150 precedent) — the implementing agent cannot self-produce it.

This repo's specifics:

- The CLI is currently a single collapsed command (`serve`): adding a second command requires the `invoke_without_command` callback restructure (decision A) to keep the documented no-args server start working.

- Resources register via `resources/__init__.py` + the trailing `from . import resources, tools` in `server.py` (AGENTS.md Common Tasks step 4).

- Package-data currently declares only `data/*.jsonl`, and the `data/` directory itself does not exist on a fresh checkout — the generator must create it. `.opencode/node_modules` exists only as untracked state in the main checkout, not in this branch's tracked tree or in CI checkouts: there it triggers exactly one bounded stray warning (one per stray entry, carrying its recursive count); a default run on the branch tree emits zero stray warnings. The exclusion tests remain fixture-based.

- CI matrix is 3.11–3.13; the parity step pins one leg (SpecMgr pins its 3.13 leg).

- justfile precedent (GraphMgr): "the one entry point for the gates, locally and in CI: each gate is one recipe, each CI job runs exactly one `just <recipe>`"; gate scripts in `scripts/gates/`, versions in `tools/versions.env`. Only the lightweight justfile is in scope here.

### Related Decisions

- None yet — the port decisions A/B/C are recorded under Progress > Decisions Made.

### Task List

#### Phase 100: Harness content

- [x] Task 100.100: Adapt the `ste100-rewrite` agent's "Deployment note" to the bundle install flow and fix its two stale details: the skill reference (`ste100-skill.md` → the seeded `.opencode/skill/ste100-rewrite/SKILL.md`) and the "copy this file to `.opencode/agent/ste100-rewrite.md`" instruction (the file already lives there — describe installation via the `asdste100://harness-bundle` resource instead). The seed content is already committed (`2fb223e`); `doc/` no longer exists anywhere, so nothing is removed.

#### Phase 110: Bundle mechanism

- [x] Task 110.100: Generator module `src/biz/dfch/asdste100mcp/harness_bundle.py` (`[cli]`-only, no `mcp` import): deterministic generator + `INSTRUCTIONS` protocol constant; restructure `cli.py` (callback with the existing server options + `app.command()(harness_bundle)`); add `"data/*.json"` to pyproject package-data; run the command and commit the generated `data/harness_bundle.json`.

- [x] Task 110.110: Resource `resources/harness_bundle.py` (`asdste100://harness-bundle`) + registration in `resources/__init__.py`.

- [x] Task 110.120: Tests: generator contract, file-count pin, drift pin, resource, CLI dispatch (unittest, `tests/` layout).

- [x] Task 110.130: Drift guards: first `.pre-commit-config.yaml` + `asdste100-harness-bundle` hook; CI parity step on one matrix leg; `pre-commit` in the dev extra; regenerate `uv.lock` (`uv lock`) so `uv sync --frozen --all-extras` keeps working.

#### Phase 120: Documentation and wrap-up

- [x] Task 120.100: README "Installing the harness files" section (positioned after "Add to OpenCode") + Table of Contents entry + Resources row; AGENTS.md updates; CHANGELOG `[Unreleased]`.

- [x] Task 120.110: Quality gates: ruff format/check, pylint (advisory), unittest on 3.11/3.12/3.13.

- [x] Task 120.120: Discretionary justfile (GraphMgr convention): `default`, `lint`, `test`, `harness-bundle` recipes.

- [x] Task 120.130: E2E install walkthrough with a user-led fresh agent session against a temp harness root (byte-exact writes, sha256 skip/ask behavior); commit the transcript as a fixture. Requires the user.

## Progress

### Current Status

**As of 2026-12-27**: Done — PR #6 merged into dev (2c9fb9c); orchestrator verification confirmed complete by the maintainer; E2E fixture covers skip, ask/overwrite, and fresh-install branches. Feature closed.

### Blockers

- None open — the former Task 120.130 blocker (user-led fresh session) was resolved by delegation: the user directed the orchestrator to run the walkthrough in a fresh agent session (2026-12-27); the transcript fixture is committed under `tests/fixtures/harness-bundle/`.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27T14:34:23.482+01:00 - PR #6 merged; feature closed

- PR #6 (feat-3-agent-harness-bundle) merged into dev (2c9fb9c); the PR was CI-green on all legs and mergeable-clean before the merge.
- Orchestrator verification confirmed complete by the maintainer; status set to done.
- PR #6 link added under Related PRs / Commits.

#### 2026-12-27T12:14:48.390+01:00 - E2E fixture extended: fresh-install run

Extended `tests/fixtures/harness-bundle/e2e-install-walkthrough.md` with Run 3 — a fresh install into a virgin temp root (`/tmp/opencode/harness-e2e-fresh/`, nothing pre-seeded) — exercising the instructions' most common branch that runs 1/2 never hit: target absent → create parent directories, write `content` byte-exact, re-read and sha256-verify. The bundle was re-fetched via the preferred MCP resource route (live stdio server spawn + `mcp` SDK client; resource text byte-identical to the committed bundle, sha256 `218ec7c4…`), and a generator sanity run confirmed the committed bundle is current (console marker now ASCII-safe: `Wrote 2 harness file(s) (50538 bytes) to …`). Both files reported **installed** with post-write sha256 verification (`4c8721a3…` and `7c730304…` == expected); `opencode.json` was never read, written, or merged; temp root and scripts removed afterwards. Runs 1/2 are history and untouched; only the fixture and this README are modified, nothing committed.

#### 2026-12-27T12:10:24.346+01:00 - Review follow-ups applied

Applied the feat-reviewer follow-ups (verdict ship-with-follow-ups; the user approved fixing all items). The `asdste100-harness-bundle` pre-commit hook now carries `always_run: true`, so deletion-only commits of bundled files regenerate too (pre-commit skips deleted paths; verified both ways: without the flag a staged deletion was skipped, with it the hook runs and fails on the stale bundle). `tests/test_cli.py` gains the two missing pins the docstring claimed: an envvar-binding test (`ASDSTE100_MCP_TRANSPORT=sse` reaches the server start with no options) and a `-h` alias test (binds `--host`, not help) — removing either the `envvar=` binding or the alias now fails the suite. `server.py`'s module docstring lists the `asdste100://harness-bundle` resource. The pre-commit setup command is aligned on `uv run --frozen --all-extras pre-commit install` (AGENTS.md; the yaml header already used it). The generator's console markers are ASCII-safe (`warning:` prefix replaces `⚠`, `✓` dropped) so a cp1252 stream cannot abort the run against the no-traceback contract — the bundle file and the `INSTRUCTIONS` constant are untouched and the committed bundle stays byte-identical. Nested junk under scoped dirs is documented as bundled (module docstring + AGENTS.md; REQ-002 pins the literal enumeration scope). Symlink containment: a scoped markdown candidate whose resolved target escapes the resolved `.opencode/` tree is skipped and warned (one per escaping entry), with a fixture test. Gates: ruff format/check green; unittest 128 tests OK on 3.11/3.12/3.13; hook checks (clean/drift/deletion) behave as pinned; the committed bundle sha256 is unchanged (`218ec7c4…`).

#### 2026-12-27T11:57:28.509+01:00 - CI fix: ANSI-independent CLI help assertions

GitHub Actions' `FORCE_COLOR` made typer/rich color the CliRunner help output, splitting option names with ANSI escapes; the help-surface assertions now strip ANSI sequences so they hold with and without forced color.

#### 2026-12-27T11:49:34.855+01:00 - Phase 120 wrap-up complete

Task 120.130 done. E2E install walkthrough executed in a fresh agent session (spawned by the orchestrator under the user's advance delegation — the delegation doubles as the protocol's ask-equivalent approval to overwrite a differing file and is recorded as such in the fixture) and captured as the fixture `tests/fixtures/harness-bundle/e2e-install-walkthrough.md`. The session obtained the bundle via the preferred MCP resource route: it spawned this branch's server over stdio (`uv run --frozen asdste100-mcp`) and, with an `mcp` SDK 2.0.0 client, confirmed `asdste100://harness-bundle` lists as `application/json`, its returned text parses, both file entries' sha256 values are self-consistent, and the resource text is byte-identical to the committed on-disk bundle (sha256 `218ec7c4…`); the on-disk fallback was not needed. The install followed the bundle's `instructions` field only, into a fresh temp harness root: the pre-seeded identical `agent/ste100-rewrite.md` was skipped (on-disk sha256 `4c8721a3…` == expected); the pre-seeded differing `skill/ste100-rewrite/SKILL.md` raised the protocol's ask (exit 3, nothing overwritten) and, under the recorded standing approval, was overwritten and re-read-verified to sha256 `7c730304…` == expected; independent final checks confirmed both installed files byte-exact against the bundle content. `opencode.json` was never read, written, or merged; nothing outside the temp root (removed after the run) and the fixture was modified. ACC-010 is satisfied by the fixture; the ACC boxes are untouched (orchestrator checks those). Uncommitted in the working tree for orchestrator review.

#### 2026-12-27T11:39:38.000+01:00 - Phase 120 complete

Tasks 120.100/120.110/120.120 done (120.130 stays reserved for the user). README: new H2 "Installing the harness files" immediately after "Add to OpenCode" (mechanism; agent-driven install via the resource's `instructions` field; what gets installed — the ste100-rewrite skill + subagent, all-inclusive on purpose; manual/Claude-Code hand-port path with the permission-model gap), TOC entry after "Add to OpenCode", Resources table row for `asdste100://harness-bundle`. AGENTS.md: "Regenerate the harness bundle" developer command; CLI-entry bullet notes the `invoke_without_command` callback + `harness-bundle` subcommand; `resources/harness_bundle.py` resource bullet (package-data `data/*.json`); new "Harness bundle" Key Architecture subsection (canonical `.opencode/{agent,command,skill}/` tree, generator, resource, add/change procedure, drift guards — pre-commit hook + CI parity on the 3.13 leg — and the count-pin trap); `pre-commit` in the dev extra; CI-trigger parity note; package-data `*.json` in Package Publishing; pyproject line references corrected for the Phase 110 drift (`:96` → `:97` entry point, `:99` → `:100` line length; `:7` version unchanged). CHANGELOG: `[Unreleased]` Added block (generator command, resource, `.opencode/` harness tree with the ste100-rewrite skill + agent, drift guards; plain entries — previous releases cite no feat/issue ids). justfile (REQ-009, adopted): `default`/`lint`/`test`/`harness-bundle` recipes, GraphMgr convention, no SPDX header (repo convention: no REUSE.toml, no SPDX in other non-Python files). Gates: ruff format/check green; pylint advisory 9.73/10 (only the pre-existing cyclic-import warnings); unittest 125 tests OK on 3.11/3.12/3.13; `just --list`/`lint`/`test`/`harness-bundle` all succeed and the regenerated bundle is byte-identical (clean `git status`). Uncommitted in the working tree for orchestrator review.

#### 2026-12-27T11:32:02.000+01:00 - Phase 110 complete

Tasks 110.100–110.130 done. New `src/biz/dfch/asdste100mcp/harness_bundle.py` (`[cli]`-only, no `mcp` import): deterministic generator (`generate_bundle_text`, `harness_bundle` command), bounded stray warnings (one per stray top-level entry carrying its recursive markdown count), the `INSTRUCTIONS` install-protocol constant adapted from SpecMgr (six steps, `customize-opencode` config-root step, plural-variant handling, byte-exact writes, sha256 skip/ask/verify, per-file report, never touch `opencode.json`, README "Add to OpenCode" reference), usage errors exit 2 with one deterministic stderr message and nothing written, LF output with parent-directory creation. `cli.py` restructured to `@app.callback(invoke_without_command=True)` carrying the server options verbatim (envvar bindings, defaults, the `-h` host alias) with `app.command()(harness_bundle)`; the no-args server surface is unchanged. New `resources/harness_bundle.py` (`asdste100://harness-bundle`, `application/json`, fresh `importlib.resources` read per call, fail-fast `json.loads`, raw text returned unchanged) registered in `resources/__init__.py`; `server.py` untouched. `pyproject.toml`: `"data/*.json"` package-data + `pre-commit` dev extra; `uv.lock` regenerated. Generated `src/biz/dfch/asdste100mcp/data/harness_bundle.json` (2 files, the seed tree). Tests: `tests/test_harness_bundle.py` (generator contract, file-count pin = 2, drift pin, exclusions, stray-warning boundedness, usage errors, directory creation, silent skip), `tests/resources/test_harness_bundle.py` (byte-identical + parseable), `tests/test_cli.py` (help lists both surfaces, no-args callback starts the server via a mocked `mcp.run`, `harness-bundle` dispatches and generates). First-ever `.pre-commit-config.yaml` with the `asdste100-harness-bundle` hook; CI parity step on the 3.13 matrix leg. Suite green on 3.11/3.12/3.13 (125 tests); ruff format/check green; pre-commit hook passes clean and fails on simulated drift. Uncommitted in the working tree for orchestrator review.

#### 2026-12-27 11:26:17.000+01:00 - Phase 100 complete

Task 100.100 done: rewrote the `## Deployment note` section of `.opencode/agent/ste100-rewrite.md` for the bundle install flow — the file is distributed via the `asdste100://harness-bundle` MCP resource (its `instructions` field is the complete install protocol; each `files` entry carries `path` relative to `.opencode/`, `sha256`, and verbatim `content`); an agent in the consuming harness installs each file byte-exact into the harness config root (project `.opencode/` or global `~/.config/opencode/`), skipping sha256-identical files and asking before overwriting differing ones, never touching `opencode.json`. Fixed both stale details: the skill reference is now `.opencode/skill/ste100-rewrite/SKILL.md` (distributed in the same bundle), and the "copy this file to ..." instruction is dropped (the agent already lives at the canonical repo path `.opencode/agent/ste100-rewrite.md`). The optional-subagent positioning (skill is self-sufficient; deploy only for isolated delegated strict-mode execution via `task` with `subagent_type: "ste100-rewrite"`) is kept. Frontmatter and all other sections untouched. No mechanism code — the resource/generator lands in Phase 110. Uncommitted in the working tree for orchestrator review.

#### 2026-12-27 10:45:00.000+01:00 - Refinement fixes applied

Applied the refine-feature report (E1, G1–G5, D1, I1–I4). Corrections: seed provenance fixed (the setup commit `2fb223e` is a pure addition — the former `doc/` source was untracked and no longer exists, so no removal work remains; REQ-001, Task 100.100, ACC-001, and Scope reworded); REQ-010/ACC-010 added so the E2E walkthrough task (120.130) has coverage; `uv.lock` regeneration pinned for the new `pre-commit` dev dependency (REQ-006, ACC-006, Task 110.130); generator contract pinned for output-directory creation, silent skip of an absent scoped subdirectory, bounded stray warnings (one per stray top-level entry, carrying its recursive count), and the sha256 hashing basis (REQ-002, ACC-002, REQ-007); Design Notes `node_modules` claim corrected (untracked in the main checkout only; zero stray warnings on the branch tree and in CI). Additions: README TOC entry (REQ-008, Task 120.100), the two stale Deployment-note details named in Task 100.100, sibling-repo qualification for cited sources (More Information). I5 (promoting decisions A/B/C to DEC artifacts) deferred — the decisions remain recorded under Decisions Made.

#### 2026-12-27 10:20:00.000+01:00 - Renamed to feat-3-agent-harness-bundle

Corrected the feat id from `feat-0-agent-harness-bundle` to `feat-3-agent-harness-bundle`: the
number is the GitHub issue id (issue #3), following the SpecMgr convention observed there
(`feat-167-mcp-lifecycle-commands-2` tracks issue #167; `feat-0-*` ids are used for feats
without a tracking issue). Branch, worktree directory, and the issue #3 body updated
accordingly.

#### 2026-12-27 10:05:00.000+01:00 - Created

Plan drafted from the examination of the SpecMgr mechanism (feat-167 Phase 130 requirements/tasks, the feat-0-harness-bundle-sop findings, `commands/harness_bundle.py`, `general/resources/harness_bundle.py`, the pre-commit hook, and the CI parity step) and the user's decisions A (mirror the SpecMgr CLI), B (bundle the two existing content files), C (pre-commit hook; justfile per GraphMgr if it helps).

### Decisions Made

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27T11:39:38.000+01:00 - justfile adopted

REQ-009's discretionary justfile adopted per the user's "if it helps" delegation (port decision C) — orchestrator decision 2026-12-27. Lightweight gate-recipe form (`default`, `lint`, `test`, `harness-bundle`), GraphMgr convention (one entry point for the gates: each gate is one recipe), not the full gate-scripts machinery (out of scope); CI integration not wired. No SPDX header lines: this repo has no REUSE.toml and no SPDX headers in its other non-Python files.

#### 2026-12-27T11:32:02.000+01:00 - Phase 110 implementation choices

- The unwritable-output usage-error test blocks the output path with a regular file (the `data/` directory path created as a plain file) instead of the reference's `chmod 0o555` + root skip: deterministic and works even when the suite runs as root.

- The pre-commit hook and the CI parity step use plain `uv run --frozen asdste100-mcp harness-bundle` (no `--all-extras`, no Python pin): the generator needs only the runtime dependencies, and `json.dumps` output is byte-stable across 3.11–3.13, so the parity leg needs no version pin (unlike SpecMgr's docs steps).

(User-directed phase scope; details in the Phase 110 completion entry under Updates.)

#### 2026-12-27 10:00:00.000+01:00 - Port decisions A/B/C

- A — CLI: mirror SpecMgr: `asdste100-mcp harness-bundle` via an `invoke_without_command` callback restructure; the documented server-start surface stays unchanged.

- B — Content: bundle the two existing `doc/` artifacts (`ste100-rewrite` skill + agent) as the seed harness tree.

- C — Guards: add the pre-commit drift hook; add a `justfile` per the GraphMgr convention if it helps.

(User decisions, 2026-12-27.)

### Related PRs / Commits

- [Issue #3](https://github.com/dfch/biz.dfch.AsdSte100Mcp/issues/3): tracking issue.
- [PR #6](https://github.com/dfch/biz.dfch.AsdSte100Mcp/pull/6): implementation PR for this feature; merged into dev (2c9fb9c).

- Setup commits on `feat-3-agent-harness-bundle`: the feature plan and the verbatim seed content.

### More Information

- SpecMgr sources (sibling repo `biz.dfch.SpecMgr`): `.specmgr/feat/feat-167-mcp-lifecycle-commands-2/README.md` (REQ-007/008/009, Phase 130 Tasks 130.100–130.170, Design Notes), `.specmgr/feat/feat-0-harness-bundle-sop/README.md` (count-pin trap), `src/biz/dfch/specmgr/commands/harness_bundle.py`, `src/biz/dfch/specmgr/general/resources/harness_bundle.py`, `.pre-commit-config.yaml` (`specmgr-harness-bundle`), `.github/workflows/ci.yml` (parity step).

- GraphMgr source (sibling repo `biz.dfch.GraphMgr`): `justfile` (gate = one recipe; each CI job runs exactly one `just <recipe>`).

- This repo's conventions: AGENTS.md (Common Tasks step 4 — registration import at the end of `server.py`; multi-version test command).
