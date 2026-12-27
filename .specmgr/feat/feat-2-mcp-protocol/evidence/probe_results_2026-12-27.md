# Phase 100 probe results — MCP 2026-07-28 stdio capability investigation

Date: 2026-12-27 (worktree `feat-2-mcp-protocol` @ f9a54c5, branch `feat-2-mcp-protocol`).
Purpose: Tasks 100.100–100.120 of `feat-2-mcp-protocol` — whether asdste100-mcp can serve the
MCP 2026-07-28 protocol over stdio, and whether the issue-#2 failure is an OpenCode-side defect.

All probes ran against the **unmodified worktree server** (`uv run --frozen asdste100-mcp`, no
`--file` flags — built-in vocab/rules defaults), plus one ephemeral `uv run --frozen --with
mcp==2.4.1` overlay run. No committed file was modified; `pyproject.toml`/`uv.lock` untouched.

## 1. SDK release survey (Task 100.100)

- `uv.lock` pins **mcp 2.0.0** (`uv.lock:784-785`); `pyproject.toml:57` declares `mcp>=2.0.0`.
  The issue-#2 report's "SDK 2.4.1" came from `uvx` resolving the PyPI latest, not from this lock.
- PyPI JSON API (`https://pypi.org/pypi/mcp/json`, queried 2026-12-27): **latest release is 2.4.1**;
  no newer release exists. The 2.x line is: 2.0.0, 2.0.1, 2.1.0, 2.2.0, 2.3.0, 2.4.0, 2.4.1.
- Each 2.x release (2.0.0 through 2.4.1) was installed into a scratch venv and grepped: **all of them
  contain** the `server/discover` handler in `server/lowlevel/server.py` and the dual-era loop
  `serve_dual_era_loop` in `server/runner.py`. The modern-stdio support the plan expected an upgrade
  to provide is therefore present across the repo's entire allowed version range — no upgrade adds it.

### Source references (mcp 2.4.1; 2.0.0 equivalents verified where noted)

| Location (2.4.1) | What it shows |
|---|---|
| `server/lowlevel/server.py:517` | `("server/discover", types.RequestParams, self._handle_discover)` registered among spec request handlers. |
| `server/lowlevel/server.py:757-775` | Default `_handle_discover` returns `DiscoverResult(supported_versions=list(MODERN_PROTOCOL_VERSIONS), capabilities=..., instructions=...)`. |
| `server/runner.py:603-647` | `serve_dual_era_loop`: the client's **first request decides the connection's era**, once. |
| `server/runner.py:628-631` | `opens_modern = opening.method != "initialize" and _has_modern_envelope(opening.params)` — only a request carrying the 2026-07-28 `_meta` envelope opens a modern connection (2.0.0: same structure at `:628-631`). |
| `server/runner.py:501-514` | `_has_modern_envelope`: `params._meta` must contain `io.modelcontextprotocol/protocolVersion` (2.0.0: `:504-517`). |
| `server/runner.py:184-191` | A method that is not valid at the connection's protocol version raises `METHOD_NOT_FOUND` (-32601). |
| `server/mcpserver/server.py:1155` (2.0.0: `:1018`) | `MCPServer.run_stdio_async` → `stdio_server()` + lowlevel `Server.run` → dual-era loop. The repo's CLI calls `mcp.run(transport="stdio")` (`cli.py:211`), so **stdio gets both eras**. |
| `mcp_types/methods.py:122` | `("server/discover", "2026-07-28"): v2026.DiscoverRequest` — `server/discover` is reachable **only for 2026-07-28 peers**; a bare (unenveloped) probe runs on a legacy connection and gets -32601 by design. |
| `mcp_types/version.py:33-44` | `HANDSHAKE_PROTOCOL_VERSIONS` = 2024-11-05, 2025-03-26, 2025-06-18, 2025-11-25; `MODERN_PROTOCOL_VERSIONS` = `("2026-07-28",)`. |
| `mcp_types/_types.py:60,66,69` | Envelope keys: `io.modelcontextprotocol/protocolVersion`, `.../clientInfo`, `.../clientCapabilities`. |
| `client/session.py:835-865` | `ClientSession.send_discover` stamps the full envelope (version + clientInfo + clientCapabilities) on the probe. |
| `client/_probe.py:1-27,53+` | `negotiate_auto` — the SDK's own auto-negotiation. Its docstring documents exactly the OpenCode #66577 race: "a probe that timed out client-side but succeeded on a slow-starting server locked the connection modern before the pipelined `initialize` arrived. That code is itself positive modern evidence ... so it triggers one re-probe at a mutual version instead of failing the connect." |

