---
classification: null
created: '2026-12-27T14:38:03.964+01:00'
id: aefccaf9-f2f9-4dfd-a340-2366dd644fa0
status: active
type: sop
updated: '2026-12-31T21:13:22.247+01:00'
version: 1.0.0
---

# Perform a release of biz.dfch.AsdSte100Mcp

## Purpose

This procedure defines how a new version of `biz-dfch-asdste100mcp` is released
from the `dev` branch to TestPyPI, PyPI, a GitHub Release, and the MCP
Registry. It exists so that every release — whether driven by the release
agent through the staged `scripts/release.sh` script or performed manually
by the maintainer — passes the same gates (green CI on `dev` and on the
merge pull request, the fast-forward invariant between `main` and `dev`, a
curated changelog, and a verified publication) and produces the same
reproducible outcome. It is adapted from the release SOP of the sibling
repository `biz.dfch.SpecMgr` (SOP `98537416-0e6e-4a02-925f-974a17bfa10a`,
"Perform a release of biz.dfch.SpecMgr"); the adaptations for this repository
are recorded under More Information.

## Scope

This SOP covers: resolving the target version; pre-release checks;
curating the `CHANGELOG.md` `[Unreleased]` section; bumping the version in
`pyproject.toml` and syncing `uv.lock`; committing and pushing the release
to `dev`; merging `dev` into `main` through a fast-forward-only pull
request; creating and pushing the `vX.Y.Z` tag on `main`; waiting for the
four publication jobs of `.github/workflows/publish.yml`; and setting the
GitHub Release notes (the release name stays the bare version string
`vX.Y.Z` that the Step 8 publication workflow sets; see Step 9).

It does not cover: deciding whether the changes warrant a patch, minor, or
major version (a maintainer decision made before this SOP is invoked); the
hotfix/backport path (no such path is defined yet — should one ever be
needed, it is an exception to this SOP and must be recorded in its
`Updates`); and the internals of the `publish.yml` workflow (OIDC trusted
publishing, the `server.json` version patch).

This procedure assumes a working checkout of this repository on the `dev`
branch with `git`, `uv`, `jq`, and an authenticated `gh` CLI on the `PATH`
(`gh` 2.46.0 in this environment — see Safety and Precautions for the
version note). The nine procedure steps map one-to-one onto the stages of
`scripts/release.sh`, which execute in this order: `resolve` → `precheck` →
*(step 3 — the agent's, not a stage)* → `bump` → `changelog` →
`commit-push` → `pr-create` → *(the merge gate — the maintainer's, not a
stage)* → `pr-merge` → `tag-push` → `publish-wait` → `release-notes`.
Every stage is idempotent: a stage that has already completed reports
success and exits, so a failed release is resumed by re-running the
failed stage — never by restarting from `resolve`.
`scripts/release.sh status <X.Y.Z>` shows where the release stands at any
point; `--dry-run` makes the mutating stages report-only.

## Definitions

- **Release commit**: the single commit on `dev` touching exactly three
  files — `pyproject.toml`, `uv.lock`, `CHANGELOG.md` — with the message
  `chore(release): bump version to vX.Y.Z`. `uv.lock` records the root
  package's version, so it must be synced with the bump (`uv lock`) and
  committed together; the README's earlier two-file wording omitted it.
- **Release name**: the title of the GitHub Release — the bare version
  string `vX.Y.Z`, matching the tag, set by the publication workflow's
  "Make GitHub Release" job (Step 8) and never modified by the procedure.
- **Fast-forward invariant**: `main` is always an ancestor of `dev`, i.e.
  `main` carries no unique commits. The invariant is what makes the
  `dev` → `main` merge possible in fast-forward-only form, and it must
  hold before every release.
- **Stage**: a subcommand of `scripts/release.sh` (e.g. `precheck`,
  `bump`, `pr-merge`). Stages mirror the steps of this procedure one-to-
  one, are idempotent (a completed stage reports "done" instead of
  re-running), and are the only sanctioned way for the agent to perform
  release mechanics.
- **`/release`**: the OpenCode command (`.opencode/command/release.md`,
  shipped in the agent harness bundle) that drives the stages and performs
  this SOP's agent-judgment steps (version confirmation, changelog
  curation, merge gate, failure triage).
