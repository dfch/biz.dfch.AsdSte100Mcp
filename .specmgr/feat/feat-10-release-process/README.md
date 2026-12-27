---
classification: null
created: '2026-12-27T14:37:30.000+01:00'
id: feat-10-release-process
status: done
type: feat
updated: '2026-12-27T15:05:49.446+01:00'
version: 1.0.0
---

# Feature: Release process (SOP + staged release script + /release command)

## Plan

### Overview

Port the release machinery of the sibling repo `biz.dfch.SpecMgr` to this repo, adapted to its specifics, so that every release follows one normative, tested, idempotent procedure instead of the hand-run README steps. Four deliverables: (1) this repo's first `sop` document — the release procedure, adapted from SpecMgr SOP `98537416-0e6e-4a02-925f-974a17bfa10a`; (2) `scripts/release.sh`, the staged idempotent stage implementation, plus its fake-`gh`-shim test suite `tests/test_release_sh.py`; (3) the `/release` OpenCode command (`.opencode/command/release.md`), which joins the canonical harness tree and therefore the shipped harness bundle (2 → 3 files, count pin updated in the same commit); (4) docs sync — README "Make a Release" rewritten around the SOP/script, AGENTS.md updated, and a CHANGELOG `[Unreleased]` entry. The first consumer is the v3.1.0 release (harness bundle + Python 3.14 default + doc fixes), executed through the new machinery after this feature lands on `dev`.

Tracking issue: #10.

### Requirements

- REQ-001: Release SOP document — this repo's first `sop` document under `docs/sop/en/` (specmgr store, sharded path), adapted from SpecMgr SOP `98537416-…`: Purpose, Scope, Definitions, Roles and Responsibilities, Safety and Precautions, Procedure (nine steps mapped one-to-one onto the stages of `scripts/release.sh`), More Information, and Updates sections. Adaptations: three-file release commit (`pyproject.toml`, `uv.lock`, `CHANGELOG.md`); no `reuse lint` / `check_notice.py` / SPDX-listing items (no REUSE machinery in this repo — repo convention); modern `gh` call sites allowed (`gh` 2.46.0 here, not SpecMgr's 2.4.0) while keeping the deterministic local `git merge --ff-only` + direct-push merge; publication wait adapted to this repo's job graph (TestPyPI → PyPI → {GitHub Release ∥ MCP Registry}, the last two in parallel); feat closeout gate and previous-release branch cleanup retained. Status at delivery is `draft`; activation (`active` + an Updates entry) happens after the first release executed under it succeeds (v3.1.0) — the SpecMgr precedent (activated after v0.15.0).