### Why the original probe saw -32601

`evidence/probe_mcp.py` sent `server/discover` with empty params — **no `_meta` envelope**. Per the
era router that opens a *legacy* connection, and per `mcp_types/methods.py:122` `server/discover` is
not valid at legacy versions, so the server answers -32601. The plan's Design Notes premise ("SDK
2.4.1 stdio transport implements `initialize` but **not** `server/discover`") is therefore refuted:
the handler exists and serves 2026-07-28; it is simply version-gated to enveloped (modern) peers.

## 2. Direct stdio probes (Task 100.110)

Probe script: `probe_raw.py` (full source in section 5). Each scenario spawns a fresh server process
and exchanges newline-delimited JSON-RPC over stdin/stdout. The "full envelope" is exactly what the
SDK client stamps: `_meta = {"io.modelcontextprotocol/protocolVersion": "2026-07-28",
"io.modelcontextprotocol/clientInfo": {...}, "io.modelcontextprotocol/clientCapabilities": {}}`.

Envelope contract note: era routing keys off the version key alone (a half-built envelope still routes
modern), but `DiscoverRequest` validation requires the full key set — a first probe run with only the
version key got `-32602 'params._meta is missing the required envelope key(s):
io.modelcontextprotocol/clientCapabilities'` while still locking the connection modern (scenario B2
below then reproduced the -32022).

### Run 1 — worktree server, locked SDK 2.0.0 (`uv run --frozen asdste100-mcp`)

```text
=== Scenario A (bare server/discover + initialize) ===
  [A1 bare server/discover {}] -> ERROR -32601 'Method not found' data="server/discover"
  [A2 initialize 2025-11-25] -> RESULT {"protocolVersion": "2025-11-25", "serverInfo": {"name": "asdste100-mcp", "version": ""}, "instructions": "Search ASD-STE100 Issue 9 vocabulary and rules entries.", "capabilities": ["experimental", "prompts", "resources", "tools"]}

=== Scenario B (enveloped server/discover + initialize) ===
  [B1 enveloped server/discover] -> RESULT {"supportedVersions": ["2026-07-28"], "instructions": "Search ASD-STE100 Issue 9 vocabulary and rules entries.", "capabilities": ["prompts", "resources", "tools"]}
  [B2 initialize 2025-11-25 (same conn)] -> ERROR -32022 'connection is serving the 2026-07-28 protocol; the initialize handshake is not accepted' data={"supported": ["2026-07-28"], "requested": "2025-11-25"}

=== Scenario C (enveloped server/discover only) ===
  [C1 enveloped server/discover] -> RESULT {"supportedVersions": ["2026-07-28"], "instructions": "Search ASD-STE100 Issue 9 vocabulary and rules entries.", "capabilities": ["prompts", "resources", "tools"]}

=== Scenario D (modern discover + tools/list) ===
  [D1 enveloped server/discover] -> RESULT {"supportedVersions": ["2026-07-28"], "instructions": "Search ASD-STE100 Issue 9 vocabulary and rules entries.", "capabilities": ["prompts", "resources", "tools"]}
  [D2 tools/list (modern era)] -> RESULT tools=15 names=['rules_by_category', 'rules_by_section', 'rules_examples', 'rules_find', 'rules_match', 'rules_overview', 'rules_search', 'rules_toc', 'word_count', 'word_find', 'word_find_many', 'word_fuzzy', 'word_list', 'word_match', 'word_synonym']

total elapsed: 4.1s
```

Readings:

- **A1** reproduces the issue-#2 evidence exactly (bare probe → -32601).
- **A2** legacy path intact (`initialize` 2025-11-25 accepted).
- **B1/C1** the server **answers `server/discover`** with `supportedVersions: ["2026-07-28"]` — it
  serves the modern revision over stdio, on the *locked* SDK, unmodified.
- **B2** `initialize` after a modern probe on the same connection → **the exact -32022 error OpenCode
  reported in issue #2** ("connection is serving the 2026-07-28 protocol; the initialize handshake is
  not accepted"), with `data.supported = ["2026-07-28"]`. This is the spec-correct refusal of a
  handshake-era claim on a modern-locked connection (runner docstring: "A later claim from the other
  era is refused"), and it is what OpenCode turned into a fatal connect error instead of adopting
  2026-07-28 (#66577). It also proves OpenCode's own probe stamps the envelope (only an enveloped
  first request locks a connection modern).
- **D2** the modern era is fully operational: all 15 tools listed.

### Run 2 — same probes under the 2.4.1 overlay (`uv run --frozen --with mcp==2.4.1 asdste100-mcp`)

Identical results in all four scenarios (B1/C1/D1 `supportedVersions: ["2026-07-28"]`; B2 -32022;
D2 tools=15; total elapsed 4.9s). Only cosmetic difference: the A2 `initialize` response under 2.4.1
no longer lists the `experimental` capability. The repo's code imports and runs unchanged under 2.4.1.
The overlay is ephemeral: `git status --porcelain` after the run was empty (`pyproject.toml`/`uv.lock`
untouched).

### End-to-end: SDK auto-mode clients vs the unmodified server

`probe_client_e2e.py` (SDK 2.4.1, python 3.14) — high-level `Client(StdioServerParameters(...))`,
`mode="auto"` (the default) and `mode="legacy"`:

```text
client SDK: mcp 2.4.1 (python 3.14.11)
mode='auto': CONNECT OK in 1.08s | protocol_version=2026-07-28 | tools=15 | resources=2
mode='auto': CONNECT OK in 1.03s | protocol_version=2026-07-28 | tools=15 | resources=2
mode='legacy': CONNECT OK in 1.03s | protocol_version=2025-11-25 | tools=15 | resources=2
```

`probe_client_e2e_200.py` (locked SDK 2.0.0, python 3.13) — low-level `stdio_client` +
`ClientSession` + the SDK's own `negotiate_auto` (what 2.0.0's `Client(mode="auto")` calls at
`client/client.py:460`):

```text
client SDK: mcp 2.0.0 (python 3.13.13)
mode='auto' (negotiate_auto): CONNECT OK | protocol_version=2026-07-28 | tools=15 | resources=2
```

A correctly behaving auto-negotiation client connects repeatedly to the **unmodified** server and
negotiates **2026-07-28**. (2.0.0's `Client` does not accept `StdioServerParameters` — added in a
later 2.x — hence the low-level wiring for the 2.0.0 client.)

### Startup latency (the #66577 "slow-starting server" trigger)

`probe_latency.py` — time from process spawn to first JSON-RPC response (`initialize`), 3 fresh
processes:

```text
run 1: time-to-first-response = 1.02s
run 2: time-to-first-response = 1.03s
run 3: time-to-first-response = 1.02s
```

The server is not slow-starting (~1.0 s including `uv run` overhead), so the latency trigger named in
#66577's title may not even apply here; whether OpenCode's auto negotiation succeeds against a fast
modern server is the Phase 120 OpenCode verification question.

## 3. Conclusions (Task 100.120)

1. **No SDK upgrade is needed or possible-by-necessity**: 2.4.1 is the PyPI latest, and the modern
   stdio stack (discover handler, dual-era loop, 2026-07-28 gating) ships in the locked 2.0.0 and in
   every 2.x release.
2. **asdste100-mcp can serve the 2026-07-28 protocol over stdio today** — verified by direct probe on
   the unmodified server (B1/C1/D1/D2) and end-to-end by SDK auto clients at `protocol_version=
   2026-07-28` (both SDK 2.0.0 and 2.4.1).