- **Publication jobs**: the four jobs of `.github/workflows/publish.yml`,
  triggered by pushing a `v*` tag:
  *Publish to TestPyPI* → *Publish to PyPI* → {*Make GitHub Release* ∥
  *Publish to MCP Registry*} — the last two run in parallel, each needing
  only *Publish to PyPI*.
- **`[Unreleased]` section**: the Keep a Changelog staging area at the top
  of `CHANGELOG.md` that accumulates notable changes between releases.
- **Merge gate**: the maintainer's explicit go-ahead to merge the release
  pull request, given after the agent presents it (Step 6).
- **Delivery commit**: the `merge_commit_sha` of the newest merged PR
  under a branch's or feat folder's lookup — the real `dev`-side commit
  for both squash- and merge-PRs (a squash merge rewrites the branch
  head, so head-SHA ancestry is the wrong test). The Step 2 closeout
  gate and branch cleanup key their window and staleness tests on it.
- **Stale branch**: a `feat-*`/`fix/*` branch (local and/or on
  `origin`) whose delivery commit is an ancestor of the latest tag
  (`vPrev`) — it shipped in the previous release or older, hence it
  is deletable at the current release's precheck (Step 2, sub-item (h)).
- **Issue-number prefix**: the `feat-<NNN>-` prefix of a feat folder's
  id, where `NNN` is the GitHub issue number (unique per folder). The
  closeout gate's fallback lookup key for work merged from a renamed
  branch (Step 2, sub-item (g)); `feat-0-*` folders carry no issue
  number and stay exact-match only.

## Roles and Responsibilities

### Accountable

The repository maintainer (`dfch`) is accountable for every release and
for the continued validity of this procedure: they make the version
decision, confirm the resolved version number (Step 1), approve the merge
gate (Step 6), and adjudicate any exception.

### Responsible

- The release agent (the OpenCode session executing `/release`) runs the
  stages in order, performs the changelog curation (Step 3), and reports
  progress and failures. In manual mode the maintainer performs every
  step themselves.

### Support

- `scripts/release.sh` — the deterministic stage implementations
  (pre-checks, file edits, git/gh mechanics, CI polling).
- GitHub Actions — `ci.yml` (the "Lint and Test" workflow: ruff, unittest
  on the Python matrix, and the harness-bundle parity check) and
  `publish.yml` (the four publication jobs).
- The `uv` and `gh` CLIs, and the external publication targets: TestPyPI
  and PyPI (both via OIDC trusted publishing) and the MCP Registry (via
  `mcp-publisher` with GitHub OIDC).

### Consulted

- The maintainer is consulted at exactly two gates: the version
  confirmation after `resolve` (Step 1) and the merge gate after
  `pr-create` (Step 6).

### Informed

- Downstream consumers are informed via the GitHub Release (notes plus
  the sdist and wheel artifacts), the PyPI and TestPyPI project pages,
  and the MCP Registry listing.

## Safety and Precautions

- **Tag push is irreversible.** Pushing the tag immediately starts
  publication to TestPyPI, PyPI, and the MCP Registry. A published version
  cannot be retracted, only superseded by a newer one. Never push a tag
  whose preconditions (Steps 1–5) have not all succeeded.
- **Merge fast-forward only.** Never create a merge commit or squash-merge
  when merging `dev` into `main` — a commit unique to `main` breaks the
  fast-forward invariant and poisons every later release. The script
  enforces this in three places: it asserts `origin/main` is an ancestor
  of `origin/dev` *before* merging, it performs the merge *locally* —
  `git merge --ff-only` of `origin/dev` on `main`, pushed directly, with
  the pull request (which has served as the CI check gate) closed
  afterwards — and it re-asserts `origin/main == origin/dev` *after* the
  merge. The plain `gh pr merge --merge` method cannot be relied on to
  fast-forward (during the SpecMgr v0.16.0 release it created a merge
  commit on `main` although the invariant held). Manual mode uses the
  same `git merge --ff-only dev`.