- REQ-002: `scripts/release.sh` — staged, idempotent stage implementation with the SpecMgr stage names: `resolve`, `precheck`, `bump`, `changelog`, `commit-push`, `pr-create`, `pr-merge`, `tag-push`, `publish-wait`, `release-notes`, `status` (plus `help`). Every stage is idempotent (a completed stage reports success and exits); a failed release resumes from the failed stage, never from `resolve`. `--dry-run` makes the mutating stages report-only. A `BASH_SOURCE` dispatch guard lets the test suite source the helpers without executing main. Precheck sub-items, in order: (a) checkout on `dev`, clean tree, in sync with `origin/dev`; (b) fast-forward invariant (`origin/main` an ancestor of `origin/dev`); (c) latest CI run on `dev` green — workflow name "Lint and Test", event `push`, branch `dev` (the name+event filter keeps dependabot and pull_request runs out, per the SpecMgr v0.35.0 incident), polling while in flight; (d) tag `vX.Y.Z` absent locally and on `origin`; (e) `uv lock --check` passes; (f) `uv` and `gh` present, `gh` authenticated; (g) feat closeout gate — every `.specmgr/feat/feat-*/` folder whose implementation merged into the current release window (`vPrev..HEAD`, `vPrev` the latest tag reachable from `dev`; `HEAD` with no tag) is `status: done`, "merged" meaning the newest merged PR under the folder id (exact id, extended by the `feat-<NNN>-` issue-prefix fallback for renamed branches) whose delivery commit is an ancestor of `HEAD` but not of `vPrev`; a violation fails the precheck with one actionable line per offending feat; (h) previous-release branch cleanup — stale local/`origin` `feat-*`/`fix/*` branches whose delivery commit is an ancestor of `vPrev`, deleted on each side with the four guards (worktree-checked-out, no merged PR, in-window delivery, local≠origin tips), report-only under `--dry-run`. The gate runs before the cleanup, so a gate failure mutates no ref. No reuse/notice sub-items. `bump`: set the `version` field of `pyproject.toml` (assert exactly one version line; refuse if the current version already equals the target), run `uv lock`, and assert the resulting `uv.lock` diff is only the root package's version line. `changelog`: mechanically move the `[Unreleased]` content into a new dated section `## [X.Y.Z] - YYYY-MM-DD` directly under a re-emptied `## [Unreleased]` (refusing an empty section without explicit confirmation), and update the compare-link block (add `[X.Y.Z]` pointing at `compare/vPrev...vX.Y.Z`, repoint `[Unreleased]` to `vX.Y.Z...HEAD`) — this repo's CHANGELOG uses compare links, unlike SpecMgr's. `commit-push`: assert the working-tree changes are exactly the three release files, commit as `chore(release): bump version to vX.Y.Z`, push `dev`, and wait for the push-triggered CI run (30 s polling). `pr-create`: create or resume the `dev` → `main` pull request with the dated changelog section as its body, wait until the checks are green (distinguishing pending from failing by parsing the output, per the SpecMgr v0.35.0 incident), and print the PR URL and head SHA without merging. `pr-merge`: wait until the checks are green, assert the fast-forward invariant, merge locally with `git merge --ff-only` of `origin/dev` on `main` and push `main` directly (GitHub's merge-commit method cannot be relied on to fast-forward — the SpecMgr v0.16.0 incident), close the pull request afterwards via a hardened close helper (bounded state-read retry; skip when already merged/closed; state-keyed re-verify — the SpecMgr v0.15.0/v0.35.0/v0.36.0 close-race incidents), and re-assert `origin/main == origin/dev`. `tag-push`: check out `main`, `git pull --ff-only`, create the lightweight tag `vX.Y.Z` at `main`'s HEAD, push the tag, and switch back to `dev`. `publish-wait`: locate the publication run by workflow name "Publish to PyPI" plus the tag's commit SHA, and wait for all four jobs (publish-to-testpypi, publish-to-pypi, create-github-release, publish-to-mcp-registry — the last two run in parallel here) to complete, polling every 30 s; a failed job reports the run URL (the remedy for a transient external failure is re-running the failed jobs on the same tag, never re-tagging). `release-notes`: verify the GitHub Release exists with the sdist and wheel assets attached (no SPDX listing — no reuse machinery here), set the release notes body to the dated changelog section through `gh api` (body-only PATCH, name-blind "already set" check, CRLF-tolerant comparison); the release name stays the bare version string the workflow sets. `status <X.Y.Z>`: show where the release stands (version, tag, PR, publication run, release assets).

- REQ-003: `tests/test_release_sh.py` — a fake-`gh`-shim unittest suite ported from SpecMgr's `tests/test_release_sh.py`, sourcing the script's helpers through the `BASH_SOURCE` dispatch guard; no network and no real `gh` calls. Pins at minimum: the release-notes body-only PATCH, the name-blind "already set" check, and the rejection of a second positional; the pending-vs-failing check-parsing; the close-race hardening; the changelog stage (empty-section refusal, dated-section move, compare-link update); the bump stage's version-line-only `uv.lock` assertion; and the three-file commit assertion. The suite runs under `unittest discover` on Python 3.11–3.14.

- REQ-004: `.opencode/command/release.md` — the `/release` OpenCode command, adapted from SpecMgr's: parse the input (a version spec `X.Y.Z` or a bump keyword, optionally `--dry-run`, asking for the version when none was given); resolve and confirm; precheck (including the closeout-gate remediation loop); changelog curation as the agent's only direct file edit, presented to the maintainer; the mutating stages in order, each its own shell call with a generous timeout; the merge gate (explicit maintainer approval before `pr-merge`); tag-push, publish-wait, release-notes; dry-run mode; and the failure protocol (stop on any non-zero exit, run `status`, fetch the failed CI log, report verbatim — never auto-retry, never skip a stage, never merge a red PR). Adapted: this repo's SOP path, no reuse/SPDX references, the four publication jobs with their parallel tail, and this repo's workflow names. Bundle consequence: the file joins the canonical `.opencode/command/` tree, so `src/biz/dfch/asdste100mcp/data/harness_bundle.json` is regenerated (2 → 3 files) and the file-count pin in `tests/test_harness_bundle.py` is updated in the same commit (the count-pin trap documented in AGENTS.md; the pre-commit hook and the CI parity step enforce it).

