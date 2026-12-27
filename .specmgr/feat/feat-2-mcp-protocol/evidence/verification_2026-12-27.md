# Phase 120 Verification — real-OpenCode verification of the feat-2 remedy (2026-12-27)

Evidence for Phase 120 (Tasks 120.100/120.110/120.120) of
`feat-2-mcp-protocol`. Companion to `probe_results_2026-12-27.md` (Phase 100,
server-side stdio probes); that file is unmodified. This file records: the
real-OpenCode verification of the local branch build (Task 120.100), the
multi-version quality-gate matrix (Task 120.110), the upstream-fix release
status, and the acceptance-criteria verdict inputs (Task 120.120).

## 1. Environment

| Item | Value |
|---|---|
| OpenCode | v2.6.7, `channel=latest`, `/home/user/.bun/bin/opencode` -> `@opencode/cli` (bun-compiled) |
| Server under test | Local branch build: worktree `feat-2-mcp-protocol` @ `c361d0f`, `.venv/bin/asdste100-mcp` (editable install -> `src/biz/dfch/asdste100mcp/`, i.e. the branch code; NOT the published `uvx` package) |
| Server runtime | Python 3.13.13 (worktree `.python-version`), `mcp` SDK **2.0.0** (locked), built-in vocab/rules defaults (no `--file` needed; tools=15 baseline confirmed in Phase 100) |
| Isolation | `OPENCODE_CONFIG_DIR=/tmp/opencode/feat2-verify/config{,B,C,W}` + `XDG_DATA_HOME`/`XDG_CACHE_HOME`/`XDG_STATE_HOME` under `/tmp/opencode/feat2-verify/`; headless surfaces only (`opencode run --standalone`/`--server`, `opencode serve` + `opencode api`, `opencode reload`, `opencode debug config --standalone`) |
| Live-environment safety | The user's live OpenCode config (`/home/user/docker/opencode/.config/opencode/config.json`), live background service (port 49374, PID 1941144), and live `uvx`-based asdste100 server processes were **not touched** (read-only inspection of the config format only). All killed processes in this phase were PIDs spawned by this phase's isolated runs, with PPID verified before each kill. |
| Model note | Each `opencode run "ping"` session used the environment's default model (cost 0; ~5k input tokens/run). MCP connection and tool/resource loading are independent of the model; the model reply ("pong") only proves the session completed end-to-end. |

`opencode debug config --standalone` confirmed the isolated config was the
sole config document source for every run (no live-config contamination).

## 2. Upstream-fix release status (Task 120.100, item 3)

```
$ gh api repos/anomalyco/opencode/pulls/70483 --jq '{state, merged, merged_at, merge_commit_sha, title}'
{"merge_commit_sha":"5dc83574deeb49785a4afafb1b350a268b852b58","merged":true,
 "merged_at":"2026-12-27T10:32:28Z","state":"closed",
 "title":"fix(core): retry stdio protocol negotiation"}

$ gh api repos/anomalyco/opencode/releases --jq '.[0:8] | .[] | {tag_name, published_at}'
{"published_at":"2026-12-26T12:11:03Z","tag_name":"cli-rs-v0.1.0-preview.10"}
{"published_at":"2026-12-23T17:54:15Z","tag_name":"cli-rs-v0.1.0-preview.9"}
{"published_at":"2026-12-22T10:06:34Z","tag_name":"v2.6.7"}
{"published_at":"2026-12-22T13:31:20Z","tag_name":"cli-rs-v0.1.0-preview.8"}
{"published_at":"2026-12-21T22:27:34Z","tag_name":"cli-rs-v0.1.0-preview.7"}
{"published_at":"2026-12-20T07:28:46Z","tag_name":"v2.6.6"}
{"published_at":"2026-12-19T21:22:27Z","tag_name":"v2.6.5"}
{"published_at":"2026-12-18T11:30:33Z","tag_name":"v2.6.4"}
```

**Verdict: PR #70483 (merged 2026-12-27T10:32:28Z) is NOT in any confirmed
OpenCode release.** The latest stable release, v2.6.7, was published
2026-12-22T10:06:34Z — five days *before* the merge — and no release exists
after the merge (`cli-rs-v0.1.0-preview.*` is a separate product line). The
installed binary under test is v2.6.7, i.e. **pre-fix**. ACC-001's "current
OpenCode release" therefore means the pre-fix release; see §6.

## 3. Config variants and client schema facts

