---
classification: null
created: '2026-12-27T10:47:00.161+01:00'
id: feat-2-mcp-protocol
status: done
type: feat
updated: '2026-12-27T14:53:05.710+01:00'
version: 1.0.0
---

# Feature: Fix asdste100-mcp Failing under OpenCode's Default (auto) MCP Protocol Negotiation

## Plan

### Overview

Make asdste100-mcp connect reliably under OpenCode's default (`auto`) MCP protocol negotiation, or, if serving the modern protocol over stdio is not feasible, document the required client setting and the reason.

OpenCode (>= v2.4.0) defaults each server's `protocol` setting to `auto`: it probes the server with `server/discover` (the MCP 2026-07-28 revision) before connecting and falls back to the classic `initialize` handshake when the server does not support the probe. asdste100-mcp serves both protocol eras over stdio via the Python `mcp` SDK 2.x (including the locked 2.0.0): the legacy `initialize` handshake (up to protocolVersion `2025-11-25`) and the modern 2026-07-28 revision. The client's first request decides a connection's era: a request carrying the 2026-07-28 `_meta` protocol-version envelope opens the modern era - in which the enveloped `server/discover` reports `supportedVersions: ["2026-07-28"]` and all tools and resources are served - while the `initialize` handshake or any other legacy request opens a legacy connection. The issue-#2 report's `-32601 Method not found` for `server/discover` was an artifact of sending a bare, unenveloped discover, which the SDK version-gates to 2026-07-28 peers by design (`mcp_types/methods.py:122`). Under OpenCode's `auto` negotiation the enveloped probe locks the connection to 2026-07-28, OpenCode's fallback/racing `initialize` is then refused with "connection is serving the 2026-07-28 protocol; the initialize handshake is not accepted" (-32022 - spec-designed: the 2026-07-28 revision has no `initialize` handshake), and OpenCode fails the connect instead of adopting 2026-07-28 as the SDK's own auto-mode client does. The failure is therefore an OpenCode-side negotiation defect, tracked upstream as OpenCode issue #66577 (anomalyco/opencode#66577), and it is intermittent: the same server has connected successfully (tools=15) on earlier connects and failed only on a later reconnect.

A client-side workaround exists (setting `"protocol": "legacy"` in the OpenCode server config), but it is per-client and leaves the out-of-the-box experience broken. This feature therefore makes `asdste100-mcp` connect under OpenCode's default settings without requiring users to set `protocol`. Phase 100 established that the server already serves the modern MCP protocol over stdio via the locked `mcp` SDK - no SDK upgrade or configuration change is required - and Phase 110's hardening assessment found no legitimate in-spec server-side lever against the OpenCode-side defect, so the remedy is documentation-centric: record the outcome, and document the #66577 interaction and the `protocol: "legacy"` fallback in the repository. Phase 120 verifies against real OpenCode.

### Requirements

- REQ-001: asdste100-mcp must connect to every OpenCode version in which `protocol` defaults to `auto` (>= v2.4.0) without an explicit `protocol` key - whether the key is absent or explicitly set to `"auto"` - with all tools and resources loaded.
- REQ-002: If serving the MCP 2026-07-28 protocol over stdio is not feasible, the repository must document the required OpenCode `protocol` setting (e.g., `legacy`) and the reason.
- REQ-003: The outcome (fix or documented workaround) must be linked or referenced to OpenCode issue #66577.
- REQ-004: The remedy must not regress existing behavior (stdio and SSE transports, all tools and resources).

### Acceptance Criteria

- [x] ACC-001: On the current OpenCode release (v2.6.7 or later - the version where the failure was observed; REQ-001 covers all `auto`-default versions >= v2.4.0), asdste100-mcp connects without an explicit `protocol` key (key absent, and `"auto"` set explicitly), is listed as connected with all tools loaded (evidence baseline: tools=15), and the log shows no "initialize handshake is not accepted" error - across repeated connects and reconnects, since the underlying failure is intermittent.
- [x] ACC-002: If serving the modern MCP protocol over stdio is not feasible, the repository documents the required OpenCode `protocol` setting and the reason.
- [x] ACC-003: The outcome is linked or referenced to OpenCode issue #66577.
- [x] ACC-004: The remedy causes no regression: the full test suite and linters pass on Python 3.11, 3.12, and 3.13, and stdio/SSE operation is unchanged apart from the protocol fix.

