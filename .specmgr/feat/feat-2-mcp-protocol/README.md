---
classification: null
created: '2026-12-27T10:47:00.161+01:00'
id: feat-2-mcp-protocol
status: planning
type: feat
updated: '2026-12-27T11:02:03.964+01:00'
version: 1.0.0
---

# Feature: Fix asdste100-mcp Failing under OpenCode's Default (auto) MCP Protocol Negotiation

## Plan

### Overview

Make asdste100-mcp connect reliably under OpenCode's default (`auto`) MCP protocol negotiation, or, if serving the modern protocol over stdio is not feasible, document the required client setting and the reason.

OpenCode (>= v2.4.0) defaults each server's `protocol` setting to `auto`: it probes the server with `server/discover` (the MCP 2026-07-28 revision) before connecting and falls back to the classic `initialize` handshake when the server does not support the probe. asdste100-mcp is a legacy-era stdio server: direct probing shows that `server/discover` returns `-32601 Method not found`, while `initialize` (protocolVersion `2025-11-25`) is accepted. The Python `mcp` SDK (2.4.1) stdio transport implements the `initialize` handshake but not `server/discover`, so the server never serves the 2026-07-28 revision; under `auto` negotiation the probe and the handshake fallback race, and the `initialize` handshake is sent on a connection that has already moved toward 2026-07-28 and is rejected with "connection is serving the 2026-07-28 protocol; the initialize handshake is not accepted". The same failure mode is tracked upstream as OpenCode issue #66577, and it is intermittent: the same server has connected successfully (tools=15) on earlier connects and failed only on a later reconnect.

A client-side workaround exists (setting `"protocol": "legacy"` in the OpenCode server config), but it is per-client and leaves the out-of-the-box experience broken. This feature therefore makes `asdste100-mcp` connect under OpenCode's default settings without requiring users to set `protocol`: either by serving the modern MCP protocol over stdio (SDK upgrade or configuration), or, if that is not feasible, by documenting the required client setting and its rationale in the repository.

### Requirements

- REQ-001: asdste100-mcp must connect to OpenCode >= v2.4.0 with the default `protocol: auto` setting and no explicit `protocol` key, with all tools and resources loaded.
- REQ-002: If serving the MCP 2026-07-28 protocol over stdio is not feasible, the repository must document the required OpenCode `protocol` setting (e.g., `legacy`) and the reason.
- REQ-003: The outcome (fix or documented workaround) must be linked or referenced to OpenCode issue #66577.
- REQ-004: The remedy must not regress existing behavior (stdio and SSE transports, all tools and resources).

### Acceptance Criteria

- [ ] ACC-001: asdste100-mcp connects to OpenCode v2.6.7 (or later) with no `protocol` key set, and its tools and resources load.
- [ ] ACC-002: If serving the modern MCP protocol over stdio is not feasible, the repository documents the required OpenCode `protocol` setting and the reason.
- [ ] ACC-003: The outcome is linked or referenced to OpenCode issue #66577.
- [ ] ACC-004: The remedy causes no regression: the full test suite and linters pass on Python 3.11, 3.12, and 3.13, and stdio/SSE operation is unchanged apart from the protocol fix.

### Scope

#### Included

- Investigation of whether the server can serve the modern MCP 2026-07-28 protocol over stdio (newer `mcp` SDK or configuration).
- If feasible: the change that lets OpenCode's `auto` negotiation succeed (SDK upgrade or configuration).
- If not feasible: repository documentation of the required OpenCode `protocol` setting and the reason.
- Verification: connect asdste100-mcp to OpenCode with no `protocol` key and confirm tools and resources load.
- Linking the outcome to OpenCode issue #66577.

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
- [ ] Task 100.120: Confirm whether the failure is purely an OpenCode-side negotiation defect (OpenCode #66577) and pick the remedy: serve the modern protocol (a) or document the client setting (b).

#### Phase 110: Remedy

- [ ] Task 110.100: Implement the chosen remedy (SDK upgrade or configuration to serve the modern protocol, or repository documentation of the `protocol` requirement).
- [ ] Task 110.110: Record the outcome and the OpenCode #66577 reference in the repository (README/docs).

#### Phase 120: Verification

- [ ] Task 120.100: Connect asdste100-mcp to OpenCode with no `protocol` key and confirm tools and resources load.
- [ ] Task 120.110: Run ruff format/check, pylint (advisory), and the unittest suite on Python 3.11, 3.12, and 3.13 (repo quality gate).

## Progress

### Current Status

**As of 2026-12-27**: Planning started. Root cause is identified: OpenCode's `auto` negotiation races against a server that cannot serve `server/discover` or the 2026-07-28 revision over stdio, matching upstream OpenCode #66577. A client-side workaround (`protocol: "legacy"`) is known; the server-side remedy (serve the modern protocol vs. document the client setting) is not yet decided.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27T11:02:03.964+01:00 - Investigation artifacts consolidated

Copied the feat-2 investigation artifacts (issue #2, 2026-12-27) from `/tmp/opencode` into this feature's `evidence/` folder and moved the feature document from the dev working tree into the `feat-2-mcp-protocol` worktree, so all feat-2 items now live in this feature.

#### 2026-12-27T09:46:59.906Z - Created

Feature plan created. This document is the source of truth for the feature; GitHub issue dfch/biz.dfch.AsdSte100Mcp#2 is the tracking issue (see Related PRs / Commits).

### Related PRs / Commits

- [Issue #2](https://github.com/dfch/biz.dfch.AsdSte100Mcp/issues/2): tracking issue for this feature.

### More Information

- Upstream defect: OpenCode issue #66577 ("slow-starting local server fails under default protocol - initialize handshake is not accepted"); its documented remedy is to set `protocol` explicitly on the server.
- Client-side workaround (per-client, unblocks users today): set `"protocol": "legacy"` for the asdste100 server in the OpenCode config; OpenCode then skips the `server/discover` probe and connects via `initialize`, which the server supports.
- Investigation artifacts: this feature's `evidence/` folder collects the 2026-12-27 issue-#2 investigation - `probe_mcp.py` (direct stdio probe of `server/discover`/`initialize`), `probe_race.py` (negotiation-race simulation), `asdste100-issue.md` (issue #2 body draft), and OpenCode bundle evidence greps `p1.txt`, `p7.txt`, `p8.txt`, `q1.txt`, `q2.txt`, `q3.txt`.