Variant A — no `protocol` key (the issue-#2 repro shape, local-build command):

```json
{
  "mcp": {
    "asdste100": {
      "type": "local",
      "enabled": true,
      "command": ["/home/user/src/biz.dfch.AsdSte100Mcp.tree/feat-2-mcp-protocol/.venv/bin/asdste100-mcp"]
    }
  }
}
```

Variant B — identical plus `"protocol": "auto"` (explicit).
Variant C — identical plus `"protocol": "legacy"` (the README workaround).
Variant W — Variant A's command wrapped in a transparent stdio proxy for wire
capture (diagnostic only; §5.4).

Schema facts extracted from the v2.6.7 binary (the `Mcp.Protocol` schema):

- Enum: `["legacy", "auto", "2026-07-28"]`.
- `"auto"` (default): "probes for the 2026-07-28 revision and falls back to
  legacy when the server does not support it"; `"legacy"`: "opens with the
  initialize handshake and speaks protocol revisions up to 2025-11-25";
  `"2026-07-28"`: requires that revision.
- "an unset `protocol` becomes `auto`" — variant A and variant B exercise the
  same negotiation path by definition; both were run empirically anyway.
- Invalid values are silently dropped at config-parse time (verified with a
  `protocol: "bogus-value-xyz"` scratch config: parsed without error, key
  absent) — so `debug config` output cannot distinguish "auto accepted" from
  "auto normalized away"; the connection runs are the behavioral evidence.

## 4. Results — repeated connects and reconnects (Task 120.100)

Observables per connect: `mcp.list` status, the log line
`message="mcp connected" server=asdste100 tools=15 ... connectionID=...`,
`mcp.resource.catalog` (resources), and a grep sweep for
`initialize handshake is not accepted` / `mcp connect failed` /
`mcp reconnect failed` / `mcp transport error` / `UnsupportedProtocolVersion`
/ `-32022`.

### 4.1 Variant A (no `protocol` key) — 13 connects, all green

Fresh-process connects (`opencode run --standalone --print-logs --log-level
debug "ping"`; each is a brand-new OpenCode server process and a brand-new
MCP connection):

| # | Log timestamp (UTC) | connectionID | tools | error lines | session |
|---|---|---|---|---|---|
| 0 | 12:24:07 | a7222d88-79f2-44a1-a5a6-5c67fa322786 | 15 | 0 | pong |
| 1 | 12:34:01 | 5d4837a4-cfd3-4f65-9a02-f5d8fde4e27e | 15 | 0 | pong |
| 2 | 12:34:08 | 820f2ada-34cd-4153-9603-7def0517bbfe | 15 | 0 | pong |
| 3 | 12:34:13 | a162542f-9ed8-4a07-8923-a874bf321da8 | 15 | 0 | pong |
| 4 | 12:34:18 | fc199461-1e7c-4655-b979-e82f0349f6b3 | 15 | 0 | pong |
| 5 | 12:34:23 | f1d269f0-c508-434b-a746-cfaf3801d06c | 15 | 0 | pong |
| 6 | 12:32:53 (trace level) | c88cf1e4-c499-4a76-b85a-6507e5ad56d3 | 15 | 0 | pong |

Persistent-serve connects (isolated `opencode serve`, port 45677; one session
created via `opencode run --server`, then four `opencode reload` reconnect
cycles — reload is v2.6.7's in-process reconnect trigger: it restarts the MCP
client, producing a fresh spawn and a fresh negotiation):

| # | Trigger | connectionID | tools | mcp.list | resources |
|---|---|---|---|---|---|
| 7 | initial session (12:26:50) | f4d06e1a-17bf-4427-a042-9ef0a413a579 | 15 | connected | 2 + 1 template |
| 8 | reload (12:32:04) | 72d2168c-1d56-4661-8ab7-32b3fce09eaa | 15 | connected | 2 + 1 template |
| 9 | reload cycle #1 | f52f1b3f-1af1-4a30-aedb-5ad6602dd9a4 | 15 | connected | 2 + 1 template |
| 10 | reload cycle #2 | ef8a3b64-17ce-43e3-8159-4b0259120740 | 15 | connected | 2 + 1 template |
| 11 | reload cycle #3 | 124abd6a-5255-46fc-b819-daa8667f73d6 | 15 | connected | 2 + 1 template |
| 12 | reload cycle #4 | 9ab92c48-c710-4c97-b330-865a0261ed66 | 15 | connected | 2 + 1 template |

Resource catalog (identical after every check): resources
`asdste100://rules/toc` (rules_toc), `asdste100://version` (version);
resource template `asdste100://rules/rule/{id_}` (rules_find).

**Kill test (process-death behavior, recorded for the issue-#2 narrative):**
the serve's python child (PID 3025049, PPID 3023749 verified before kill) was
killed at 12:30:15. OpenCode logged `mcp transport error ... "MCP server
process exited"` + `mcp connection dropped`, and `mcp.list` moved to
`failed` ("Connection closed: MCP server process exited"). No auto-respawn or
auto-reconnect occurred within the ~75 s observation window (30 s wait, a
config-file rewrite, and a new session — none reconnected); `opencode reload`
then recovered the connection immediately (connect #8 above). Interpretation:
v2.6.7 does not auto-reconnect a dead local MCP server; reconnects are
reload/restart-driven. The failure was handled cleanly (no crash, no
handshake error) and recovery is one reload away.

### 4.2 Variant B (explicit `"protocol": "auto"`) — 8 connects, all green

| # | Type | connectionID | tools | error lines |
|---|---|---|---|---|
| 1 | fresh 12:37:04 | ec1e60c7-9c65-4b3d-8710-0f7568a56363 | 15 | 0 |
| 2 | fresh 12:37:11 | 20e474b8-ea18-4923-a1bb-84e64ba0c3d3 | 15 | 0 |
| 3 | fresh 12:37:21 | d6bb5a86-f473-4f16-b933-31c7be42008f | 15 | 0 |
| 4 | fresh 12:37:28 | 4a358d46-e76e-4093-a712-40a86d09cea3 | 15 | 0 |
| 5 | fresh 12:37:36 | 47edfac4-0c29-4151-afc0-3da5f744d4d3 | 15 | 0 |
| 6 | serve session 12:38:02 | 1929312f-c54f-4d84-a375-3ca91ad2b300 | 15 | 0 |
| 7 | reload reconnect #1 | ecc299ca-a36a-47a7-b3b1-815d632bde4b | 15 | 0 |
| 8 | reload reconnect #2 | 26ff1b94-4c55-4d2d-95d2-84e950d62da1 | 15 | 0 |

All eight: `mcp.list` connected, resource catalog 2 resources + 1 template,
zero negotiation-error lines, sessions completed ("pong").

### 4.3 Variant C (`"protocol": "legacy"` — README workaround) — 2 connects, green

Fresh connects at 12:41:51 (6cbcc102-12cc-469a-9652-1fc4ee07ad04) and
12:41:58 (426f1cb6-d171-440f-a0e4-85c64284485c): both `mcp connected
tools=15`, zero error lines, sessions completed. The workaround documented in
the README ("OpenCode auto-negotiation caveat") is verified at the OpenCode
level against the local build.

### 4.4 Wire capture — OpenCode v2.6.7's actual negotiation (variant W)

A transparent stdio proxy (byte-for-byte copy in both directions; source
embedded in §7) wrapped the server command for one isolated serve session
(port 45679; connectionID 9f17e556-b253-4ef5-bb90-6a27fec527bd; `mcp
connected tools=15`). The captured wire (OpenCode -> server, then server ->
OpenCode):

```
[0] REQ  method='server/discover' id='server-discover-probe-1'
        _meta["io.modelcontextprotocol/protocolVersion"]='2026-07-28'   (enveloped probe)
[1] REQ  method='subscriptions/listen' id='listen:0'  (2026-07-28 envelope)
[2] REQ  method='tools/list' id=0                      (2026-07-28 envelope)
[3] REQ  method='prompts/list' id=1                    (2026-07-28 envelope)

[0] RESP id='server-discover-probe-1' {"supportedVersions": ["2026-07-28"]}
[1] NOTE notifications/subscriptions/acknowledged
[2] RESP id=0  -> tools: 15 (rules_by_category, rules_by_section, rules_examples,
       rules_find, rules_match, rules_overview, rules_search, rules_toc,
       word_count, word_find, word_find_many, word_fuzzy, word_list, word_match,
       word_synonym)
[3] RESP id=1  -> prompts: 0
```

**No `initialize` was sent at all.** The enveloped probe succeeded on the
first try, so v2.6.7 adopted 2026-07-28 directly and stayed in the modern era
for the whole connection. The issue-#2 failure sequence (probe fails/races ->
fallback `initialize` on the modern-locked connection -> `-32022` refusal ->
OpenCode fails the connect) is therefore *not* on the happy path for this
server; it requires the probe to fail or race (e.g. the slow `uvx` cold start
in the issue's repro). This is the wire-level confirmation of the Phase 100
analysis.

### 4.5 Global error sweep

- `initialize handshake is not accepted`: **zero occurrences** across all
  logs of all 24 connects (14 standalone + 10 serve).
- `mcp connect failed` / `mcp reconnect failed`: one occurrence only, in
  `serveW.err` — the *first* wire-capture attempt, where the capture proxy
  deadlocked (a bug in the capture script: `BufferedReader.read(65536)` blocks
  until the buffer fills; fixed to `read1()`; the retry captured cleanly).
  That failure was `"Request timed out"` on the proxy channel, with zero bytes
  ever reaching the server — a diagnostic-harness artifact, not a server or
  OpenCode negotiation behavior.
- `mcp transport error` / `mcp connection dropped`: only in the deliberate
  kill test (§4.1), handled cleanly, recovered by reload.

**Totals: 24 connects (13 variant A, 8 variant B, 2 variant C, 1 variant W),
0 negotiation errors, 7 explicit in-process reconnect cycles (5 on serve A,
2 on serve B), tools=15 and resources 2+1 on every connect.**

## 5. Interpretation for the issue-#2 close-out

1. The server (locked `mcp` SDK 2.0.0, unmodified code) is spec-correct and
   already serves the MCP 2026-07-28 protocol over stdio: enveloped
   `server/discover` -> `supportedVersions: ["2026-07-28"]` (Phase 100 probes;
   re-confirmed on the wire in §4.4), modern era serves all 15 tools + 2
   resources + 1 resource template, and the `-32022` refusal of `initialize`
   on a modern-locked connection is spec-designed.
2. The issue-#2 failure is the OpenCode-side negotiation defect
   anomalyco/opencode#66577: when the auto probe fails/races, OpenCode's
   fallback `initialize` lands on a modern-locked connection, the server's
   spec-correct `-32022` refusal is mishandled, and OpenCode fails the connect
   instead of adopting 2026-07-28. With this build (local venv, ~1 s to first
   response, warm cache) the probe succeeds on the first try on every connect,
   so the defect path is not reached — 24/24 connects green on v2.6.7.
3. Upstream fix anomalyco/opencode#70483 ("retry stdio protocol negotiation",
   merged 2026-12-27) hardens exactly that failure path but is **not in any
   confirmed release yet** (latest stable v2.6.7, 2026-12-22, predates it; §2).
4. The documented workaround (`protocol: "legacy"`) is verified at the
   OpenCode level (§4.3) and remains the user-facing remedy until #70483 ships.
5. No server-side change was required or made (Phase 100/110 decisions); the
   remedy shipped in this feature is documentation-only (README sections
   "Protocol negotiation (MCP eras)" and "OpenCode auto-negotiation caveat").

## 6. Task 120.110 — quality-gate matrix

Commands per version (run from the worktree root). Note: under
`uv run --python <ver> --frozen`, the per-version environment contains only
runtime dependencies, so the lint tools (ruff, pylint) require `--extra dev`
(`dev` = `[test]` + ruff; pylint lives in `test`). unittest needs no extra.

| Python | `ruff format --check` | `ruff check` | unittest (`python -m unittest discover -v -s tests -t . -p "test_*.py"`) | pylint (advisory) |
|---|---|---|---|---|
| 3.11 | EXIT 0 — "90 files already formatted" | EXIT 0 — "All checks passed!" | EXIT 0 — **Ran 97 tests in 19.493s — OK** | EXIT 28 — rated **9.54/10** |
| 3.12 | EXIT 0 — "90 files already formatted" | EXIT 0 — "All checks passed!" | EXIT 0 — **Ran 97 tests in 16.499s — OK** | EXIT 28 — rated **9.54/10** |
| 3.13 | EXIT 0 — "90 files already formatted" | EXIT 0 — "All checks passed!" | EXIT 0 — **Ran 97 tests in 12.483s — OK** | EXIT 28 — rated **9.54/10** |

- Exact commands: `uv run --python <ver> --frozen --extra dev ruff format --check`,
  `uv run --python <ver> --frozen --extra dev ruff check`,
  `uv run --python <ver> --frozen python -m unittest discover -v -s tests -t . -p "test_*.py"`,
  `uv run --python <ver> --frozen --extra dev pylint $(git ls-files '*.py')`.
- pylint is advisory (CI runs it with `|| true`); 9.54/10 identical on all
  three versions. The first gate pass (without `--extra dev`) had already
  recorded the unittest results (97 OK × 3) and showed ruff/pylint cannot
  spawn in a runtime-only per-version env — hence the `--extra dev` re-run for
  the lint tools.
- vulture: N/A for this repo (no `whitelist.py`, no vulture dependency in
  `pyproject.toml`/`uv.lock`); this repo's gate is ruff + unittest + advisory
  pylint (AGENTS.md).
- File-count note: the canonical post-evidence re-run
  (`uv run --frozen ruff format --check`, exit 0) reports "91 files already
  formatted" — this ruff version's format targets are 77 `.py` + 14 `.md`
  (the new evidence file and the plan README included); the matrix's "90"
  predates the evidence file's creation. Both counts pass clean.
- No runtime code changed in this phase: `git status --porcelain` was empty
  after the gate (the worktree's `.venv` was re-synced across 3.11/3.12/3.13
  by the matrix and ended on 3.13.13 per `.python-version`; `.venv` is
  untracked). stdio/SSE operation is unchanged by construction (Task 110
  decision: documentation-only remedy).

## 7. Reproduction notes

Artifacts live under `/tmp/opencode/feat2-verify/` (ephemeral; not part of the
repo): `config/` (variant A), `configB/` (explicit auto), `configC/` (legacy),
`configW/` (wire capture), `run/`, `runB/`, `runC/`, `runW/` (neutral cwd dirs
without project configs), `logs/` (every run's `.out`/`.err`, `serve*.err`,
`wire-in.log`/`wire-out.log`, `gate/` matrix logs), `fresh_connects.sh`,
`reconnect_cycles.sh`, `gate_matrix.sh`, `lint_matrix.sh`, and the capture
proxy:

```python
#!/usr/bin/env python3
"""Transparent stdio proxy for MCP wire capture (Phase 120 diagnostic only).

Spawns the child server and copies bytes verbatim in both directions:
  parent stdin  -> child stdin   (logged raw to wire-in.log)
  child stdout  -> parent stdout (logged raw to wire-out.log)

No framing, transformation, or reordering is applied; each log file is the
exact byte stream of its direction (concatenation is lossless).
"""

import signal
import subprocess
import sys
import threading

LOGDIR = "/tmp/opencode/feat2-verify/logs"


def pump(src, dst, logpath):
    with open(logpath, "ab", buffering=0) as log:
        while True:
            # read1: return as soon as ANY data is available (BufferedReader
            # .read(n) would block until n bytes or EOF -> deadlock on pipes).
            chunk = src.read1(65536)
            if not chunk:
                break
            dst.write(chunk)
            dst.flush()
            log.write(chunk)


def main():
    child = subprocess.Popen(
        sys.argv[1:],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    )

    def on_term(_signum, _frame):
        try:
            child.terminate()
        except Exception:
            pass
        sys.exit(0)

    signal.signal(signal.SIGTERM, on_term)

    t_in = threading.Thread(
        target=pump,
        args=(sys.stdin.buffer, child.stdin, f"{LOGDIR}/wire-in.log"),
        daemon=True,
    )
    t_out = threading.Thread(
        target=pump,
        args=(child.stdout, sys.stdout.buffer, f"{LOGDIR}/wire-out.log"),
        daemon=True,
    )
    t_in.start()
    t_out.start()
    rc = child.wait()
    t_out.join(timeout=2)
    sys.exit(rc if rc >= 0 else 0)


if __name__ == "__main__":
    main()
```

Per-variant run commands (all with the isolated env exported):

- Fresh connect: `opencode run --standalone --print-logs --log-level debug "ping"`
- Persistent server: `opencode serve --hostname 127.0.0.1 --port <p> --print-logs --log-level debug`
- Session on it: `opencode run --server http://127.0.0.1:<p> "ping"` (password from the serve stdout via `OPENCODE_PASSWORD`)
- Status/resources: `opencode api --server http://127.0.0.1:<p> mcp.list` / `mcp.resource.catalog`
- Reconnect cycle: `opencode reload --server http://127.0.0.1:<p>`

Teardown: all isolated serves (ports 45677/45678/45679) and their children
were terminated after evidence collection; ports verified free; no orphans
under the worktree venv path; the user's live OpenCode service and its
`uvx`-based servers untouched throughout.

## 8. Pointers

- Plan: `.specmgr/feat/feat-2-mcp-protocol/README.md` (Phase 120 tasks, ACCs,
  Progress).
- Phase 100 server-side evidence (unmodified): `evidence/probe_results_2026-12-27.md`.
- Issue-#2 investigation artifacts (unmodified): `evidence/asdste100-issue.md`,
  `probe_mcp.py`, `probe_race.py`, `p1/p7/p8/q1/q2/q3.txt`.
- README remedy sections: "Protocol negotiation (MCP eras)", "OpenCode
  auto-negotiation caveat" (the `protocol: "legacy"` workaround).