- **`pr-merge` polls for green checks rather than fail-fasting on pending
  ones.** `ci.yml` triggers on both `push` and `pull_request`, so the
  release PR starts a second CI run of the same commit whose check-runs
  can register only after `pr-create` was already satisfied by the first
  (push) run's green jobs; the wait distinguishes pending from failing by
  parsing the check output rather than trusting the exit code.
- **Never double-bump.** If `pyproject.toml` already carries the target
  version, the `bump` stage refuses to run. If a stage failed mid-release,
  resume from the failed stage — every stage is idempotent, and
  `scripts/release.sh status <version>` shows where the release stands —
  rather than restarting the flow from scratch.
- **An empty `[Unreleased]` section is a stop condition.** A release that
  documents nothing is almost always a mistake; the `changelog` stage
  refuses to proceed without explicit confirmation (and fails outright in
  non-interactive mode).
- **The release commit is exactly three files.** Any other pending change
  in the working tree means unfinished work would be mixed into the
  release; the pre-check and `commit-push` stages assert the tree state
  and stop otherwise.
- **CI failures stop the release.** A red build on `dev` or on the release
  pull request is never force-merged or skipped: diagnose, fix on `dev`,
  and resume from the failed stage.
- **The close step is race-hardened.** After the local ff merge and push
  of `main`, GitHub marks the pull request `MERGED` asynchronously;
  closing too fast hits "can't be closed because it was already merged".
  The close helper reads the PR state through a bounded retry (5 attempts,
  3 s apart), skips the close when the state is `merged`/`closed`, and
  re-verifies the state with a bounded read budget (3 attempts, 3 s apart)
  before treating a failed close as real — keyed on the state (ground
  truth), never on `gh`'s error text.
- **Transient publication failures are rerun on the same tag.** If a
  publish job fails from an external outage (e.g. a TestPyPI 5xx) with
  nothing uploaded, re-running the failed jobs on the SAME tag is a
  sanctioned operator step (`gh api -X POST
  repos/dfch/biz.dfch.AsdSte100Mcp/actions/runs/<id>/rerun-failed-jobs`);
  "a fix plus a new, higher version" applies only when this repository's
  artifact or workflow is at fault. Never re-tag to work around a failure.
- **The branch cleanup is the only mutating precheck sub-item.** Step 2's
  sub-item (h) deletes refs — local and `origin` — unlike every other
  precheck, which is read-only. That is safe because every deletion is
  proven by a merged PR for the branch's head ref whose delivery commit
  is an ancestor of `vPrev` (the branch shipped), and the four guards
  exclude live work (checked out in a worktree), in-flight or abandoned
  branches (no merged PR), current-release branches (delivery inside
  `vPrev..HEAD`), and ambiguous tip pairs (local tip ≠ `origin` tip). The
  closeout gate runs before the cleanup, so a gate failure mutates no
  ref; `--dry-run` makes the cleanup report-only; and a failed deletion
  stops the precheck with an actionable manual step — the idempotent
  re-run resumes from the remaining side.
- **`gh` version.** This environment ships `gh` 2.46.0, which supports the
  modern `--json` call sites; the script keeps every gate identical
  regardless. If `gh` is upgraded or replaced, keep the stages' gates
  identical when changing call sites (the SpecMgr original targeted the
  old `gh` 2.4.0 and used filtered plain-output call sites for that
  reason).
- **Edit pull request descriptions through `gh api`, not `gh pr edit`,** if
  a description ever needs changing after creation: `gh pr edit` has been
  observed to fail on some GitHub/`gh` combinations (the classic-Projects
  deprecation breaking its `projectCards` query). The release stages do
  not edit descriptions after creation (`pr-create` sets the body once),
  so this applies to manual release work.