### Scope

#### Included

- Investigation of whether the server can serve the modern MCP 2026-07-28 protocol over stdio (newer `mcp` SDK or configuration).
- If feasible: the change that lets OpenCode's `auto` negotiation succeed (SDK upgrade or configuration).
- If not feasible: repository documentation of the required OpenCode `protocol` setting and the reason.
- Verification: connect the local branch build of asdste100-mcp to OpenCode with no `protocol` key and confirm tools and resources load across repeated connects and reconnects.
- Linking the outcome to OpenCode issue #66577 and closing out the tracking issue (#2) with the outcome.

#### Explicitly Out Of Scope

- Fixing OpenCode itself (upstream issue #66577 is owned by OpenCode).
- Protocol negotiation of other MCP clients (unless the same defect affects them).
- New tools, resources, or vocabulary features beyond the connection fix.
- Changes to the SSE transport or the CLI surface beyond what the fix requires.

### Design Notes

Direct stdio probing (Phase 100, 2026-12-27; full outputs in `evidence/probe_results_2026-12-27.md`) shows that the server's protocol behavior depends on how `server/discover` is sent:

| Request | Response |
|---|---|
| bare (unenveloped) `server/discover` | `-32601 Method not found` - version gating by SDK design: the method is registered only for 2026-07-28-era peers (`mcp_types/methods.py:122`), and a bare request opens a legacy connection where the method is not registered |
| enveloped `server/discover` (2026-07-28 `_meta`) | Accepted, returns `supportedVersions: ["2026-07-28"]`; locks the connection to the modern era |
| `initialize` (protocolVersion `2025-11-25`) on a legacy connection | Accepted, returns `protocolVersion: 2025-11-25` |
| `initialize` on a modern-locked connection | `-32022` UNSUPPORTED_PROTOCOL_VERSION naming the served versions - spec-designed: the 2026-07-28 revision has no `initialize` handshake |

The Python `mcp` SDK 2.x stdio transport (including the locked 2.0.0) implements both eras: the dual-era loop (`serve_dual_era_loop`, `server/runner.py:603`) lets the client's first request pick the era, the modern era serves all 15 tools and 2 resources, and SDK auto-mode clients (2.0.0 and 2.4.1) connect end-to-end at protocol_version 2026-07-28. The original issue-#2 probe's `-32601` was an artifact of the bare, unenveloped discover; the premise that SDK 2.x stdio lacks `server/discover` is refuted.

Remedy (a) - serve the modern protocol - is therefore already satisfied by the locked SDK, with no SDK upgrade or configuration change (see Decisions Made). The remaining failure mode is OpenCode-side (#66577): OpenCode locks the connection modern, its fallback/racing `initialize` is refused (spec-correct), and OpenCode fails the connect instead of adopting 2026-07-28. Phase 110's server-side hardening assessment (Decisions Made) found no legitimate in-spec lever to make OpenCode's `auto` negotiation robust against this; the remedy is documentation-centric.

### Task List

#### Phase 100: Investigation

- [x] Task 100.100: Check whether a newer `mcp` SDK release adds modern stdio / `server/discover` support (MCP 2026-07-28).
- [x] Task 100.110: Verify by direct stdio probing whether asdste100-mcp can serve the 2026-07-28 protocol after an SDK upgrade or configuration change.
- [x] Task 100.120: Confirm whether the failure is purely an OpenCode-side negotiation defect (OpenCode #66577) and pick the remedy: serve the modern protocol (a) or document the client setting (b); record the pick in the Progress `### Decisions Made` section. If (b) is picked (or the probe experiment is abandoned), revert any experimental SDK upgrade or configuration change so the worktree and `uv.lock` are clean before Phase 110.

#### Phase 110: Remedy

- [x] Task 110.100: Implement the chosen remedy (SDK upgrade or configuration to serve the modern protocol, or repository documentation of the `protocol` requirement).
- [x] Task 110.110: Record the outcome and the OpenCode #66577 reference in the repository (README/docs).
- [x] Task 110.120: If remedy (a) changes runtime behavior and ships in a release, bump the `pyproject.toml` version and add a CHANGELOG.md entry per repo convention; if remedy (b) is documentation-only, record in this document that no release work is required.

#### Phase 120: Verification

- [x] Task 120.100: Wire the local branch build into OpenCode (e.g., `uv run --frozen asdste100-mcp` from this worktree - not the published `uvx` package, which would test the unfixed release) with no `protocol` key, and confirm tools and resources load across repeated connects and reconnects.
- [x] Task 120.110: Run ruff format/check, pylint (advisory), and the unittest suite on Python 3.11, 3.12, and 3.13 (repo quality gate).
- [x] Task 120.120: Verify all acceptance criteria, then update and close GitHub issue dfch/biz.dfch.AsdSte100Mcp#2 with the outcome (fix or documented workaround).

## Progress

### Current Status

**As of 2026-12-27**: Merge complete — origin/dev (feat-3 harness bundle + feat-4 Python 3.14) merged into the feature branch as commit 6789d7e with an additive README conflict resolution; post-merge gates green (ruff format/check, 101 files; harness-bundle parity — bundle unchanged; unittest 128 OK on Python 3.11/3.12/3.13/3.14); post-implementation review complete — all four acceptance criteria met, merge clean/additive, evidence discipline verified — and its findings applied as a docs-only change set (README two-path rewrite of the OpenCode caveat, envelope-contract note, CHANGELOG entry, stat-claim correction, provenance note). Phase 120 verification stands as recorded: 21/21 default-auto connects plus 7 reconnect cycles on OpenCode v2.6.7 (pre-#70483), zero "initialize handshake is not accepted" occurrences, `protocol: "legacy"` workaround verified 2/2 (`evidence/verification_2026-12-27.md`). The feature delta is docs/evidence only — `README.md`, `CHANGELOG.md`, and `.specmgr/feat/feat-2-mcp-protocol/**` — with no runtime changes (`src/`, `tests/`, `pyproject.toml`, `uv.lock` untouched). PR #9 merged into dev (0765432, head 6789d7e). The review's docs-only fix set postdated the merge head (commit ed672d0) and lands via this follow-up branch `docs/feat-2-review-fixes` (cherry-pick onto origin/dev 81631a7). Issue dfch/biz.dfch.AsdSte100Mcp#2: outcome comment posted and issue closed. **Done** — feature closed.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27T14:53:05.710+01:00 - Post-merge review fixes landed via follow-up branch

PR #9 was merged into dev (0765432, head 6789d7e) before the post-implementation review fix commit ed672d0 (2026-12-27 14:42:43 +01:00) existed, so the review's docs-only fix set — the README two-path rewrite of the OpenCode auto-negotiation caveat (the review's sole ERROR), the envelope-contract note, the CHANGELOG entry, and this plan's bookkeeping corrections — missed the merge. Landed via branch docs/feat-2-review-fixes: ed672d0 cherry-picked onto origin/dev (81631a7, including the 14:34:23 close commit); README.md and CHANGELOG.md applied cleanly; the conflict in this plan was resolved keeping status `done`, merging the Current Status narrative, and stacking the Updates entries newest-first. Follow-up PR opened against dev (docs-only); frontmatter status remains `done`.

#### 2026-12-27T14:37:06.452+01:00 - Post-merge integration and post-implementation review

(a) Merge: origin/dev (feat-3 harness bundle + feat-4 Python 3.14) merged into feat-2-mcp-protocol as commit 6789d7e; the only conflict was README.md, resolved additively (the feat-2 caveat and the feat-3 harness-install sections both preserved, feat-2 first). (b) Post-merge gate green: ruff format --check + ruff check (101 files), harness-bundle parity (regenerated bundle unchanged - no drift), unittest Ran 128 tests OK on Python 3.11, 3.12, 3.13, and 3.14. (c) Post-implementation review verdict: all four ACCs met, merge clean/additive, evidence discipline verified (evidence files unmodified; the wire capture matches the recorded claims). Findings applied as a docs-only change set: README two-path rewrite of the OpenCode auto-negotiation caveat (happy path vs. probe-failure path, aligned with Decisions Made #1 and the issue-#2 close-out framing), the envelope-contract note in "Protocol negotiation (MCP eras)" (era routing keys off the version key alone; `DiscoverRequest` validation requires the full envelope), a CHANGELOG entry for the two README sections, correction of the volatile file-count claims in this plan (replaced with the durable docs/evidence-only delta claim), and the provenance note for the "OpenCode (>= v2.4.0) defaults `protocol` to `auto`" claim under More Information. No task or ACC checkbox was added, renumbered, or toggled; frontmatter status remains `review`.

#### 2026-12-27T14:34:23.482+01:00 - PR #9 merged; feature closed

- PR #9 (feat-2-mcp-protocol) merged into dev (0765432).
- Pre-merge: origin/dev merged into the branch (6789d7e), resolving the README.md conflict additively — the feat-2 OpenCode auto-negotiation caveat (H3 under Add to OpenCode) and the feat-3 harness-file installation section (H2) both kept, neither side's content changed; post-merge gates green (ruff format/check, harness-bundle parity, unittest 128 OK on Python 3.11–3.14); PR CI green on all four legs.
- Status set to done; issue #2 closed 2026-12-27T12:49:33Z with the outcome comment.
- PR #9 link added under Related PRs / Commits.

#### 2026-12-27T13:51:23.796+01:00 - Phase 120 verification complete; issue #2 commented and closed

Phase 120 (tasks 120.100-120.120) complete; all three marked done; all four ACC checkboxes marked met (verdicts below). (1) Real-OpenCode verification (Task 120.100) — no simulation fallback needed: headless OpenCode v2.6.7 (the current release; pre-#70483) driven through an isolated config (`OPENCODE_CONFIG_DIR` + XDG data/cache/state dirs under `/tmp/opencode/feat2-verify`; the live config, live service, and live uvx-based servers untouched) against the local branch build (editable venv binary — not the published uvx package). 24 connects total: 21 default-auto (13 with the `protocol` key absent, 8 with explicit `"protocol": "auto"`) across fresh processes and a persistent serve, 7 in-process reconnect cycles (`opencode reload` — v2.6.7's reconnect trigger; a killed server child is not auto-reconnected, recorded as evidence), 2 `protocol: "legacy"` workaround connects (verifies the README remedy at OpenCode level), 1 wire-capture diagnostic. Every connect: `mcp.list` connected, `tools=15`, resource catalog 2 resources + 1 template, zero "initialize handshake is not accepted" occurrences (the only connect-failure line in any log is a documented capture-harness artifact, Decisions Made). Wire capture (transparent stdio proxy, source embedded in the evidence file) proves v2.6.7's actual auto path on this build: enveloped `server/discover` -> `supportedVersions: ["2026-07-28"]` -> modern era adopted directly (`subscriptions/listen`, `tools/list`, `prompts/list`, all enveloped) — no `initialize` sent on the happy path. Upstream-fix release status: anomalyco/opencode#70483 merged 2026-12-27T10:32:28Z, not in any confirmed release (latest stable v2.6.7 published 2026-12-22 predates it; `cli-rs-*` previews are a separate line). Evidence: new `evidence/verification_2026-12-27.md` (existing evidence files untouched). (2) Quality gate (Task 120.110): ruff format --check + ruff check green and unittest **Ran 97 tests OK** on Python 3.11, 3.12, and 3.13; pylint advisory 9.54/10 identical on all three (CI runs `|| true`); note: per-version lint runs need `--extra dev` (`uv run --python <ver> --frozen` provisions a runtime-only env; ruff/pylint live in the dev/test extras) — unittest ran exactly as specified; vulture N/A for this repo (no whitelist.py, no vulture dependency). No runtime code changed anywhere on the feature branch - the feature delta is docs/evidence only (`README.md`, `CHANGELOG.md`, and `.specmgr/feat/feat-2-mcp-protocol/**`), with NO runtime changes (`src/`, `tests/`, `pyproject.toml`, `uv.lock` untouched), so stdio/SSE behavior is unchanged by construction. (3) ACC verdicts (Task 120.120): ACC-001 **met** — 21/21 default-auto connects green across repeated connects and 7 reconnect cycles (caveat recorded precisely, Decisions Made: the #66577 failure class is probe-failure/race-conditional — e.g. the issue's uvx cold start — and #70483 is pending release, so slow-start conditions remain dependent on the upstream fix); ACC-002 **met** — the "not feasible" condition is not triggered (modern protocol served over stdio, re-proven on the wire) and the README documentation + `protocol: "legacy"` workaround shipped anyway (Phase 110) and the workaround is verified; ACC-003 **met** — README links anomalyco/opencode#66577 and #70483, plus plan, evidence, and the issue comment; ACC-004 **met** — matrix green x3 versions + zero runtime changes. (4) Issue dfch/biz.dfch.AsdSte100Mcp#2: outcome comment posted (issuecomment-8120704889) and the issue closed 2026-12-27T12:49:33Z.

#### 2026-12-27T13:07:00.620+01:00 - Phase 110 remedy complete

Phase 110 (tasks 110.100-110.120) complete; all three marked done. (1) Evidence-script reformat (maintainer decision: reformat, do not exclude `.specmgr` from ruff): `evidence/probe_mcp.py` and `evidence/probe_race.py` - the repo's only ruff failures (15 errors: E401/E501/E701/E702) - reformatted via `ruff format` + `ruff check --fix`; whole-repo `ruff format --check`/`ruff check` now green. No string-literal content or logic changed, and both scripts re-run as-is against the sibling repo's vocab files reproduce the recorded expectations (bare `server/discover` -> `-32601`; `initialize` 2025-11-25 -> accepted; probe_race run A legacy accepted, run B race discover -> `-32601` + initialize accepted). Equivalence proof: the only raw-AST difference is ruff's E401 autofix splitting `import json, subprocess, threading, time` into four single-alias imports - required to pass ruff; the inline-`# noqa` alternative would be a linter suppression, contrary to the maintainer decision - so the proof compares ASTs with multi-alias imports expanded on both sides (identical for both files) plus a string-literal multiset check (unchanged). (2) Hardening-lever assessment (binding decision: assess levers before concluding): first-response latency ~1.0 s decomposed - ~0.85 s is the `mcp` SDK import stack (`mcp.server` ~670 ms cumulative, `mcp_types` ~250 ms, `mcp.client` ~200 ms), Vocab ~160 ms, Rules ~5 ms, Nlp ~0 ms - with no safe reduction inside app code and an unproven trigger (Phase 100: the server is not slow-starting; OpenCode's mishandling may be unconditional); the SDK exposes no configuration knob for the dual-era handshake (era determination is hardcoded in `serve_dual_era_loop`); the -32022 payload already names the supported and requested versions (`UnsupportedProtocolVersionErrorData`, `mcp_types/_types.py:414`); bare-discover version gating is SDK design; legacy-only would violate REQ-001. Outcome: no server-side code change (see Decisions Made). (3) Documentation: README.md gained `### Protocol negotiation (MCP eras)` (dual-era stdio, enveloped vs bare `server/discover`, spec-designed -32022 refusal) and `### OpenCode auto-negotiation caveat` (links to anomalyco/opencode#66577 and dfch/biz.dfch.AsdSte100Mcp#2, the `protocol: "legacy"` workaround with config example, upstream-fix status, pointer to this plan and the evidence folder) - satisfies REQ-002's documentation spirit and REQ-003. (4) Release work: none required - no runtime behavior change ships, so no version bump and no CHANGELOG entry (Task 110.120). (5) Plan self-consistency: Overview and Design Notes corrected per Phase 100 (the SDK-lacks-`server/discover` premise refuted; probe table re-contextualized: bare discover -> -32601 by version gating, enveloped discover -> 2026-07-28, -32022 by design). Gate: ruff format/check green repo-wide; unittest Ran 97 tests OK; plan parses via specmgr.

#### 2026-12-27T11:57:57.955+01:00 - Phase 100 investigation complete

Phase 100 (tasks 100.100-100.120) complete; all three marked done. Findings: (1) No newer `mcp` release exists - 2.4.1 is the PyPI latest as of today - and the modern-stdio support the plan expected an upgrade to provide is already present in the locked 2.0.0 and in every 2.x release: the `server/discover` handler (`server/lowlevel/server.py:517`), the dual-era stdio loop (`serve_dual_era_loop`, `server/runner.py:603`), and the 2026-07-28 version gating (`mcp_types/methods.py:122`). (2) Direct stdio probes against the unmodified worktree server prove it already serves 2026-07-28: an enveloped `server/discover` returns `supportedVersions: ["2026-07-28"]`, `tools/list` in the modern era returns all 15 tools, and `initialize` on a modern-locked connection returns the exact `-32022` error from issue #2. The original probe's `-32601` was an artifact of sending a bare (unenveloped) discover, which is version-gated to 2026-07-28 peers by design - the Design Notes premise that SDK 2.4.1 stdio lacks `server/discover` is refuted. (3) The failure is confirmed as an OpenCode-side negotiation defect (#66577): OpenCode's probe locks the connection modern, then its fallback `initialize` is refused (spec-correct) and OpenCode fails the connect instead of adopting 2026-07-28; the SDK's own auto client handles this race (re-probe on -32022) and connects end-to-end at protocol_version 2026-07-28 with both SDK 2.0.0 and 2.4.1. Decision: remedy (a) - see Decisions Made. Worktree state: pristine - no SDK upgrade or configuration change was needed or made; the 2.4.1 equivalence check ran as an ephemeral `uv run --frozen --with mcp==2.4.1` overlay, and `git status` confirms `pyproject.toml`/`uv.lock` untouched. Server first-response latency is ~1.0 s (not a slow-starting server). Full outputs, source references, and probe sources: `evidence/probe_results_2026-12-27.md`.

#### 2026-12-27T11:34:44.467+01:00 - Adopted refine-feature findings

Applied all ten findings of the pre-implementation refine-feature pass (gaps G1-G3, discrepancy D1, improvements I1-I6): ACC-001 and Task 120.100 now require repeated connects and reconnects against the local branch build instead of the published `uvx` package (G1, I3); REQ-001 and ACC-001 version ranges aligned and de-duplicated, covering key-absent and explicit `"auto"` (D1, I4); ACC-001 now names observable evidence - connected status, tools=15 baseline, no handshake error in the log (I2); Task 100.120 records the remedy pick and reverts experimental probe changes when remedy (b) is chosen (G3, I1); added Task 110.120 (conditional release work) and Task 120.120 (close out issue #2) (I5, G2); added the Decisions Made section (I1); noted the sibling-repo evidence dependency under More Information (I6).

#### 2026-12-27T11:02:03.964+01:00 - Investigation artifacts consolidated

Copied the feat-2 investigation artifacts (issue #2, 2026-12-27) from `/tmp/opencode` into this feature's `evidence/` folder and moved the feature document from the dev working tree into the `feat-2-mcp-protocol` worktree, so all feat-2 items now live in this feature.

#### 2026-12-27T09:46:59.906Z - Created

Feature plan created. This document is the source of truth for the feature; GitHub issue dfch/biz.dfch.AsdSte100Mcp#2 is the tracking issue (see Related PRs / Commits).

### Decisions Made

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27T13:51:23.796+01:00 - Phase 120 verification judgments: ACC-001 met-with-caveat framing, reload-driven reconnects, wire capture, gate-command deviation

Phase 120 settled four judgment calls:

1. **ACC-001 framing — met, caveat recorded precisely (not fudged).** On the current release (v2.6.7 — the only release, and pre-#70483), the branch build connected 21/21 under default auto negotiation (key absent and explicit `"auto"`) across fresh processes and persistent-serve reconnect cycles, with tools=15, 2 resources + 1 template, and zero handshake errors — the ACC's literal requirements are satisfied. The caveat, stated explicitly in the evidence file and the issue comment: the intermittent #66577 failure class is conditional on the auto probe failing or racing (e.g. the issue's `uvx` cold start with four extra vocab files); with this build's fast warm start (~1 s to first response) the probe succeeds first-try on every connect and the defect path is not reached (wire-verified). The upstream hardening fix anomalyco/opencode#70483 (merged 2026-12-27) is not in any confirmed release yet, so REQ-001's full satisfaction under slow-start conditions still depends on it shipping — consistent with the 2026-12-27T13:07 decision. No simulation fallback was used: real headless OpenCode verification was fully achievable in an isolated environment.
2. **Reconnect methodology — `opencode reload` is the in-process reconnect trigger.** v2.6.7 exposes no API-driven reconnect (`mcp.connect`/`mcp.disconnect` are not registered server-side operations), and a killed local server child is not auto-reconnected (recorded evidence: clean `failed` status, no respawn within ~75 s; new sessions and config rewrites do not recover it); `opencode reload` restarts the MCP client (fresh spawn + fresh negotiation) and was used for all 7 reconnect cycles. The process-kill behavior is recorded as evidence of failure handling, not used as the reconnect mechanism.
3. **Wire capture added as supplementary diagnostic evidence.** A byte-transparent stdio proxy (source embedded in the evidence file) captured OpenCode's actual negotiation sequence against the local build, upgrading era attribution from inference (Phase 100 probes) to observation (no `initialize` sent; 2026-07-28 era end-to-end). One harness artifact recorded honestly: the first proxy attempt deadlocked (`BufferedReader.read(65536)` blocks until the buffer fills; fixed with `read1()`) and its timeout appears in the logs as a documented capture failure, not server/OpenCode behavior.
4. **Gate-command deviation recorded.** Per-version lint runs require `--extra dev`: `uv run --python <ver> --frozen` provisions a runtime-only environment (47 packages) in which ruff/pylint cannot spawn; `dev` = `[test]` + ruff, so one extra flag covers both. unittest ran exactly as the phase specifies (no extra needed; 97 OK x3). vulture is N/A for this repo (no `whitelist.py`, no vulture dependency in pyproject.toml/uv.lock); this repo's gate is ruff + unittest + advisory pylint per AGENTS.md.

#### 2026-12-27T13:07:00.620+01:00 - No server-side code change: remedy (a) is already satisfied by the locked SDK; the failure is OpenCode-side #66577

Phase 110 hardening assessment (per the binding decision to assess legitimate in-spec race-mitigation levers before concluding on code changes). Lever verdicts:

| Lever | Verdict | Rationale |
|---|---|---|
| Startup/first-response latency (~1.0 s; #66577 is titled "slow-starting local server fails") | No change | Measured decomposition: ~0.85 s is the `mcp` SDK import stack (`mcp.server` ~670 ms cumulative; `mcp_types` ~250 ms; `mcp.client` ~200 ms), Vocab loading ~160 ms, Rules ~5 ms, Nlp ~0 ms (WordNet lazy). No safe reduction inside app code - the dominant cost is the SDK's own import graph - and any lazy-import restructuring would be a high-risk refactor (REQ-004) for an unproven benefit: Phase 100 established the server is not slow-starting, and OpenCode's mishandling of -32022 may be unconditional, so a faster start may not avoid the trigger at all. |
| SDK configuration affecting dual-era handshake/ordering or probe handling | No lever exists | Era determination is hardcoded in `serve_dual_era_loop` (`server/runner.py`): the first request carrying the 2026-07-28 `_meta` envelope opens the modern era; `initialize` or any bare request opens a legacy one. `_PRE_REQUEST_REPLAY_LIMIT` and `inline_methods` are module constants; the SDK server surface exposes no configuration or environment knob for era, handshake order, or probe handling. |
| Error-payload enrichment (anything more actionable for clients in -32022) | Rejected | The payload is already spec-complete: `UnsupportedProtocolVersionErrorData` (`mcp_types/_types.py:414`) carries `supported` and `requested`, and the error message names the served versions and the client remedy. The defect is that OpenCode ignores the payload, not that it lacks information; the payload is SDK-constructed, so changing it would mean patching the SDK (not legitimate). |
| Version-gating of bare `server/discover` | Rejected | SDK design: `server/discover` is registered only for 2026-07-28-era peers (`mcp_types/methods.py:122`), and a bare request opens a legacy connection where the method is unregistered, yielding -32601. Changing it would be an SDK fork / spec deviation. It is also irrelevant to OpenCode, which sends an enveloped discover. |
| Disabling the modern era / forcing legacy-only | Rejected | Would violate REQ-001's intent (serve the modern protocol), and no SDK knob exists - the era is decided per connection by the client's first request. |

Conclusion: no server-side code change. Remedy (a) - serve the modern protocol - is already satisfied by the locked SDK (2.0.0), and the issue-#2 failure is an OpenCode-side negotiation defect (#66577) that no legitimate in-spec server lever can fix: the server's -32022 refusal is spec-correct, and it is OpenCode that fails the connect instead of adopting the named modern version. Consequence: REQ-001 ultimately depends on the upstream OpenCode fix - anomalyco/opencode#70483 (retry stdio protocol negotiation) was merged 2026-12-27 but was not yet in a confirmed OpenCode release at the time of writing; until it ships, `protocol: "legacy"` remains the user workaround (documented in README.md). Phase 120's real-OpenCode verification settles ACC-001 vs the ACC-002 documentation path.

#### 2026-12-27T11:57:57.955+01:00 - Remedy (a) picked: serve the modern protocol over stdio

Per the plan's decision rule - (a) only if the SDK can actually serve the 2026-07-28 protocol over stdio, verified by probe - remedy (a) is picked. The probes verified it on the unmodified, locked-SDK server: enveloped `server/discover` returns `supportedVersions: ["2026-07-28"]`, the modern era serves all 15 tools, and SDK auto-mode clients (2.0.0 and 2.4.1) connect end-to-end at protocol_version 2026-07-28 (`evidence/probe_results_2026-12-27.md`). The issue-#2 failure is confirmed as purely an OpenCode-side negotiation defect (#66577): the server's `-32022` refusal of `initialize` on a modern-locked connection is spec-correct, and OpenCode fails the connect instead of adopting the named modern version, while the SDK's `negotiate_auto` recovers from exactly this race by re-probing. Rationale and implication for Phase 110: because the modern protocol is already served by the locked SDK (2.0.0), (a) requires no SDK upgrade - Phase 110's work is verification, server-side race hardening where levers exist, and documenting the #66577 interaction plus the `protocol: "legacy"` fallback (REQ-003). Caveat for the orchestrator: if OpenCode's mishandling of -32022 is unconditional rather than latency-triggered, REQ-001 ultimately depends on the upstream OpenCode fix (out of scope); the ~1.0 s first-response latency suggests the slow-start trigger may not apply, and Phase 120's OpenCode verification will settle it.

#### 2026-12-27T11:34:44.467+01:00 - Adopted all refine-feature findings before implementation

The maintainer adopted all ten findings (G1-G3, D1, I1-I6) of the pre-implementation refine-feature pass; the plan changes are detailed in the Updates entry of the same timestamp. The (a)/(b) remedy pick will be recorded here once Task 100.120 decides it.

### Related PRs / Commits

- [Issue #2](https://github.com/dfch/biz.dfch.AsdSte100Mcp/issues/2): tracking issue for this feature.
- [PR #9](https://github.com/dfch/biz.dfch.AsdSte100Mcp/pull/9): implementation PR for this feature; merged into dev (0765432).

### More Information

- Upstream defect: OpenCode issue #66577 ("slow-starting local server fails under default protocol - initialize handshake is not accepted"); its documented remedy is to set `protocol` explicitly on the server.
- Client-side workaround (per-client, unblocks users today): set `"protocol": "legacy"` for the asdste100 server in the OpenCode config; OpenCode then skips the `server/discover` probe and connects via `initialize`, which the server supports.
- Investigation artifacts: this feature's `evidence/` folder collects the 2026-12-27 issue-#2 investigation - `probe_mcp.py` (direct stdio probe of `server/discover`/`initialize`), `probe_race.py` (negotiation-race simulation), `asdste100-issue.md` (issue #2 body draft), and OpenCode bundle evidence greps `p1.txt`, `p7.txt`, `p8.txt`, `q1.txt`, `q2.txt`, `q3.txt`. Phase 100 (2026-12-27) added `probe_results_2026-12-27.md` - SDK-release survey, direct stdio probe outputs (locked SDK and 2.4.1 overlay), end-to-end auto/legacy client results, startup latency, and the embedded probe-script sources.
- Phase 120 verification evidence: `verification_2026-12-27.md` - real-OpenCode v2.6.7 verification (24 connects incl. 7 reconnect cycles; key-absent/auto/legacy variants), wire capture of OpenCode's negotiation sequence, upstream-fix release status, and the 3-version quality-gate matrix.
- Sibling-repo dependency: the evidence probes (and the issue's repro config) hardcode absolute `--file` paths into `biz.dfch.AsdSte100TechnicalWords` (vocab-ears.jsonl, cpre-glossary-en.jsonl, vocab-rfc2119.jsonl, vocab-google-style-guide.jsonl); re-running the probes or wiring the OpenCode verification config requires that checkout (or parameterized paths). The Phase 100 probes (`probe_results_2026-12-27.md`) do not need the sibling repo - they run the server with built-in vocab/rules defaults.
- Provenance of the ">= v2.4.0" claim: "OpenCode (>= v2.4.0) defaults `protocol` to `auto`" originates from the issue-#2 report and OpenCode bundle evidence (schema/behavior greps `p7.txt`/`q1.txt`); it was not independently pinned to OpenCode release notes (no such artifact in `evidence/`).
