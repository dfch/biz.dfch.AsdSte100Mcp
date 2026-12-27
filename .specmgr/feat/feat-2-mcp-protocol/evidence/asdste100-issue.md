## Summary

When OpenCode (v2.6.7) connects to `asdste100-mcp` as a local stdio MCP server with its **default** settings, protocol negotiation fails. The server is healthy and works when OpenCode is told to use `protocol: "legacy"`, but fails out of the box.

## Observed error

```
MCP server: asdste100
Status: failed
Configuration: mcp.servers.asdste100
Error: connection is serving the 2026-07-28 protocol; the initialize handshake is not accepted; the server supports 2026-07-28. Set "protocol" for this server to one of those or to "legacy".
```

OpenCode log line:

```
mcp reconnect failed server=asdste100 error="connection is serving the 2026-07-28 protocol; the initialize handshake is not accepted; the server supports 2026-07-28. Set \"protocol\" for this server to one of those or to \"legacy\"."
```

## Reproduction

OpenCode config (top-level `mcp` layout; OpenCode reports it as `mcp.servers.asdste100`), no `protocol` key set:

```jsonc
"asdste100": {
  "type": "local",
  "enabled": true,
  "command": ["uvx", "--from", "biz-dfch-asdste100mcp>=2.0.0", "asdste100-mcp",
              "--file", ".../vocab-ears.jsonl", "--file", ".../cpre-glossary-en.jsonl",
              "--file", ".../vocab-rfc2119.jsonl", "--file", ".../vocab-google-style-guide.jsonl"]
}
```

`uvx` resolves to `biz-dfch-asdste100mcp` **3.0.0** on Python `mcp` SDK **2.4.1**, stdio transport.

## Root cause

OpenCode >= v2.4.0 defaults each server's `protocol` to **`auto`**: it probes the server with `server/discover` (the MCP 2026-07-28 revision) before connecting, and is meant to fall back to the classic `initialize` handshake when the server does not support it.

`asdste100-mcp` is a **legacy-era** stdio server. Direct stdio probing shows:

| Request | Response |
|---|---|
| `server/discover` | `-32601 Method not found` (not implemented) |
| `initialize` (protocolVersion `2025-11-25`) | **Accepted**, returns `protocolVersion: 2025-11-25` |

The Python `mcp` SDK 2.4.1 **stdio** transport implements the `initialize` handshake but not `server/discover`. So the server never serves the 2026-07-28 revision, yet OpenCode's `auto` negotiation ends up sending the `initialize` handshake on a connection it has already moved toward 2026-07-28, and the handshake is rejected.

This matches OpenCode issue **#66577** ("slow-starting local server fails under default protocol — `initialize handshake is not accepted`"), whose documented remedy is to set `protocol` explicitly. The failure is a negotiation race: the same server connected successfully (`tools=15`) on earlier connects and failed only on a later reconnect.

## Immediate workaround (client-side)

Setting `"protocol": "legacy"` on the server in the OpenCode config makes OpenCode skip the probe and connect via `initialize`, which the server supports. This unblocks users today but is a per-client workaround.

## Goal

Make `asdste100-mcp` connect reliably under OpenCode's **default** (`auto`) settings, without requiring users to set `protocol`.

## Investigation directions for the assignee

1. Determine whether the server can serve the modern MCP 2026-07-28 protocol over stdio (e.g., via an `mcp` SDK upgrade or configuration) so OpenCode's `auto` probe succeeds. Check whether a newer `mcp` SDK adds modern stdio / `server/discover` support.
2. If the SDK cannot serve modern over stdio, confirm this is purely an OpenCode-side negotiation defect (#66577) and decide whether the repo should document the `protocol: legacy` requirement or take another action.
3. Verify the fix by connecting `asdste100-mcp` to OpenCode with no `protocol` key and confirming the tools/resources load.

## Acceptance criteria

- [ ] `asdste100-mcp` connects to OpenCode v2.6.7 (or later) with **no** `protocol` key set, and its tools/resources load; **or**
- [ ] the repo documents the required OpenCode `protocol` setting and the reason, if serving modern over stdio is not feasible.
- [ ] The outcome is linked/referenced to OpenCode #66577.