## Procedure

### Step 1: Resolve and confirm the target version

Start from the maintainer's decision: either a full semantic version
(`3.1.0`) or a bump keyword (`patch`/`minor`/`major`).

**Automated:** `scripts/release.sh resolve <arg>` computes the target
version — the keyword is applied to the current `pyproject.toml` version
per SemVer (e.g. `3.0.0` + `minor` → `3.1.0`) — and prints it without
mutating anything. The agent then confirms the resolved number with the
maintainer before anything else runs; a keyword that produces a
surprising number (e.g. `major` on a `0.x` version → `1.0.0`) must be
explicitly acknowledged.

**Manual fallback:** read the `version` field of `pyproject.toml`, apply
the SemVer bump by hand, and record the target version.

### Step 2: Run the pre-release checks

**Automated:** `scripts/release.sh precheck` verifies, in order: (a) the
checkout is on `dev` with a clean tree in sync with `origin/dev`; (b)
`origin/main` is an ancestor of `origin/dev` (the fast-forward
invariant); (c) the latest CI run on `dev` is green (waiting for an
in-flight run, polling every 30 s) — filtered to the workflow name
"Lint and Test" and the `push` event, which keeps dependabot and
`pull_request` runs out of the gate; (d) the tag `vX.Y.Z` exists neither
locally nor on `origin`; (e) `uv lock --check` passes, i.e. `uv.lock` is
in sync with `pyproject.toml` before the bump; (f) the `uv`, `gh`, and `jq` CLIs
are present and `gh` is authenticated (the script runs this tool check
first — fail-fast, before sub-item (a)); (g) the feat closeout gate — every
`.specmgr/feat/feat-*/` folder whose implementation merged into the
current release window (`vPrev..HEAD`, `vPrev` the latest tag reachable
from `dev` (`git describe --tags --abbrev=0`); with no tag at all the
window is `HEAD`) must be closed out to `status: done`, where "merged" is
the newest merged PR under the folder id (its exact head ref, extended by
the issue-number prefix `feat-<NNN>-` for work merged from a renamed
branch — the fallback is a single `per_page=100` page of the most recently
closed PRs, fetched once per precheck run (constant cost), so a
renamed-branch delivery merged beyond that page is outside the fallback's
reach; name the branch exactly like its folder id, or start it with
`feat-<NNN>-`) whose delivery commit is an ancestor of `HEAD` but not of
`vPrev`; a violation fails the precheck with one actionable line per
offending feat plus the remediation pointer, and a missing or unparseable
`status:` line is a violation in its own right — the gate blocks, never
skips; feats with no merged PR (plan-only or in-flight) and deliveries
inside `vPrev` are never gated; (h) the previous-release branch cleanup —
the local and `origin` `feat-*`/`fix/*` branches whose delivery commit is
an ancestor of `vPrev` (stale) are deleted on every side that exists, each
side independently: the local ref via `git branch -d` (a refusal is the
expected squash-merge case, so `-D` follows, justified by that same
proof) and the `origin` ref via `git push origin --delete`, a one-side
branch being deleted and reported on its side alone; the cleanup's four
guards — (a) the branch is checked out in a worktree, (b) it has no merged
PR, (c) its delivery is inside `vPrev..HEAD` (current release — it becomes
deletable at the next precheck), (d) its local and `origin` tips differ —
are evaluated per branch in that order and the first guard that fires
wins, emitting exactly one report line naming the branch and that guard
(a delivery that is an ancestor of neither `vPrev` nor `HEAD` is kept with
a fail-safe line); under `--dry-run` the cleanup is report-only (the
would-delete/would-keep table, no ref is deleted), and with no prior tag
it deletes nothing and reports the skip. The gate runs before the cleanup,
so a gate failure stops the precheck with zero ref mutations. Any failure
stops the release with a diagnostic.