3. **The issue-#2 failure is an OpenCode-side negotiation defect (#66577)**: the server's answers are
   spec-correct throughout; the -32022 refusal of `initialize` on a modern-locked connection is the
   designed behavior, and OpenCode fails the connect instead of adopting the named modern version,
   while the SDK's own `negotiate_auto` recovers from exactly this race by re-probing.
4. **Remedy pick per the plan's rule**: the SDK *can* serve 2026-07-28 over stdio (verified) →
   **(a) serve the modern protocol**. Because the capability already ships in the locked SDK, Phase
   110's (a) work is verification + documentation (incl. the #66577 reference and the
   `protocol: "legacy"` fallback per REQ-003), not an SDK upgrade. No experimental changes were made;
   worktree and `uv.lock` are pristine.
5. **Caveat for Phase 110/120**: if OpenCode's mishandling of -32022 is unconditional (not merely
   latency-triggered), then any spec-compliant modern-capable server trips it and REQ-001 ultimately
   depends on the upstream OpenCode fix (explicitly out of scope). Phase 120's OpenCode verification
   will settle whether the server-side state is sufficient.

## 4. Reproduction

```bash
cd /home/user/src/biz.dfch.AsdSte100Mcp.tree/feat-2-mcp-protocol
# raw stdio probes (locked SDK):
python3 /path/to/probe_raw.py uv run --frozen asdste100-mcp
# raw stdio probes (2.4.1 overlay, ephemeral):
python3 /path/to/probe_raw.py uv run --frozen --with mcp==2.4.1 asdste100-mcp
# end-to-end auto/legacy client (SDK 2.4.1 venv):
/path/to/mcp241-venv/bin/python /path/to/probe_client_e2e.py
# end-to-end auto client with the locked SDK 2.0.0:
.venv/bin/python /path/to/probe_client_e2e_200.py
# startup latency:
.venv/bin/python /path/to/probe_latency.py
```

The probe scripts were developed under `/tmp/opencode/mcp-probe/` (scratch, not committed); their
full sources follow in section 5 so the evidence is self-contained.

## 5. Probe script sources

### probe_raw.py