- REQ-005: README "Make a Release" rewrite — the SOP and the script become the normative procedure; the manual fallback stays (the same gates, reduced by hand); the release commit is documented as exactly `pyproject.toml`, `uv.lock`, and `CHANGELOG.md` (fixing the current omission of `uv.lock`, which pins the root package version); the commit message is standardized to `chore(release): bump version to vX.Y.Z` (history has `chore(release): increase version to v3.0.0` and the README says `chore: bump version to vx.y.z` — both drift); the merge gate and the publication-verification steps are documented; the Trusted Publishing and MCP Registry setup sections stay as they are (still accurate).

- REQ-006: AGENTS.md sync — document `scripts/release.sh`, the `/release` command, and the SOP document (Developer Commands, Key Architecture, and CI/Release Workflow as appropriate); the Count-pin trap note stays accurate (the pin becomes 3); the CI/Release Workflow section gains a pointer to the SOP.

- REQ-007: CHANGELOG `[Unreleased]` — an Added entry for the release machinery: the staged `scripts/release.sh`, the `/release` command (user-visible through the harness bundle, which now carries three files), and the release SOP document.

- REQ-008: Quality gates — ruff format/check green; the unittest suite green on Python 3.11, 3.12, 3.13, and 3.14; harness-bundle parity (the regenerated bundle byte-identical to the committed one, count pin 3); the pre-commit hook passes; pylint advisory; `bash -n` clean on the script; the PR CI green on all four legs.

### Acceptance Criteria

- [x] ACC-001: The SOP document exists under `docs/sop/en/` with valid specmgr frontmatter (`type: sop`, `status: draft`), parses cleanly (the specmgr store lists it without a parse error), and describes the nine-step procedure with this repo's gates: the three-file release commit including `uv.lock`, no REUSE/SPDX items, the feat closeout gate, the branch cleanup, and the parallel publication tail.
- [x] ACC-002: `scripts/release.sh` implements all stages of REQ-002; `bash -n` is clean; the dry-run chain (`resolve`, `precheck --dry-run`, `bump --dry-run`, `changelog --dry-run`) against 3.1.0 completes with zero mutations (a clean `git status` afterwards); re-running a completed stage reports done.
- [x] ACC-003: `tests/test_release_sh.py` passes under `unittest discover` on Python 3.11, 3.12, 3.13, and 3.14 with the fake `gh` shim and no network calls.
- [x] ACC-004: The `/release` command ships in the harness bundle: the regenerated `harness_bundle.json` carries three files, the count pin in `tests/test_harness_bundle.py` is updated to 3 in the same commit, and the pre-commit hook plus the CI parity step pass.
- [x] ACC-005: README "Make a Release", AGENTS.md, and the CHANGELOG `[Unreleased]` section are synced per REQ-005 through REQ-007 (the `uv.lock` omission fixed; the commit message standardized; the release machinery documented).
- [x] ACC-006: All quality gates of REQ-008 are green, and the feature PR's CI is green on all four matrix legs.

### Scope

#### Included