This repository has no license/SPDX tooling (no `REUSE.toml`, no SPDX
headers in non-Python files — repo convention), so the SpecMgr SOP's
`reuse lint` and `check_notice.py` sub-items do not exist here.

**Manual fallback:** run the checks individually: `git status`;
`git fetch && git merge-base --is-ancestor origin/main origin/dev`;
`gh run list --limit 30 --json databaseId,headSha,headBranch,event,name,status,conclusion --jq '[.[] | select(.headBranch == "dev" and .name == "Lint and Test" and .event == "push")] | .[0]'`;
`git tag -l vX.Y.Z` and `git ls-remote --tags origin vX.Y.Z`; `uv lock --check`;
`gh auth status`; for (g), verify that every feat folder shipped in the
window (`vPrev..HEAD`, or `HEAD` with no prior tag) is closed out to
`status: done` in its `.specmgr/feat/<id>/README.md` frontmatter — or
simply run the `precheck` stage, which enforces it; for (h), delete the
stale `feat-*`/`fix/*` branches per the same four guards — or run the
`precheck` stage, which does so with the merged-PR proof.

### Step 3: Curate the changelog

Bring the `[Unreleased]` section of `CHANGELOG.md` to the point where it
fully describes everything user-visible since the last tag, organized
under Keep a Changelog categories (`Added`, `Changed`, `Deprecated`,
`Removed`, `Fixed`, `Security`; this repository has also used a `Doc`
category — see the 0.1.3 entry).

**Automated:** the agent (not the script) performs this step. It diffs
`git log <last-tag>..HEAD --oneline` against the existing `[Unreleased]`
entries, adds missing items, rewrites internal or verbose entries into
user-facing prose, and presents the finished section to the maintainer for
review. This is the only step in which the agent edits a file directly.

**Manual fallback:** edit the `[Unreleased]` section by hand to the same
standard.

The compare-link block at the bottom of this repository's `CHANGELOG.md`
is maintained mechanically by the `changelog` stage (Step 5), not by hand.

### Step 4: Bump the version and sync the lockfile

**Automated:** `scripts/release.sh bump <X.Y.Z>` sets the `version` field
of `pyproject.toml` (asserting exactly one version line exists, and
refusing if the current version already equals the target), runs
`uv lock`, and asserts the resulting `uv.lock` diff is only the root
package's version line. The stage tolerates the dirty `CHANGELOG.md` left
by Step 3.

**Manual fallback:** edit the `version` field of `pyproject.toml` to
`X.Y.Z`; run `uv lock`; verify via `git diff uv.lock` that only the
`biz-dfch-asdste100mcp` version entry changed.

### Step 5: Finalize the changelog, commit, push, and wait for CI

**Automated:** `scripts/release.sh changelog <X.Y.Z>` mechanically moves
the `[Unreleased]` content into a new dated section
`## [X.Y.Z] - YYYY-MM-DD` directly under a re-emptied `## [Unreleased]`
header (refusing an empty section — see Safety and Precautions), and
updates the compare-link block: it adds the `[X.Y.Z]` link pointing at
`compare/vPrev...vX.Y.Z` and repoints `[Unreleased]` to
`vX.Y.Z...HEAD`. Then `scripts/release.sh commit-push <X.Y.Z>` asserts
the working-tree changes are exactly the three release files, commits
them as `chore(release): bump version to vX.Y.Z`, pushes `dev`, and waits
for the push-triggered CI run (the lint/tests/harness-parity matrix),
polling every 30 s.

**Manual fallback:** move the section and the two compare links by hand;
`git add pyproject.toml uv.lock CHANGELOG.md`; commit with the
conventional message; `git push origin dev`; watch the Actions run until
green.

A red build stops the release: fix on `dev` and resume from the failed
stage.

### Step 6: Merge `dev` into `main` (pull request, fast-forward only, with merge gate)