```python
"""Direct stdio probe of asdste100-mcp: legacy vs modern (enveloped) server/discover.

Scenarios (each on a fresh server process):
  A: bare `server/discover` {} -> then `initialize` 2025-11-25   (reproduces issue #2 evidence)
  B: enveloped `server/discover` -> then `initialize`            (reproduces OpenCode auto race)
  C: enveloped `server/discover` only                            (modern serve check)
  D: enveloped `server/discover` -> `tools/list`                 (modern-era serve check)

Usage: probe_raw.py <server-cmd-args...>   e.g. probe_raw.py uv run --frozen asdste100-mcp
"""

import json
import queue
import subprocess
import sys
import threading
import time

ENVELOPE_KEY = "io.modelcontextprotocol/protocolVersion"
CLIENT_INFO_KEY = "io.modelcontextprotocol/clientInfo"
CLIENT_CAPS_KEY = "io.modelcontextprotocol/clientCapabilities"
MODERN = "2026-07-28"
LEGACY = "2025-11-25"


def full_meta() -> dict:
    """The exact _meta envelope the SDK client stamps on a modern probe (session.send_discover)."""
    return {
        ENVELOPE_KEY: MODERN,
        CLIENT_INFO_KEY: {"name": "probe", "version": "1.0"},
        CLIENT_CAPS_KEY: {},
    }


def start_server(cmd: list[str]) -> subprocess.Popen:
    return subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
        cwd="/home/user/src/biz.dfch.AsdSte100Mcp.tree/feat-2-mcp-protocol",
    )


class Stdio:
    def __init__(self, proc: subprocess.Popen) -> None:
        self.proc = proc
        self.q: queue.Queue[str] = queue.Queue()
        t = threading.Thread(target=self._pump, daemon=True)
        t.start()

    def _pump(self) -> None:
        assert self.proc.stdout is not None
        for line in self.proc.stdout:
            line = line.strip()
            if line:
                self.q.put(line)

    def send(self, obj: dict) -> None:
        assert self.proc.stdin is not None
        self.proc.stdin.write(json.dumps(obj) + "\n")
        self.proc.stdin.flush()

    def await_id(self, rid: int, timeout: float) -> dict | None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            try:
                line = self.q.get(timeout=max(0.1, deadline - time.monotonic()))
            except queue.Empty:
                return None
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                print(f"  [non-json line] {line[:200]}")
                continue
            if msg.get("id") == rid:
                return msg
            print(f"  [async message] {line[:300]}")
        return None


def rpc(rid: int, method: str, params: dict) -> dict:
    return {"jsonrpc": "2.0", "id": rid, "method": method, "params": params}


def summarize(msg: dict | None) -> str:
    if msg is None:
        return "NO RESPONSE (timeout)"
    if "error" in msg:
        e = msg["error"]
        data = json.dumps(e.get("data"))[:200] if e.get("data") is not None else ""
        return f"ERROR {e.get('code')} {e.get('message')!r} data={data}"
    r = msg.get("result", {})
    if "tools" in r:
        return f"RESULT tools={len(r['tools'])} names={[t.get('name') for t in r['tools']]}"
    keep = {k: r[k] for k in ("protocolVersion", "supportedVersions", "serverInfo", "instructions") if k in r}
    if "capabilities" in r:
        keep["capabilities"] = sorted((r["capabilities"] or {}).keys())
    return f"RESULT {json.dumps(keep)[:600]}"


def scenario(name: str, cmd: list[str], steps: list[tuple[str, dict, float]]) -> None:
    print(f"\n=== Scenario {name} ===")
    proc = start_server(cmd)
    s = Stdio(proc)
    try:
        for rid, (label, req, timeout) in enumerate(steps, start=1):
            s.send(rpc(rid, req["method"], req.get("params", {})))
            msg = s.await_id(rid, timeout)
            print(f"  [{label}] -> {summarize(msg)}")
            if msg is None:
                break
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        err = proc.stderr.read() if proc.stderr else ""
        if err.strip():
            print("  --- stderr tail ---")
            print("  " + err[-1200:].replace("\n", "\n  "))


def main() -> None:
    cmd = sys.argv[1:]
    print(f"server command: {cmd}")
    t0 = time.time()

    # A: bare discover (no envelope) then initialize — the original issue-#2 probe shape
    scenario(
        "A (bare server/discover + initialize)",
        cmd,
        [
            ("A1 bare server/discover {}", rpc(1, "server/discover", {}), 60),
            (
                "A2 initialize 2025-11-25",
                rpc(
                    2,
                    "initialize",
                    {"protocolVersion": LEGACY, "capabilities": {}, "clientInfo": {"name": "probe", "version": "1.0"}},
                ),
                30,
            ),
        ],
    )

    # B: full-envelope discover then initialize on the same connection — OpenCode auto race shape
    scenario(
        "B (enveloped server/discover + initialize)",
        cmd,
        [
            ("B1 enveloped server/discover", rpc(1, "server/discover", {"_meta": full_meta()}), 60),
            (
                "B2 initialize 2025-11-25 (same conn)",
                rpc(
                    2,
                    "initialize",
                    {"protocolVersion": LEGACY, "capabilities": {}, "clientInfo": {"name": "probe", "version": "1.0"}},
                ),
                30,
            ),
        ],
    )

    # C: enveloped discover only — can the server serve 2026-07-28 over stdio?
    scenario(
        "C (enveloped server/discover only)",
        cmd,
        [
            ("C1 enveloped server/discover", rpc(1, "server/discover", {"_meta": full_meta()}), 60),
        ],
    )

    # D: modern discover then tools/list on the modern connection — serve check
    scenario(
        "D (modern discover + tools/list)",
        cmd,
        [
            ("D1 enveloped server/discover", rpc(1, "server/discover", {"_meta": full_meta()}), 60),
            ("D2 tools/list (modern era)", rpc(2, "tools/list", {"_meta": full_meta()}), 30),
        ],
    )

    print(f"\ntotal elapsed: {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
```

