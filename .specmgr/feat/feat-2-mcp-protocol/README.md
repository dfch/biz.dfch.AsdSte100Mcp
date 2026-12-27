---
classification: null
created: '2026-12-27T10:47:00.161+01:00'
id: feat-2-mcp-protocol
status: planning
type: feat
updated: '2026-12-27T11:59:29.998+01:00'
version: 1.0.0
---

# Feature: Fix asdste100-mcp Failing under OpenCode's Default (auto) MCP Protocol Negotiation

## Plan

### Overview

Make asdste100-mcp connect reliably under OpenCode's default (`auto`) MCP protocol negotiation, or, if serving the modern protocol over stdio is not feasible, document the required client setting and the reason.

OpenCode (>= v2.4.0) defaults each server's `protocol` setting to `auto`: it probes the server with `server/discover` (the MCP 2026-07-28 revision) before connecting and falls back to the classic `initialize` handshake when the server does not support the probe. asdste100-mcp is a legacy-era stdio server: direct probing shows that `server/discover` returns `-32601 Method not found`, while `initialize` (protocolVersion `2025-11-25`) is accepted. The Python `mcp` SDK (2.4.1) stdio transport implements the `initialize` handshake but not `server/discover`, so the server never serves the 2026-07-28 revision; under `auto` negotiation the probe and the handshake fallback race, and the `initialize` handshake is sent on a connection that has already moved toward 2026-07-28 and is rejected with "connection is serving the 2026-07-28 protocol; the initialize handshake is not accepted". The same failure mode is tracked upstream as OpenCode issue #66577, and it is intermittent: the same server has connected successfully (tools=15) on earlier connects and failed only on a later reconnect.

A client-side workaround exists (setting `"protocol": "legacy"` in the OpenCode server config), but it is per-client and leaves the out-of-the-box experience broken. This feature therefore makes `asdste100-mcp` connect under OpenCode's default settings without requiring users to set `protocol`: either by serving the modern MCP protocol over stdio (SDK upgrade or configuration), or, if that is not feasible, by documenting the required client setting and its rationale in the repository.

### Requirements

- REQ-001: asdste100-mcp must connect to every OpenCode version in which `protocol` defaults to `auto` (>= v2.4.0) without an explicit `protocol` key - whether the key is absent or explicitly set to `"auto"` - with all tools and resources loaded.
- REQ-002: If serving the MCP 2026-07-28 protocol over stdio is not feasible, the repository must document the required OpenCode `protocol` setting (e.g., `legacy`) and the reason.
- REQ-003: The outcome (fix or documented workaround) must be linked or referenced to OpenCode issue #66577.
- REQ-004: The remedy must not regress existing behavior (stdio and SSE transports, all tools and resources).

### Acceptance Criteria

- [ ] ACC-001: On the current OpenCode release (v2.6.7 or later - the version where the failure was observed; REQ-001 covers all `auto`-default versions >= v2.4.0), asdste100-mcp connects without an explicit `protocol` key (key absent, and `"auto"` set explicitly), is listed as connected with all tools loaded (evidence baseline: tools=15), and the log shows no "initialize handshake is not accepted" error - across repeated connects and reconnects, since the underlying failure is intermittent.
- [ ] ACC-002: If serving the modern MCP protocol over stdio is not feasible, the repository documents the required OpenCode `protocol` setting and the reason.
- [ ] ACC-003: The outcome is linked or referenced to OpenCode issue #66577.
- [ ] ACC-004: The remedy causes no regression: the full test suite and linters pass on Python 3.11, 3.12, and 3.13, and stdio/SSE operation is unchanged apart from the protocol fix.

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

Direct stdio probing of the current server shows:

| Request | Response |
|---|---|
| `server/discover` | `-32601 Method not found` (not implemented) |
| `initialize` (protocolVersion `2025-11-25`) | Accepted, returns `protocolVersion: 2025-11-25` |

The Python `mcp` SDK 2.4.1 stdio transport implements the `initialize` handshake but not `server/discover`, so the server never serves the 2026-07-28 revision, while OpenCode's `auto` negotiation races the probe against the handshake fallback. The remedy is therefore either:

- (a) Serve the modern protocol: upgrade or replace the transport layer so the server answers `server/discover` and serves the 2026-07-28 revision over stdio, letting OpenCode's `auto` probe succeed. This depends on SDK capability.
- (b) Document the client setting: accept the upstream defect (OpenCode #66577) and document the `protocol: "legacy"` client setting and its rationale in the repository.

### Task List

#### Phase 100: Investigation

- [x] Task 100.100: Check whether a newer `mcp` SDK release adds modern stdio / `server/discover` support (MCP 2026-07-28).
- [x] Task 100.110: Verify by direct stdio probing whether asdste100-mcp can serve the 2026-07-28 protocol after an SDK upgrade or configuration change.
- [x] Task 100.120: Confirm whether the failure is purely an OpenCode-side negotiation defect (OpenCode #66577) and pick the remedy: serve the modern protocol (a) or document the client setting (b); record the pick in the Progress `### Decisions Made` section. If (b) is picked (or the probe experiment is abandoned), revert any experimental SDK upgrade or configuration change so the worktree and `uv.lock` are clean before Phase 110.

#### Phase 110: Remedy

- [ ] Task 110.100: Implement the chosen remedy (SDK upgrade or configuration to serve the modern protocol, or repository documentation of the `protocol` requirement).
- [ ] Task 110.110: Record the outcome and the OpenCode #66577 reference in the repository (README/docs).
- [ ] Task 110.120: If remedy (a) changes runtime behavior and ships in a release, bump the `pyproject.toml` version and add a CHANGELOG.md entry per repo convention; if remedy (b) is documentation-only, record in this document that no release work is required.

#### Phase 120: Verification

- [ ] Task 120.100: Wire the local branch build into OpenCode (e.g., `uv run --frozen asdste100-mcp` from this worktree - not the published `uvx` package, which would test the unfixed release) with no `protocol` key, and confirm tools and resources load across repeated connects and reconnects.
- [ ] Task 120.110: Run ruff format/check, pylint (advisory), and the unittest suite on Python 3.11, 3.12, and 3.13 (repo quality gate).
- [ ] Task 120.120: Verify all acceptance criteria, then update and close GitHub issue dfch/biz.dfch.AsdSte100Mcp#2 with the outcome (fix or documented workaround).

## Progress

### Current Status

**As of 2026-12-27**: Phase 100 (Investigation) complete - tasks 100.100-100.120 done. Direct stdio probes prove the unmodified server (locked `mcp` 2.0.0) already serves the MCP 2026-07-28 protocol over stdio (enveloped `server/discover` returns `supportedVersions: ["2026-07-28"]`; the modern era serves all 15 tools; SDK auto-mode clients connect end-to-end at protocol_version 2026-07-28), and the issue-#2 failure is confirmed as an OpenCode-side negotiation defect (#66577). The plan's premise that the SDK's stdio transport lacks `server/discover` is refuted: the handler exists (also in the locked 2.0.0), and the original probe's `-32601` was an artifact of sending a bare, unenveloped discover, which is version-gated to 2026-07-28 peers by design. Remedy (a) - serve the modern protocol - is picked (see Decisions Made); since the capability already ships in the locked SDK, Phase 110 needs no SDK upgrade: its work is verification, race hardening where server-side levers exist, and documenting the #66577 interaction and the `protocol: "legacy"` fallback. Worktree and `uv.lock` are pristine (the 2.4.1 equivalence check ran as an ephemeral overlay). Ready for Phase 110.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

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

#### 2026-12-27T11:57:57.955+01:00 - Remedy (a) picked: serve the modern protocol over stdio

Per the plan's decision rule - (a) only if the SDK can actually serve the 2026-07-28 protocol over stdio, verified by probe - remedy (a) is picked. The probes verified it on the unmodified, locked-SDK server: enveloped `server/discover` returns `supportedVersions: ["2026-07-28"]`, the modern era serves all 15 tools, and SDK auto-mode clients (2.0.0 and 2.4.1) connect end-to-end at protocol_version 2026-07-28 (`evidence/probe_results_2026-12-27.md`). The issue-#2 failure is confirmed as purely an OpenCode-side negotiation defect (#66577): the server's `-32022` refusal of `initialize` on a modern-locked connection is spec-correct, and OpenCode fails the connect instead of adopting the named modern version, while the SDK's `negotiate_auto` recovers from exactly this race by re-probing. Rationale and implication for Phase 110: because the modern protocol is already served by the locked SDK (2.0.0), (a) requires no SDK upgrade - Phase 110's work is verification, server-side race hardening where levers exist, and documenting the #66577 interaction plus the `protocol: "legacy"` fallback (REQ-003). Caveat for the orchestrator: if OpenCode's mishandling of -32022 is unconditional rather than latency-triggered, REQ-001 ultimately depends on the upstream OpenCode fix (out of scope); the ~1.0 s first-response latency suggests the slow-start trigger may not apply, and Phase 120's OpenCode verification will settle it.

#### 2026-12-27T11:34:44.467+01:00 - Adopted all refine-feature findings before implementation

The maintainer adopted all ten findings (G1-G3, D1, I1-I6) of the pre-implementation refine-feature pass; the plan changes are detailed in the Updates entry of the same timestamp. The (a)/(b) remedy pick will be recorded here once Task 100.120 decides it.

### Related PRs / Commits

- [Issue #2](https://github.com/dfch/biz.dfch.AsdSte100Mcp/issues/2): tracking issue for this feature.

### More Information

- Upstream defect: OpenCode issue #66577 ("slow-starting local server fails under default protocol - initialize handshake is not accepted"); its documented remedy is to set `protocol` explicitly on the server.
- Client-side workaround (per-client, unblocks users today): set `"protocol": "legacy"` for the asdste100 server in the OpenCode config; OpenCode then skips the `server/discover` probe and connects via `initialize`, which the server supports.
- Investigation artifacts: this feature's `evidence/` folder collects the 2026-12-27 issue-#2 investigation - `probe_mcp.py` (direct stdio probe of `server/discover`/`initialize`), `probe_race.py` (negotiation-race simulation), `asdste100-issue.md` (issue #2 body draft), and OpenCode bundle evidence greps `p1.txt`, `p7.txt`, `p8.txt`, `q1.txt`, `q2.txt`, `q3.txt`. Phase 100 (2026-12-27) added `probe_results_2026-12-27.md` - SDK-release survey, direct stdio probe outputs (locked SDK and 2.4.1 overlay), end-to-end auto/legacy client results, startup latency, and the embedded probe-script sources.
- Sibling-repo dependency: the evidence probes (and the issue's repro config) hardcode absolute `--file` paths into `biz.dfch.AsdSte100TechnicalWords` (vocab-ears.jsonl, cpre-glossary-en.jsonl, vocab-rfc2119.jsonl, vocab-google-style-guide.jsonl); re-running the probes or wiring the OpenCode verification config requires that checkout (or parameterized paths). The Phase 100 probes (`probe_results_2026-12-27.md`) do not need the sibling repo - they run the server with built-in vocab/rules defaults.