**Automated:** `scripts/release.sh pr-create <X.Y.Z>` creates — or resumes
— the `dev` → `main` pull request with the new dated changelog section as
the pull request body, waits until the pull request's checks are green
(30 s polling; pending distinguished from failing by output parsing), and
prints the pull request URL and head SHA — without merging. The agent
then presents the pull request and the changelog section to the maintainer
and asks for the merge gate. Once approved,
`scripts/release.sh pr-merge <X.Y.Z>` waits until the checks are green
again (a single re-check fail-fasts on a genuinely failing run; the
pending second CI run from the `pull_request` trigger is polled, see
Safety and Precautions), asserts the fast-forward invariant
(`origin/main` an ancestor of `origin/dev`), merges *locally* with
`git merge --ff-only` of `origin/dev` on `main` and pushes `main` directly
(closing the pull request, which has served as the CI check gate — the
plain `gh pr merge --merge` method cannot be relied on to fast-forward,
and the close is race-hardened per Safety and Precautions), and
re-asserts that `origin/main` equals `origin/dev`.

**Manual fallback:** `gh pr create --base main --head dev` (body: the new
changelog section); wait for green checks; present to the maintainer; on
approval, `git checkout main && git merge --ff-only dev && git push origin main`.
Never use `--no-ff`, squash, or rebase merges.

**Never merge the release pull request on GitHub.** The merge gate is the
maintainer's go-ahead *to the operator* (a reply), after which
`pr-merge` (or the manual fallback) merges. GitHub's merge button has no
fast-forward method: "Create a merge commit" puts a commit on `main` that
`dev` does not have, and "Squash and merge" / "Rebase and merge" create
new commits. Each one breaks the fast-forward invariant. A repository rule
cannot enforce this: "Require linear history" on `main` also rejects the
fast-forward push of `pr-merge`, because `dev` carries the merge commits
of its feature pull requests (tested 2026-12-31: GitHub declined a
fast-forward push with "This branch must not contain merge commits").

**Repair: the release pull request was merged on GitHub.** Symptoms:
`pr-merge` or `precheck` stops because `origin/main` is not an ancestor of
`origin/dev`; `status` reports "no open PR; main behind dev"; `origin/main`
is a commit `Merge pull request #<n> from <owner>/dev`. Nothing is tagged
yet, so no publication has started. Repair before any other stage:

1. Verify that the merge commit's content equals `dev`:
   `git fetch origin && git diff --quiet origin/main origin/dev` (no
   output, exit code 0). If it differs, stop and investigate.
2. Reset `main` to the merge commit's first parent (the `main` before the
   merge), with a lease on the merge commit:
   `git push --force-with-lease=main:<merge-sha> origin <merge-sha>^1:refs/heads/main`.
3. Verify the invariant: `git merge-base --is-ancestor origin/main origin/dev`.
4. A merged pull request cannot be reopened, so create a new one and merge
   it the sanctioned way: `scripts/release.sh pr-create <X.Y.Z>`, merge
   gate, `scripts/release.sh pr-merge <X.Y.Z>`. Then continue with Step 7.