### probe_client_e2e.py (SDK 2.4.1 high-level Client)

```python
"""End-to-end: SDK Client (mode=auto / legacy) -> worktree asdste100-mcp over stdio."""

import asyncio
import time

import importlib.metadata as md
from mcp import Client
from mcp.client.stdio import StdioServerParameters

WORKTREE = "/home/user/src/biz.dfch.AsdSte100Mcp.tree/feat-2-mcp-protocol"


async def run(mode: str) -> None:
    params = StdioServerParameters(command="uv", args=["run", "--frozen", "asdste100-mcp"], cwd=WORKTREE)
    t0 = time.monotonic()
    async with Client(params, mode=mode) as client:
        t1 = time.monotonic()
        tools = await client.list_tools()
        resources = await client.list_resources()
        n_tools = len(getattr(tools, "tools", tools) or [])
        n_res = len(getattr(resources, "resources", resources) or [])
        print(
            f"mode={mode!r}: CONNECT OK in {t1 - t0:.2f}s | "
            f"protocol_version={client.protocol_version} | tools={n_tools} | resources={n_res}"
        )


async def main() -> None:
    print(
        f"client SDK: mcp {md.version('mcp')} (python {asyncio.get_event_loop().__class__.__module__ and __import__('sys').version.split()[0]})"
    )
    for mode in ("auto", "auto", "legacy"):
        await run(mode)


if __name__ == "__main__":
    asyncio.run(main())
```

### probe_client_e2e_200.py (locked SDK 2.0.0, low-level + negotiate_auto)

```python
"""End-to-end with the LOCKED SDK 2.0.0 client: low-level stdio_client + negotiate_auto.

Mirrors what mcp 2.0.0's high-level Client(mode='auto') does (client/client.py:460 calls
mcp.client._probe.negotiate_auto). 2.0.0 StdioServerParameters has no cwd field, so the
worktree is selected via `uv --directory`.
"""

import asyncio
import importlib.metadata as md
import sys

from mcp.client._probe import negotiate_auto
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

WORKTREE = "/home/user/src/biz.dfch.AsdSte100Mcp.tree/feat-2-mcp-protocol"


async def main() -> None:
    print(f"client SDK: mcp {md.version('mcp')} (python {sys.version.split()[0]})")
    params = StdioServerParameters(command="uv", args=["--directory", WORKTREE, "run", "--frozen", "asdste100-mcp"])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await negotiate_auto(session)  # the SDK's own auto-negotiation policy
            pv = getattr(session, "protocol_version", None) or getattr(session, "_negotiated_version", None)
            tools = await session.list_tools()
            resources = await session.list_resources()
            print(
                f"mode='auto' (negotiate_auto): CONNECT OK | protocol_version={pv} | "
                f"tools={len(tools.tools)} | resources={len(resources.resources)}"
            )


if __name__ == "__main__":
    asyncio.run(main())
```

### probe_latency.py

```python
"""Startup latency: time from server process spawn to first JSON-RPC response (initialize)."""

import json
import subprocess
import time

WORKTREE = "/home/user/src/biz.dfch.AsdSte100Mcp.tree/feat-2-mcp-protocol"
INIT = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2025-11-25",
        "capabilities": {},
        "clientInfo": {"name": "probe", "version": "1.0"},
    },
}


def one(cmd: list[str]) -> float:
    t0 = time.monotonic()
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        bufsize=1,
        cwd=WORKTREE,
    )
    try:
        proc.stdin.write(json.dumps(INIT) + "\n")
        proc.stdin.flush()
        line = proc.stdout.readline()
        t1 = time.monotonic()
        json.loads(line)  # sanity: valid JSON-RPC line
        return t1 - t0
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


def main() -> None:
    cmd = ["uv", "run", "--frozen", "asdste100-mcp"]
    print(f"cmd: {cmd}")
    for i in range(3):
        print(f"  run {i + 1}: time-to-first-response = {one(cmd):.2f}s")


if __name__ == "__main__":
    main()
```