- The release SOP document (this repo's first `sop`, status `draft` at delivery).
- `scripts/release.sh` (staged, idempotent, `--dry-run`) and `tests/test_release_sh.py` (fake-`gh` shim).
- `.opencode/command/release.md` plus the harness-bundle regeneration and the count-pin update.
- The README "Make a Release" rewrite, the AGENTS.md sync, and the CHANGELOG `[Unreleased]` entry.
- Quality gates on Python 3.11–3.14; the feature PR into `dev`.

#### Explicitly Out Of Scope

- Executing the actual v3.1.0 release — the first consumer, run through the new machinery after this feature merges (a separate, maintainer-gated operation).
- SOP activation (`draft` → `active`) — a follow-up commit on `dev` after the first successful release, per the SpecMgr precedent.
- Changes to `.github/workflows/ci.yml` or `.github/workflows/publish.yml` — the script adapts to them, not vice versa.
- A hotfix/backport release path — not defined (same as SpecMgr; an exception to be recorded in the SOP's Updates if ever needed).
- The PyPI/TestPyPI/MCP Registry trusted-publishing configuration — already in place; the README setup sections stay as they are.

### Design Notes

Source pattern: the SpecMgr release machinery — SOP `98537416-0e6e-4a02-925f-974a17bfa10a` (723 lines), `scripts/release.sh` (1341 lines), `.opencode/command/release.md`, and `tests/test_release_sh.py`. The adaptation table:

| SpecMgr | This repo |
|---|---|
| Release commit: `pyproject.toml`, `uv.lock`, `CHANGELOG.md` | Same — `uv.lock` pins the root version (`uv.lock:79`); the README's current two-file wording is the defect being fixed |
| `reuse lint`, `check_notice.py`, SPDX listing prechecks/assets | Dropped — no REUSE machinery here (repo convention: no `REUSE.toml`, no SPDX in non-Python files) |
| `gh` 2.4.0 constraints (no `--json`, no `gh release edit`, no `--ff` flags) | `gh` 2.46.0 here — modern call sites allowed; the local `--ff-only` merge and the hardened close helper stay (GitHub-behavior, not gh-version) |
| Sequential publication chain (four jobs, each needs the previous) | Parallel tail: create-github-release ∥ publish-to-mcp-registry, both needing only publish-to-pypi |
| CHANGELOG without compare links | CHANGELOG with compare links — the changelog stage maintains the link block |
| CI workflow "Lint and Test" | Same name — the precheck/commit-push gates filter on it |
| Feat closeout gate + branch cleanup | Retained — this repo has `.specmgr/feat/` and `feat-*` branches; the gate keys on the folder id, so the branch name matches the folder id exactly (the SpecMgr feat-167 attribution lesson) |

- The count-pin trap (AGENTS.md): adding `.opencode/command/release.md` moves the bundle from 2 to 3 files; the pin, the regenerated bundle, the pre-commit hook, and the CI parity step must move in the same commit.
- SOP status lifecycle: `draft` at delivery → `active` after the first successful release under it (SpecMgr: created as `draft` 2026-08-31, activated after v0.15.0).
- The specmgr MCP server for this session is rooted at the main checkout; the SOP and this plan are written into the feature worktree and structure-checked with the disk-free `validate` tool (`full=True`).

### Related Decisions

- None yet — the port decisions are recorded under Progress > Decisions Made.

### Task List

#### Phase 100: Release SOP document

- [x] Task 100.100: Draft the SOP content adapted from SpecMgr SOP `98537416-…` (the nine steps mapped one-to-one onto the script stages; this repo's gates per REQ-001; the Safety and Precautions entries for the incidents that still apply — the irreversible tag push, the fast-forward-only merge, the empty-section stop, the three-file commit, the red-CI stop, the close-race helper, the same-tag rerun remedy for transient publication failures); write `docs/sop/en/<xx>/<uuid>-perform-a-release-of-biz-dfch-asdste100mcp.md` with valid frontmatter (`type: sop`, `status: draft`); structure-check with the specmgr `validate` tool (`full=True`).
- [x] Task 100.110: Cross-check the SOP against repo reality — the `ci.yml`/`publish.yml` workflow names and job graph, the `uv.lock` version pin, the CHANGELOG compare-link block, the `gh` version, the current feat/branch state — and correct every discrepancy found.

#### Phase 110: Release script and tests

- [x] Task 110.100: Port `scripts/release.sh` with the adaptations of REQ-002 (all stages; idempotency; the `BASH_SOURCE` dispatch guard; `--dry-run`; the three-file commit assertion; `uv lock` in bump; the compare-link-aware changelog stage; the local `--ff-only` merge; the hardened close helper; the publish-wait for the parallel tail; the release-notes without SPDX).
- [x] Task 110.110: Port and adapt `tests/test_release_sh.py` per REQ-003 (the fake `gh` shim; the pins of the adapted behaviors).
- [x] Task 110.120: Run `bash -n` plus the suite on Python 3.11–3.14; run the dry-run chain against 3.1.0 (`resolve`, `precheck --dry-run`, `bump --dry-run`, `changelog --dry-run`) and confirm zero mutations.

#### Phase 120: /release command and harness bundle

- [x] Task 120.100: Write `.opencode/command/release.md` per REQ-004 (the stage driving, the agent-judgment steps, the merge gate, the dry-run mode, the failure protocol; this repo's SOP path and job graph).
- [x] Task 120.110: Regenerate the harness bundle (2 → 3 files) and update the file-count pin in `tests/test_harness_bundle.py` in the same commit; verify the pre-commit hook and the CI parity step pass.

#### Phase 130: Documentation sync and wrap-up

- [x] Task 130.100: Rewrite the README "Make a Release" section per REQ-005.
- [x] Task 130.110: Sync AGENTS.md per REQ-006.
- [x] Task 130.120: Add the CHANGELOG `[Unreleased]` Added entry per REQ-007.
- [x] Task 130.130: Run the quality gates of REQ-008; open the feature PR into `dev`; review; close out.

## Progress

### Current Status

**As of 2026-12-27**: Done — PR #13 merged into dev (c1acba2); the review findings were addressed before the merge (64c4867); all acceptance criteria verified and ticked; issue #10 closed. The SOP stays `draft` until the first release under it succeeds (expected: v3.1.0, executed through `/release`). Feature closed.

### Blockers

- None.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27T15:05:49.446+01:00 - PR #13 merged; feature closed

- PR #13 (feat-10-release-process) merged into dev (c1acba2); CI green on all four legs (3.11–3.14) on the review-fix commit 64c4867; the feat-reviewer verdict (ship-with-follow-ups) was fully addressed before the merge (see the review entry above).
- Status set to done; all acceptance criteria verified and ticked: ACC-001 (the SOP parses cleanly — confirmed via the specmgr store's `list_sop` post-merge: one sop listed, no parse error — closing review finding m7; `status: draft` per the SpecMgr precedent, activated after the first successful release); ACC-002 (the dry-run chain against 3.1.0 re-run post-merge from the dev checkout: zero mutations, closeout gate clean); ACC-003 (143 release tests under `unittest discover` on Python 3.11–3.14, fake `gh` shim, no network); ACC-004 (the bundle carries three files, the count pin updated in the same commit f039695, the CI parity step green on the PR; the pre-commit hook is not installed in this clone — the drift guard was verified via the suite's drift pin and manual regeneration); ACC-005 (README/AGENTS/CHANGELOG synced — commits ff97f36 and 64c4867); ACC-006 (all gates green; the PR CI green on all four legs).
- GitHub issue #10 closed by the PR merge.
- PR #13 link added under Related PRs / Commits.

#### 2026-12-27T15:03:24.126+01:00 - PR #13 review: findings applied

The feat-reviewer pass returned ship-with-follow-ups (two majors, seven minors, four nits); all majors and the applicable minors are fixed in the follow-up commit. M1 — the plan's REQ-003 pins now exist as functional fixture-repo tests: a new `ReleaseShBumpCommitPushTestCase` (fake `uv` mirroring the pyproject version into uv.lock) pins the bump happy path (version-line-only lock diff + info lines), the multi-line-lock-diff die, the double-bump refuse, the commit-push three-file dirty-file die (no release commit made), the already-pushed fast path, the committed-but-unpushed resume push, and the diverged-dev die. M2 — `stage_commit_push` gained the resume branch (the review's scenario: the push failed after a successful commit — re-running now pushes only when origin/dev is an ancestor of HEAD, and dies actionable when the tips diverged); the static push pins were updated to the two plain dev pushes (resume + normal path). m1 — `pr-create` prints the head SHA (the SOP/REQ promise). m2 — `update_compare_links` guards the post-tag re-run (`vprev == v` keeps the existing links instead of a self-compare; pinned). m3 — the release-notes/status asset checks are identity-based (`*.tar.gz` + `*.whl`, not a count; the tests renamed accordingly). m4 — the SOP Scope and sub-item (f) name `jq` and note the fail-fast tool-check order. m5 — the SOP close-race wording states the bounded re-verify budget (3 attempts, 3 s apart). m6 — the dead `usage` after the unknown-stage die is gone (hint folded into the die). n1 — the CHANGELOG stage list names the `all` chain. n3 — docstrings added to the three previously undocumented pin methods. m7 and the ACC tick-offs land at closeout (post-merge), when the specmgr store actually lists the SOP; n2/n4 left as harmless/optional (inherited; not applicable here). Gates re-run on the fixes: `bash -n` clean; ruff format --check (107 files) + ruff check green; release suite 143 tests OK; full suite 271 tests OK on Python 3.14, 3.11, 3.12, 3.13.

#### 2026-12-27T14:54:49.173+01:00 - Phase 130: documentation sync and quality gates (PR/review/closeout pending)

Tasks 130.100/130.110/130.120 done. README "Make a Release" rewritten around the SOP + staged script + /release command (automated path with the stage sequence, the precheck gate list, the manual fallback with the ff-only/no-re-tag rules, and the corrected publish order — GitHub Release ∥ MCP Registry, each needing only PyPI); the release commit is documented as exactly `pyproject.toml` + `uv.lock` + `CHANGELOG.md` (the `uv.lock` omission fixed) and the commit message standardized to `chore(release): bump version to vX.Y.Z`. AGENTS.md: new "Cut a release" developer command, new "Release process" Key Architecture subsection (SOP/script/command/release-commit/publication/provenance), and the CI/Release Workflow section corrected (parallel publication tail; the changelog stage's mechanical duties). CHANGELOG `[Unreleased]` Added entry for the release machinery. Gates: ruff format --check (107 files) + ruff check green; `bash -n` clean; the full suite green on Python 3.11, 3.12, 3.13, 3.14 (249 tests); harness-bundle regeneration byte-identical; pylint advisory 9.67/10. Task 130.130 remains: open the PR into dev, the review pass, and the closeout.

#### 2026-12-27T14:50:19.771+01:00 - Phase 120: /release command and harness bundle

Tasks 120.100/120.110 done. `.opencode/command/release.md` written (adapted from the SpecMgr command: this repo's SOP path, the standing precheck checks without the reuse/notice items, the compare-link note in the curation step, the sdist+wheel asset check in the finish step). The harness bundle regenerated 2 → 3 files (`agent/ste100-rewrite.md`, `command/release.md`, `skill/ste100-rewrite/SKILL.md`) and the file-count pin in `tests/test_harness_bundle.py` updated in the same commit (the count-pin trap; commit f039695). Gates: the 24 bundle tests green (count pin + drift pin + resource), ruff format/check green, regeneration byte-identical (drift pin). The pre-commit hook is not installed in this clone (only `.sample` hooks present), so the drift guard was verified through the test suite's drift pin and a manual regenerate-and-compare.

#### 2026-12-27T14:49:04.113+01:00 - Phase 110: Release script and tests

Tasks 110.100/110.110/110.120 done. `scripts/release.sh` ported from the SpecMgr original (commit 646a056): all stages (resolve, precheck, bump, changelog, commit-push, pr-create, pr-merge, tag-push, publish-wait, release-notes, status, all, help), idempotent, BASH_SOURCE dispatch guard, --dry-run. Adaptations: the changelog stage maintains the compare-link block (new `update_compare_links` helper — repoints [Unreleased] at v`<v>`...HEAD, adds/repairs [v] at vPrev...v; skipped with a note when no prior tag is reachable); the reuse/check_notice precheck items dropped (no REUSE machinery here); release-notes verifies sdist + wheel (no SPDX listing); the SpecMgr corpus-sweep SKIP push pin dropped (plain `git push origin dev`); incident-hardened patterns kept (local `--ff-only` merge + direct push, pending-vs-failing check parsing, race-hardened `close_pr_if_open`). `tests/test_release_sh.py` + `tests/_git_env.py` ported (commit 83b1ca0): 121 tests under a fake `gh` shim, no network; SpecMgr requirement/review ids stripped from docstrings (incident references marked as SpecMgr provenance); the new `ReleaseShChangelogTestCase` pins the compare-link maintenance (move, idempotent repair, no-prior-tag skip, empty-section non-TTY stop, dry-run); the corpus-sweep pin replaced by a single-push-to-dev static pin. Gates: `bash -n` clean; ruff format/check green; suite green on Python 3.11, 3.12, 3.13, 3.14 (121 release tests; full suite 249 OK on 3.14); the dry-run chain against 3.1.0 from the dev checkout passes with zero mutations (precheck: all checks passed; branch cleanup report-only, 0 would-delete).

#### 2026-12-27T14:39:08.389+01:00 - Phase 100: Release SOP document

Tasks 100.100/100.110 done. The SOP is drafted at `docs/sop/en/ae/aefccaf9-f2f9-4dfd-a340-2366dd644fa0-perform-a-release-of-biz-dfch-asdste100mcp.md`, adapted from SpecMgr SOP `98537416-…`: the nine steps mapped one-to-one onto the `scripts/release.sh` stages; this repo's gates (three-file release commit incl. `uv.lock`, no REUSE/SPDX items, feat closeout gate + branch cleanup, parallel publication tail, compare-link maintenance in the changelog stage); the incident-hardened patterns kept from the SpecMgr releases (local `--ff-only` merge, pending-vs-failing check parsing, race-hardened close helper, same-tag rerun remedy). Cross-check (100.110): ci.yml workflow name "Lint and Test", the harness-bundle parity step, and `.github/dependabot.yml` confirmed; publish.yml name "Publish to PyPI", the job graph (testpypi → pypi → {github-release ∥ mcp-registry}), the `gh release create --generate-notes` + `dist/*` upload, and the `server.json` version patch confirmed; the `uv.lock:79` root version pin confirmed; the CHANGELOG compare-link block confirmed; `gh` 2.46.0 confirmed; the current feat/branch state confirmed (feat-2/3/4/7 done; the feat-2/feat-7 branches are in-window and cleanup-guarded). The document parses cleanly in the specmgr store (list_sop: no parse error). Status `draft` per the SpecMgr precedent — activation follows the first successful release (v3.1.0). Commit 1c4e9d8.

#### 2026-12-27T14:37:30.000+01:00 - Created

Plan drafted for the release-process port (issue #10). The maintainer's decisions that shaped it: Track B first (build the machinery, then release v3.1.0 through it); PR #8/#9 merged before the feat, without a feat of their own; the `/release` command bundled (SpecMgr parity, count pin 2 → 3); version 3.1.0 confirmed for the first consumer. Phase 0 (the merges and the feat-2/3/7 closeouts) completed on `dev` before this plan was written (merge commits df40c73, 0765432; closeouts fbdbb59, 753cdd2, 81631a7).

### Decisions Made

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27T14:37:30.000+01:00 - Bundle the /release command (maintainer decision)

The `/release` command joins the canonical `.opencode/command/` tree (SpecMgr parity), so the shipped harness bundle grows from 2 to 3 files and the count pin in `tests/test_harness_bundle.py` is updated in the same commit. Consumers of the bundle receive the command.

#### 2026-12-27T14:37:30.000+01:00 - Adapt, not copy, the SpecMgr machinery (maintainer decisions)

The port keeps the SpecMgr stage names, gates, and incident-hardened patterns, and drops or changes what this repo does not share: no REUSE/SPDX items; `uv.lock` joins the release commit; modern `gh` 2.46 call sites; the publication wait covers the parallel tail; the changelog stage maintains compare links; the SOP ships as `draft` and is activated after the first successful release.

### Related PRs / Commits

- [Issue #10](https://github.com/dfch/biz.dfch.AsdSte100Mcp/issues/10): tracking issue for this feature.
- [PR #13](https://github.com/dfch/biz.dfch.AsdSte100Mcp/pull/13): implementation PR for this feature; merged into dev (c1acba2).

### More Information

- Source pattern: `biz.dfch.SpecMgr` SOP `98537416-0e6e-4a02-925f-974a17bfa10a` ("Perform a release of biz.dfch.SpecMgr"), its `scripts/release.sh`, its `.opencode/command/release.md`, and its `tests/test_release_sh.py`.
- First consumer: the v3.1.0 release (harness bundle + Python 3.14 default + doc fixes), executed through this machinery after the feature merges.