The old pull request stays "merged" on GitHub; its merge commit is no
longer on `main`. (First used for v3.3.2: merge commit `12bf319` reset to
`01ac8fa`, then PR #40.)

### Step 7: Tag the release and push the tag

**Automated:** `scripts/release.sh tag-push <X.Y.Z>` checks out `main`,
runs `git pull --ff-only` (main now equals dev), creates the lightweight
tag `vX.Y.Z` at `main`'s HEAD, pushes the tag, and switches back to
`dev`.

**Manual fallback:** `git checkout main && git pull --ff-only && git tag vX.Y.Z && git push origin vX.Y.Z && git checkout dev`.

Warning: pushing the tag immediately starts publication (Step 8); the
release is irreversible from here.

### Step 8: Wait for the publication jobs

**Automated:** `scripts/release.sh publish-wait <X.Y.Z>` waits for the
publication run triggered by the tag — the workflow *file* is
`.github/workflows/publish.yml`, but its *name* (the `name:` key) is
"Publish to PyPI", and the script locates the run by that name plus the
tag's commit SHA — and waits for all four jobs to complete, polling every
30 s: *Publish to TestPyPI* → *Publish to PyPI* → *Make GitHub Release*
(creates the release with the bare version as its name via
`gh release create --title "${VERSION}" --generate-notes` and attaches the
sdist and the wheel from `dist/`) ∥ *Publish to MCP Registry* (patches
`server.json`'s version from the tag and publishes via `mcp-publisher`
with GitHub OIDC).

**Approval gate:** the `pypi` environment carries a `required_reviewers`
protection rule; `testpypi` has none. GitHub holds a run in status
`waiting` until a required reviewer approves the deployment of a
protected environment. While the publication run is `waiting`,
`publish-wait` queries the pending deployments
(`GET /repos/{owner}/{repo}/actions/runs/{run_id}/pending_deployments`
via `gh api`) and prints a prominent notice: the pending environment(s),
the required reviewers (user logins or team slugs), whether the
authenticated user can approve (`current_user_can_approve`), and the
approval URL — the run's "Review deployments" page. The notice states
that `publish-wait` is idempotent and can be re-run after approval. It
prints once per pending set and reprints only when the set changes.
Detection is fail-open: a failing query degrades silently to the
no-pending path. A timeout with the gate still pending names the
environment(s), the approval URL, and the remedy: approve, then re-run
`scripts/release.sh publish-wait <X.Y.Z>`. A timeout without a pending
gate keeps the generic timeout text. The script never approves, rejects,
or mutates a pending deployment — detection and surfacing only, because
the required-reviewer gate is a human judgment point for production
publication.

**Manual fallback:** watch the "Publish to PyPI" Actions run for the tag
until all four jobs are green.

**Manual approval remedy:** inspect the pending deployments first:
`GET /repos/{owner}/{repo}/actions/runs/{run_id}/pending_deployments`
(via `gh api`). A required reviewer then approves the deployment — in
the GitHub UI ("Review deployments" on the run page) or through the API
(`POST .../pending_deployments` with `environment_ids`,
`state: approved`, and a `comment` — all three are required by the
endpoint; this is the operator's path, the script never calls
the POST). Then re-run the idempotent `publish-wait`.

Any failed job stops the release: report the run URL, diagnose from its
logs, and escalate to the maintainer. A `waiting` run or a timeout can
also stop the release: the approval gate may be pending — the notice or
the gate-aware timeout message names the environment(s) and the approval
URL. Apply the manual approval remedy, then re-run the idempotent
`publish-wait`. The tag already exists, so the remedy is never re-tagging
— for a transient external failure with nothing published, re-run the
failed jobs on the SAME tag (see Safety and Precautions); otherwise it
is a fix plus a new, higher version.

### Step 9: Verify the publication and finalize the release notes

**Automated:** `scripts/release.sh release-notes <X.Y.Z>` verifies the
GitHub Release exists with its two artifacts (sdist, wheel; a missing one
stops the stage — re-run the *Make GitHub Release* job) and sets the
release notes body to the section's content (through `gh api` — a
body-only PATCH; the comparison is CRLF-tolerant and name-blind, so an
already-set body reports "already set" instead of re-patching); the
release name is left as the bare version string set by the Step 8
workflow. The stage prints the final summary: version, tag, GitHub
Release URL, PyPI and TestPyPI project URLs, and the MCP Registry
listing.

**Manual fallback:** open the GitHub Release, confirm the two assets
(sdist, wheel) are attached, and paste the new changelog section into the
release body — leaving its title as the bare version string `vX.Y.Z`.

The release is complete when all four publication targets are reachable
and the maintainer is informed.

## More Information

The staged script and the `/release` command are projections of this SOP:
the SOP is the normative procedure, and where the two ever disagree the
SOP wins and the script/command must be corrected. Stages are named to
mirror the step order so that drift between the document and its
implementations stays visible.

