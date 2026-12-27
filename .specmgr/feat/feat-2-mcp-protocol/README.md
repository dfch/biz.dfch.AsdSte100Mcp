---
classification: null
created: '2026-12-27T10:47:00.161+01:00'
id: feat-2-mcp-protocol
status: planning
type: feat
updated: '2026-12-27T11:35:21.203+01:00'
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

- [ ] Task 100.100: Check whether a newer `mcp` SDK release adds modern stdio / `server/discover` support (MCP 2026-07-28).
- [ ] Task 100.110: Verify by direct stdio probing whether asdste100-mcp can serve the 2026-07-28 protocol after an SDK upgrade or configuration change.
- [ ] Task 100.120: Confirm whether the failure is purely an OpenCode-side negotiation defect (OpenCode #66577) and pick the remedy: serve the modern protocol (a) or document the client setting (b); record the pick in the Progress `### Decisions Made` section. If (b) is picked (or the probe experiment is abandoned), revert any experimental SDK upgrade or configuration change so the worktree and `uv.lock` are clean before Phase 110.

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

**As of 2026-12-27**: Planning started. Root cause is identified: OpenCode's `auto` negotiation races against a server that cannot serve `server/discover` or the 2026-07-28 revision over stdio, matching upstream OpenCode #66577. A client-side workaround (`protocol: "legacy"`) is known; the server-side remedy (serve the modern protocol vs. document the client setting) is not yet decided. A pre-implementation refine-feature pass adopted all ten findings (see Updates); the plan is ready for Phase 100.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27T11:34:44.467+01:00 - Adopted refine-feature findings

Applied all ten findings of the pre-implementation refine-feature pass (gaps G1-G3, discrepancy D1, improvements I1-I6): ACC-001 and Task 120.100 now require repeated connects and reconnects against the local branch build instead of the published `uvx` package (G1, I3); REQ-001 and ACC-001 version ranges aligned and de-duplicated, covering key-absent and explicit `"auto"` (D1, I4); ACC-001 now names observable evidence - connected status, tools=15 baseline, no handshake error in the log (I2); Task 100.120 records the remedy pick and reverts experimental probe changes when remedy (b) is chosen (G3, I1); added Task 110.120 (conditional release work) and Task 120.120 (close out issue #2) (I5, G2); added the Decisions Made section (I1); noted the sibling-repo evidence dependency under More Information (I6).

#### 2026-12-27T11:02:03.964+01:00 - Investigation artifacts consolidated

Copied the feat-2 investigation artifacts (issue #2, 2026-12-27) from `/tmp/opencode` into this feature's `evidence/` folder and moved the feature document from the dev working tree into the `feat-2-mcp-protocol` worktree, so all feat-2 items now live in this feature.

#### 2026-12-27T09:46:59.906Z - Created

Feature plan created. This document is the source of truth for the feature; GitHub issue dfch/biz.dfch.AsdSte100Mcp#2 is the tracking issue (see Related PRs / Commits).

### Decisions Made

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27T11:34:44.467+01:00 - Adopted all refine-feature findings before implementation

The maintainer adopted all ten findings (G1-G3, D1, I1-I6) of the pre-implementation refine-feature pass; the plan changes are detailed in the Updates entry of the same timestamp. The (a)/(b) remedy pick will be recorded here once Task 100.120 decides it.

### Related PRs / Commits

- [Issue #2](https://github.com/dfch/biz.dfch.AsdSte100Mcp/issues/2): tracking issue for this feature.

### More Information

- Upstream defect: OpenCode issue #66577 ("slow-starting local server fails under default protocol - initialize handshake is not accepted"); its documented remedy is to set `protocol` explicitly on the server.
- Client-side workaround (per-client, unblocks users today): set `"protocol": "legacy"` for the asdste100 server in the OpenCode config; OpenCode then skips the `server/discover` probe and connects via `initialize`, which the server supports.
- Investigation artifacts: this feature's `evidence/` folder collects the 2026-12-27 issue-#2 investigation - `probe_mcp.py` (direct stdio probe of `server/discover`/`initialize`), `probe_race.py` (negotiation-race simulation), `asdste100-issue.md` (issue #2 body draft), and OpenCode bundle evidence greps `p1.txt`, `p7.txt`, `p8.txt`, `q1.txt`, `q2.txt`, `q3.txt`.
- Sibling-repo dependency: the evidence probes (and the issue's repro config) hardcode absolute `--file` paths into `biz.dfch.AsdSte100TechnicalWords` (vocab-ears.jsonl, cpre-glossary-en.jsonl, vocab-rfc2119.jsonl, vocab-google-style-guide.jsonl); re-running the probes or wiring the OpenCode verification config requires that checkout (or parameterized paths).