Adapted from the `biz.dfch.SpecMgr` release machinery (SOP
`98537416-0e6e-4a02-925f-974a17bfa10a`, `scripts/release.sh`,
`.opencode/command/release.md`, `tests/test_release_sh.py`). The
incident-hardened patterns kept here — the local `--ff-only` merge, the
pending-vs-failing check parsing, the race-hardened close helper, the
same-tag rerun remedy — originate in SpecMgr release runs v0.15.0 through
v0.36.0 and are recorded as lessons rather than as this repository's
release history; this repository's first release under this SOP was
v3.1.0 (2026-12-27).

Dropped in the adaptation (no counterpart in this repository): the
`reuse lint` and `check_notice.py` precheck sub-items, the SPDX-listing
release asset, and the old-`gh` 2.4.0 call-site constraints.

The `sop` tooling that manages this document runs against this
repository's own dev tree.

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-31 21:13:22.247+01:00 - Step 6: never merge on GitHub; repair procedure

During the v3.3.2 release the release pull request (#39) was merged with
GitHub's merge button, which created merge commit `12bf319` on `main` and
broke the fast-forward invariant. Step 6 now states that the merge gate is
a reply to the operator, explains why GitHub's merge methods and a
"Require linear history" rule cannot be used (tested: the rule rejects the
`pr-merge` fast-forward because `dev` carries feature-PR merge commits),
and gives the repair procedure used for v3.3.2 (reset `main` to the merge
commit's first parent, then `pr-create` and `pr-merge` again).

### 2026-12-28 18:53:09.485+01:00 - Step 8: the manual approval remedy corrected

Review adoption for issue #16 / feat-16-publish-wait-approval-gate
(PR #18): the Step 8 manual approval remedy text corrected. The
operator's `POST .../pending_deployments` call needs `comment` as well
as `environment_ids` and `state: approved` — the GitHub REST endpoint
requires all three body parameters. An operator who omits `comment`
gets HTTP 422.

### 2026-12-28 18:14:19.429+01:00 - Step 8: approval-gate documentation

Step 8 now documents the approval-gate behavior of `publish-wait`
(issue #16, feat-16-publish-wait-approval-gate): the
pending-deployments query and the approval notice (pending environment(s),
required reviewers, can-approve flag, approval URL, idempotent re-run),
the gate-aware timeout message, the detection-only hard limit (the
script never approves or mutates a pending deployment), and the manual
approval remedy for operators. The Step 8 failure text now names the
approval gate as a cause of a `waiting` state or a timeout. This update
lands in the same PR as the script change; the v3.1.0 incident recorded
in the "Activated" entry above is unchanged history.

### 2026-12-27 20:14:43.952+01:00 - Activated

Status `draft` → `active`: the first release executed under this SOP,
v3.1.0, succeeded end to end (release commit `0294b34` on `dev`, PR #15
ff-only merged, tag `v3.1.0`, all four `publish.yml` jobs green, GitHub
Release verified with the sdist and wheel assets, notes set from the
changelog section). One incident during the run: the `pypi` environment's
required-reviewer gate parked the "Publish to PyPI" job, the first
`publish-wait` timed out after 45 minutes, and the maintainer approved the
pending deployment via the GitHub API; the idempotent re-run completed.
Hardening `publish-wait` against this approval gate is a candidate
follow-up.

### 2026-12-27 14:38:03.964+01:00 - Created

Created as the normative procedure for releasing `biz-dfch-asdste100mcp`,
consolidating the previously hand-run README "Make a Release" steps
(direct merge plus tag, without the `uv.lock` sync, the CI/merge gates, or
the publication verification) with the ported automation: the staged
`scripts/release.sh` and the `/release` OpenCode command, adapted from the
`biz.dfch.SpecMgr` release machinery (feat-10-release-process, issue #10).
Status is `draft`; the SOP is activated once the first release executed
under it succeeds end to end (expected to be v3.1.0).