# E2E install walkthrough — ASD-STE100 harness bundle (fixture transcript)

Fixture transcript for REQ-010 / ACC-010 of `.specmgr/feat/feat-3-agent-harness-bundle/README.md`
(Task 120.130; SpecMgr Task 130.150 precedent). A fresh agent session — spawned by the
orchestrator on the user's behalf, with the entire run delegated in advance — installed the
harness bundle into a temporary harness configuration root following **only** the bundle's
top-level `instructions` field. Every command and output below is verbatim from that session
(sha256 values and per-file results are exact; no output was edited). All temporary artifacts
(the MCP client script, the installer script, the fetched bundle text, and the temp root
itself) were removed after the run; they are reproduced in the appendices for
reproducibility and are not part of the repository.

## Environment

| | |
|---|---|
| Worktree | `/home/user/src/biz.dfch.AsdSte100Mcp.tree/feat-3-agent-harness-bundle` |
| Branch | `feat-3-agent-harness-bundle` |
| Commit | `331885fcc2234ea309804bbb4a81427c7c5a87f6` (`331885f` — docs(harness): add installation docs and justfile gate recipes) |
| Date | 2026-12-27, Central European time (UTC+01:00) |
| Environment | Python 3.13 via `uv run --frozen` (locked `uv.lock`, all extras synced; working tree clean at start) |
| Bundle route | **MCP resource route (preferred)** — live stdio server spawn + `mcp` SDK 2.0.0 client. The on-disk fallback was **not** needed. |

## Step 1 — Bundle obtained via the MCP resource (preferred route)

The session launched this branch's server over stdio (`uv run --frozen asdste100-mcp`, cwd =
the worktree root) from a small Python MCP client script (`mcp_fetch_bundle.py`, Appendix A;
`mcp` SDK 2.0.0: `stdio_client` + `ClientSession`), called the resource listing, and read
`asdste100://harness-bundle`. The client verified the resource MIME type
(`application/json`), that the returned text `json.loads`-parses, that every file entry's
`sha256` equals the hex digest of its UTF-8 `content`, and that the resource text is
byte-identical to the committed on-disk bundle (the property pinned by
`tests/resources/test_harness_bundle.py`).

Route choice: the preferred MCP-client route was attempted first and succeeded on the third
invocation (the first two failed on client-script attribute names only — `serverInfo` vs
`server_info`, `mimeType` vs `mime_type`, mcp 2.0.0 pydantic snake_case fields; see the
deviation log). The fallback (reading `src/biz/dfch/asdste100mcp/data/harness_bundle.json`
directly) was therefore never used; the byte-identity cross-check below independently confirms
the fallback would have been equivalent.

Command:

```console
$ cd /home/user/src/biz.dfch.AsdSte100Mcp.tree/feat-3-agent-harness-bundle && uv run --frozen python /tmp/opencode/harness-e2e-scripts/mcp_fetch_bundle.py /tmp/opencode/harness-e2e-scripts/bundle-from-resource.json; echo "EXIT=$?"
```

Output (verbatim):

```console
initialize: server=asdste100-mcp  protocol=2025-11-25
resource listed: uri=asdste100://harness-bundle name='harness_bundle' mimeType='application/json'
resource listed: uri=asdste100://rules/toc name='rules_toc' mimeType='application/json'
resource listed: uri=asdste100://version name='version' mimeType='application/json'
target mimeType: application/json
contents[0]: mimeType=application/json bytes=50538
json.loads: OK -- top-level keys ['instructions', 'files']
instructions field: 2706 chars, non-empty=True
files: 2 entries
  agent/ste100-rewrite.md: sha256=4c8721a3d4a98c7394fe290af3809284d8249695a0ab86d91d8dc7aeab71fad6 content_sha256_recompute=MATCH content_bytes=10996
  skill/ste100-rewrite/SKILL.md: sha256=7c730304771b42e18f4a7de22bd3a4054000abdfd7b38e982b0c3a71f3319e75 content_sha256_recompute=MATCH content_bytes=35239
on-disk bundle sha256: 218ec7c41161bf67a8a883a28cec1d0449cb751895f1d218cf7c594e6f3766c4
resource  bundle sha256: 218ec7c41161bf67a8a883a28cec1d0449cb751895f1d218cf7c594e6f3766c4
byte-identical to on-disk bundle: True
saved resource text to /tmp/opencode/harness-e2e-scripts/bundle-from-resource.json
EXIT=0
```

Observations: the resource listing carries three `application/json` resources; the
harness-bundle text is 50,538 bytes; `serverInfo.version` is not populated by the server
(the empty field after the server name above) — cosmetic only, no impact on the walkthrough.

## Step 2 — `instructions` + `files` parsed

The bundle text parses to `{"instructions": ..., "files": [...]}`. The `instructions` field
(2,706 chars) is the complete install protocol; its six steps, as followed by this session:

1. **Config root**: pick the harness configuration root using the harness's own
   configuration skill (for OpenCode: the `customize-opencode` skill); the root is either the
   project-level `.opencode/` directory or the global `~/.config/opencode/` directory; do not
   guess, ask the user if unclear.
   *Instantiation in this walkthrough:* the orchestrator's delegation designated the fresh
   temporary root `/tmp/opencode/harness-e2e-walkthrough/` as this run's configuration root
   (standing in for a `.opencode/` directory). No guessing was required.
2. **Target path**: for each `files` entry, target = `<root>/<path>`; if the root already
   contains a plural variant of the first path segment (`agents/` where `path` starts with
   `agent/`, `skills/` where it starts with `skill/`), use that existing plural-variant
   directory instead; if both a singular and a plural directory exist for the same first
   segment, ask the user (do not guess) and report the other one as needing manual cleanup.
   *In this run:* the fresh root contained no plural variants, so targets were plain
   `<root>/<path>`.
3. **Install**: target missing → create its parent directories and write `content`
   byte-exact (never reformat, rewrap, re-encode, re-indent, or lint); target exists with
   matching `sha256` → skip (already up to date); target exists but differs → **ask the user
   before overwriting**, write `content` byte-exact only on approval, otherwise leave the
   file untouched and report it as failed.
4. **Verify**: after every write, re-read the file from disk and verify its `sha256` equals
   the entry's `sha256`; a write that cannot be verified this way is a failure.
5. **Report**: per file — installed, skipped, updated, or failed (with reason).
6. **Never touch configuration**: never read, write, or merge `opencode.json` (or any other
   harness configuration file); the install only adds or updates the files listed in `files`.

Expected files (sorted by `.opencode/`-relative path, as carried in the bundle):

| `path` | `sha256` | content bytes |
|---|---|---|
| `agent/ste100-rewrite.md` | `4c8721a3d4a98c7394fe290af3809284d8249695a0ab86d91d8dc7aeab71fad6` | 10,996 |
| `skill/ste100-rewrite/SKILL.md` | `7c730304771b42e18f4a7de22bd3a4054000abdfd7b38e982b0c3a71f3319e75` | 35,239 |

## Step 3 — Fresh temp harness root + pre-seeding

The temp root was created empty (any stale directory removed first), then pre-seeded to
exercise the protocol's edge cases: a byte-identical copy of the `agent/ste100-rewrite.md`
bundle entry at its target (expect SKIP), and a differing file ("stale version") at the
`skill/ste100-rewrite/SKILL.md` target (expect ASK before overwriting).

Commands (verbatim):

```console
$ ROOT=/tmp/opencode/harness-e2e-walkthrough
$ rm -rf "$ROOT"
$ mkdir -p "$ROOT"
$ echo "--- fresh root:"; ls -la "$ROOT"
--- fresh root:
total 0
drwxrwxr-x  2 user user  40 Dec 27 11:48 .
drwxrwxr-x 20 user user 720 Dec 27 11:48 ..
```

```console
$ uv run --frozen python - <<'PY'
import json, pathlib
payload = json.loads(pathlib.Path("/tmp/opencode/harness-e2e-scripts/bundle-from-resource.json").read_text(encoding="utf-8"))
entry = next(e for e in payload["files"] if e["path"] == "agent/ste100-rewrite.md")
dest = pathlib.Path("/tmp/opencode/harness-e2e-walkthrough/agent/ste100-rewrite.md")
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_bytes(entry["content"].encode("utf-8"))
print(f"pre-seeded {dest} ({dest.stat().st_size} bytes, byte-identical to bundle entry)")
PY
pre-seeded /tmp/opencode/harness-e2e-walkthrough/agent/ste100-rewrite.md (10996 bytes, byte-identical to bundle entry)
```

```console
$ mkdir -p "$ROOT/skill/ste100-rewrite"
$ printf 'stale version\n' > "$ROOT/skill/ste100-rewrite/SKILL.md"
```

State before install (verbatim):

```console
$ find "$ROOT" -type f | sort
/tmp/opencode/harness-e2e-walkthrough/agent/ste100-rewrite.md
/tmp/opencode/harness-e2e-walkthrough/skill/ste100-rewrite/SKILL.md
$ sha256sum "$ROOT/agent/ste100-rewrite.md" "$ROOT/skill/ste100-rewrite/SKILL.md"
4c8721a3d4a98c7394fe290af3809284d8249695a0ab86d91d8dc7aeab71fad6  /tmp/opencode/harness-e2e-walkthrough/agent/ste100-rewrite.md
e6b218f9a11862f80dd3c38842c206aa55114e872a2bda9b0277ed6322197bff  /tmp/opencode/harness-e2e-walkthrough/skill/ste100-rewrite/SKILL.md
```

The pre-seeded agent file matches the bundle entry (`4c8721a3…` == expected); the pre-seeded
skill file is the stale placeholder `stale version\n`
(`e6b218f9a11862f80dd3c38842c206aa55114e872a2bda9b0277ed6322197bff` != expected `7c730304…`).

## Step 4 (run 1) — Install without approval: SKIP + ASK

The installer (`e2e_install.py`, Appendix B) implements the instructions field verbatim:
plural-variant scan, byte-exact writes, sha256 skip/ask/verify, per-file report, and never
touching `opencode.json`. Run 1 executes without any overwrite approval, so the protocol must
skip the identical file and stop at the differing file with an ask.

Command:

```console
$ uv run --frozen python /tmp/opencode/harness-e2e-scripts/e2e_install.py --root /tmp/opencode/harness-e2e-walkthrough --bundle /tmp/opencode/harness-e2e-scripts/bundle-from-resource.json; echo "EXIT=$?"
```

Output (verbatim):

```console
root: /tmp/opencode/harness-e2e-walkthrough
entries: 2 (bundle order: sorted by .opencode/-relative path)
root top-level directories: ['agent', 'skill']
entry agent/ste100-rewrite.md: target=/tmp/opencode/harness-e2e-walkthrough/agent/ste100-rewrite.md expected_sha256=4c8721a3d4a98c7394fe290af3809284d8249695a0ab86d91d8dc7aeab71fad6
REPORT agent/ste100-rewrite.md: skipped (target exists; sha256 4c8721a3d4a98c7394fe290af3809284d8249695a0ab86d91d8dc7aeab71fad6 == expected; already up to date)
entry skill/ste100-rewrite/SKILL.md: target=/tmp/opencode/harness-e2e-walkthrough/skill/ste100-rewrite/SKILL.md expected_sha256=7c730304771b42e18f4a7de22bd3a4054000abdfd7b38e982b0c3a71f3319e75
ASK (step 3): /tmp/opencode/harness-e2e-walkthrough/skill/ste100-rewrite/SKILL.md exists with different content (sha256 e6b218f9a11862f80dd3c38842c206aa55114e872a2bda9b0277ed6322197bff != expected 7c730304771b42e18f4a7de22bd3a4054000abdfd7b38e982b0c3a71f3319e75); the protocol requires asking the user before overwriting -- record the approval, then rerun with --approved
step 6: opencode.json at root: exists=False -- not read, not written, not merged
ASK PENDING for: skill/ste100-rewrite/SKILL.md
EXIT=3
```

Result: `agent/ste100-rewrite.md` **skipped** (sha256 match); `skill/ste100-rewrite/SKILL.md`
**ask pending** (exit 3, nothing overwritten).

## Ask / overwrite approval record

Step 3 of the instructions requires asking the user before overwriting a differing file. The
user delegated this entire walkthrough run in advance through the orchestrator's tasking
message, which anticipated exactly this case:

> Pre-place a file at the other target path with DIFFERENT content (e.g. "stale version") →
> expect: the protocol says ASK before overwriting. The user has delegated this entire
> walkthrough run in advance — record that standing approval in the transcript as the
> ask-equivalent, then proceed with the overwrite.

That delegation is recorded here as the ask-equivalent: **approval to overwrite
`skill/ste100-rewrite/SKILL.md` is granted in advance**. The install was then rerun with the
approval flag.

## Step 4 (run 2) — Install with recorded approval: SKIP + UPDATED

Command:

```console
$ uv run --frozen python /tmp/opencode/harness-e2e-scripts/e2e_install.py --root /tmp/opencode/harness-e2e-walkthrough --bundle /tmp/opencode/harness-e2e-scripts/bundle-from-resource.json --approved; echo "EXIT=$?"
```

Output (verbatim):

```console
root: /tmp/opencode/harness-e2e-walkthrough
entries: 2 (bundle order: sorted by .opencode/-relative path)
root top-level directories: ['agent', 'skill']
entry agent/ste100-rewrite.md: target=/tmp/opencode/harness-e2e-walkthrough/agent/ste100-rewrite.md expected_sha256=4c8721a3d4a98c7394fe290af3809284d8249695a0ab86d91d8dc7aeab71fad6
REPORT agent/ste100-rewrite.md: skipped (target exists; sha256 4c8721a3d4a98c7394fe290af3809284d8249695a0ab86d91d8dc7aeab71fad6 == expected; already up to date)
entry skill/ste100-rewrite/SKILL.md: target=/tmp/opencode/harness-e2e-walkthrough/skill/ste100-rewrite/SKILL.md expected_sha256=7c730304771b42e18f4a7de22bd3a4054000abdfd7b38e982b0c3a71f3319e75
  OVERWRITE verified: before=e6b218f9a11862f80dd3c38842c206aa55114e872a2bda9b0277ed6322197bff after=7c730304771b42e18f4a7de22bd3a4054000abdfd7b38e982b0c3a71f3319e75 == expected
REPORT skill/ste100-rewrite/SKILL.md: updated (approved overwrite; before_sha256=e6b218f9a11862f80dd3c38842c206aa55114e872a2bda9b0277ed6322197bff, after_sha256=7c730304771b42e18f4a7de22bd3a4054000abdfd7b38e982b0c3a71f3319e75 == expected 7c730304771b42e18f4a7de22bd3a4054000abdfd7b38e982b0c3a71f3319e75, verified by re-read)
step 6: opencode.json at root: exists=False -- not read, not written, not merged
EXIT=0
```

Every write was verified per step 4: the overwrite re-read from disk yields
`7c730304771b42e18f4a7de22bd3a4054000abdfd7b38e982b0c3a71f3319e75`, equal to the bundle
entry's `sha256`. The skipped file was never written.

## Step 5 — Final per-file report

| File (relative to root) | Result | Reason / sha256 evidence |
|---|---|---|
| `agent/ste100-rewrite.md` | **skipped** | Target existed; on-disk sha256 `4c8721a3d4a98c7394fe290af3809284d8249695a0ab86d91d8dc7aeab71fad6` == bundle `sha256`; already up to date; not written. |
| `skill/ste100-rewrite/SKILL.md` | **updated** | Target existed with differing content (`e6b218f9a11862f80dd3c38842c206aa55114e872a2bda9b0277ed6322197bff`); ask raised; overwritten under the recorded standing approval; re-read sha256 `7c730304771b42e18f4a7de22bd3a4054000abdfd7b38e982b0c3a71f3319e75` == bundle `sha256`; verified. |

No file failed. Independent final verification of the installed tree (outside the installer):

```console
$ find "$ROOT" -type f | sort
/tmp/opencode/harness-e2e-walkthrough/agent/ste100-rewrite.md
/tmp/opencode/harness-e2e-walkthrough/skill/ste100-rewrite/SKILL.md
$ sha256sum "$ROOT/agent/ste100-rewrite.md" "$ROOT/skill/ste100-rewrite/SKILL.md"
4c8721a3d4a98c7394fe290af3809284d8249695a0ab86d91d8dc7aeab71fad6  /tmp/opencode/harness-e2e-walkthrough/agent/ste100-rewrite.md
7c730304771b42e18f4a7de22bd3a4054000abdfd7b38e982b0c3a71f3319e75  /tmp/opencode/harness-e2e-walkthrough/skill/ste100-rewrite/SKILL.md
```

```console
$ uv run --frozen python - <<'PY'   # independent byte-exactness re-check against the fetched bundle
import json, pathlib
payload = json.loads(pathlib.Path("/tmp/opencode/harness-e2e-scripts/bundle-from-resource.json").read_text(encoding="utf-8"))
root = pathlib.Path("/tmp/opencode/harness-e2e-walkthrough")
for entry in payload["files"]:
    installed = (root / entry["path"]).read_bytes()
    expected = entry["content"].encode("utf-8")
    print(f"{entry['path']}: byte-exact match vs bundle content: {installed == expected} ({len(installed)} bytes)")
    first = installed.decode("utf-8").splitlines()[0]
    print(f"  first line: {first[:100]}")
PY
agent/ste100-rewrite.md: byte-exact match vs bundle content: True (10996 bytes)
  first line: ---
skill/ste100-rewrite/SKILL.md: byte-exact match vs bundle content: True (35239 bytes)
  first line: ---
```

Both installed files are byte-exact copies of their bundle `content` (frontmatter intact, no
reformatting), and their final sha256 values equal the bundle entries' `sha256`.

## Step 6 — `opencode.json`

No `opencode.json` (or any other harness configuration file) was read, written, or merged at
any point: the temp root contained none, none was created, and the installer printed its step
6 compliance line on every run (`exists=False -- not read, not written, not merged`).

## Scope statement

No file outside the temporary root `/tmp/opencode/harness-e2e-walkthrough/` and this fixture
transcript was modified by the walkthrough. The repository was left with exactly two changes,
uncommitted: this fixture (new, under `tests/fixtures/harness-bundle/`) and the plan README
(`.specmgr/feat/feat-3-agent-harness-bundle/README.md`, Progress update). No `.opencode/`
content, bundle, source, test, or config file was touched; nothing was committed or pushed.
The temp root and all scripts created outside the repo were removed after the run.

`git status --porcelain` after cleanup:

```console
$ git status --porcelain
 M .specmgr/feat/feat-3-agent-harness-bundle/README.md
?? tests/fixtures/
```

## Deviation / observation log

- The MCP-client route succeeded; the on-disk fallback was not needed. Two early client-script
  invocations failed on the session's own attribute names (`init.serverInfo` →
  `init.server_info`; `res.mimeType`/content `mimeType` → `mime_type` — mcp 2.0.0 pydantic
  models expose snake_case fields with camelCase wire aliases). These were client-script bugs,
  not server or protocol failures; the server handshake and resource surface were correct on
  every attempt.
- `serverInfo.version` is empty in the initialize result (the server does not declare a
  version); cosmetic only.
- The walkthrough was executed by a fresh agent session spawned by the orchestrator under the
  user's advance delegation (the delegation also supplies the standing approval recorded above
  and designates the temp root as this run's configuration root, per instructions step 1).
- No deviation from the six install steps; no file outside the temp root and this fixture was
  modified.

## Appendix A — MCP client script (`mcp_fetch_bundle.py`, removed after the run)

```python
#!/usr/bin/env python3
"""E2E walkthrough step 1 (REQ-010 / ACC-010): fetch asdste100://harness-bundle via MCP.

Spawns this branch's server over stdio (`uv run --frozen asdste100-mcp`, cwd = the
worktree root), lists resources, reads the harness-bundle resource, verifies the
MIME type is application/json and the returned text json.loads-parses, re-computes
every file entry's sha256, cross-checks the resource text against the committed
on-disk bundle, and saves the returned text for the install steps.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters, stdio_client

WORKTREE = Path("/home/user/src/biz.dfch.AsdSte100Mcp.tree/feat-3-agent-harness-bundle")
ON_DISK = WORKTREE / "src" / "biz" / "dfch" / "asdste100mcp" / "data" / "harness_bundle.json"
URI = "asdste100://harness-bundle"


async def main() -> int:
    out_path = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/harness-e2e-scripts/bundle-from-resource.json")

    params = StdioServerParameters(
        command="uv",
        args=["run", "--frozen", "asdste100-mcp"],
        cwd=str(WORKTREE),
    )
    async with stdio_client(params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            init = await session.initialize()
            print(
                f"initialize: server={init.server_info.name} {init.server_info.version} protocol={init.protocol_version}"
            )

            listed = await session.list_resources()
            target = None
            for res in listed.resources:
                print(f"resource listed: uri={res.uri} name={res.name!r} mimeType={res.mime_type!r}")
                if str(res.uri) == URI:
                    target = res
            if target is None:
                print(f"ERROR: {URI} not present in the resource list", file=sys.stderr)
                return 1
            print(f"target mimeType: {target.mime_type}")
            if str(target.mime_type) != "application/json":
                print(f"ERROR: expected mimeType application/json, got {target.mime_type}", file=sys.stderr)
                return 1

            result = await session.read_resource(URI)
            texts = []
            for index, content in enumerate(result.contents):
                mime = getattr(content, "mime_type", None)
                text = getattr(content, "text", None)
                size = len(text.encode("utf-8")) if text is not None else "-"
                print(f"contents[{index}]: mimeType={mime} bytes={size}")
                if text is None:
                    print("ERROR: resource returned no text content", file=sys.stderr)
                    return 1
                texts.append(text)
            bundle_text = "".join(texts)

    # Fail-fast parseability check (mirrors the resource's own guard).
    payload = json.loads(bundle_text)
    print(f"json.loads: OK -- top-level keys {list(payload.keys())}")
    print(
        f"instructions field: {len(payload['instructions'])} chars, non-empty={bool(payload['instructions'].strip())}"
    )
    files = payload["files"]
    print(f"files: {len(files)} entries")
    for entry in files:
        recomputed = hashlib.sha256(entry["content"].encode("utf-8")).hexdigest()
        verdict = "MATCH" if recomputed == entry["sha256"] else "MISMATCH"
        print(
            f"  {entry['path']}: sha256={entry['sha256']} content_sha256_recompute={verdict} "
            f"content_bytes={len(entry['content'].encode('utf-8'))}"
        )

    # Cross-check against the committed on-disk bundle (pinned by tests/resources/test_harness_bundle.py).
    on_disk = ON_DISK.read_text(encoding="utf-8")
    same = on_disk == bundle_text
    print(f"on-disk bundle sha256: {hashlib.sha256(on_disk.encode('utf-8')).hexdigest()}")
    print(f"resource  bundle sha256: {hashlib.sha256(bundle_text.encode('utf-8')).hexdigest()}")
    print(f"byte-identical to on-disk bundle: {same}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(bundle_text.encode("utf-8"))
    print(f"saved resource text to {out_path}")
    return 0 if same else 2


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
```

## Appendix B — Installer script (`e2e_install.py`, removed after the run)

Implements the bundle's `instructions` field verbatim (steps 2–6); `--approved` carries the
recorded standing approval for the ask-equivalent overwrite.

```python
#!/usr/bin/env python3
"""E2E walkthrough steps 2-5: install the bundle into a temp harness root.

Implements the bundle's `instructions` field verbatim:
  step 2: target = <root>/<path>; existing plural-variant of the first segment
          wins; both singular and plural present -> ask (exit 2, no guessing).
  step 3: target missing -> create parents, write content byte-exact;
          target sha256 == entry sha256 -> skip;
          target differs -> ask before overwriting (exit 3 unless --approved).
  step 4: after every write, re-read from disk and verify sha256.
  step 5: per-file report (installed / skipped / updated / failed + reason).
  step 6: never read, write, or merge opencode.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Install a harness bundle per its instructions field.")
    parser.add_argument("--root", required=True, help="harness configuration root (stands in for .opencode/)")
    parser.add_argument("--bundle", required=True, help="bundle JSON text fetched from the MCP resource")
    parser.add_argument(
        "--approved",
        action="store_true",
        help="standing approval recorded for overwriting differing files (the ask-equivalent)",
    )
    args = parser.parse_args()

    root = Path(args.root)
    payload = json.loads(Path(args.bundle).read_text(encoding="utf-8"))
    entries = payload["files"]

    print(f"root: {root}")
    print(f"entries: {len(entries)} (bundle order: sorted by .opencode/-relative path)")
    root_dirs = sorted(path.name for path in root.iterdir() if path.is_dir()) if root.is_dir() else []
    print(f"root top-level directories: {root_dirs or '(none)'}")

    exit_code = 0
    asks: list[str] = []
    for entry in entries:
        rel = entry["path"]
        expected = entry["sha256"]
        parts = rel.split("/")
        first = parts[0]
        singular, plural = root / first, root / f"{first}s"

        # Step 2: plural-variant handling.
        if singular.is_dir() and plural.is_dir():
            print(
                f"ASK (step 2): root contains both {singular}/ and {plural}/ for first segment '{first}'; "
                "the protocol forbids guessing -- ask the user which one to install into and report the "
                "other one as needing manual cleanup"
            )
            return 2
        base = plural if plural.is_dir() else singular
        target = base.joinpath(*parts[1:])
        print(f"entry {rel}: target={target} expected_sha256={expected}")

        if not target.exists():
            # Step 3 (new file): byte-exact write, then step 4 verification.
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(entry["content"].encode("utf-8"))
            actual = sha256_bytes(target.read_bytes())
            if actual == expected:
                print(f"  WRITE verified: re-read sha256={actual} == expected")
                print(f"REPORT {rel}: installed (byte-exact write; sha256 verified after write: {actual})")
            else:
                print(f"REPORT {rel}: failed (write not verifiable: re-read {actual} != expected {expected})")
                exit_code = 1
        else:
            before = sha256_bytes(target.read_bytes())
            if before == expected:
                print(f"REPORT {rel}: skipped (target exists; sha256 {before} == expected; already up to date)")
            elif not args.approved:
                # Step 3 (differing file): ask the user before overwriting.
                asks.append(rel)
                print(
                    f"ASK (step 3): {target} exists with different content (sha256 {before} != expected "
                    f"{expected}); the protocol requires asking the user before overwriting -- record the "
                    "approval, then rerun with --approved"
                )
                exit_code = 3
            else:
                target.write_bytes(entry["content"].encode("utf-8"))
                after = sha256_bytes(target.read_bytes())
                if after == expected:
                    print(f"  OVERWRITE verified: before={before} after={after} == expected")
                    print(
                        f"REPORT {rel}: updated (approved overwrite; before_sha256={before}, "
                        f"after_sha256={after} == expected {expected}, verified by re-read)"
                    )
                else:
                    print(f"REPORT {rel}: failed (overwrite not verifiable: re-read {after} != expected {expected})")
                    exit_code = 1

    # Step 6 compliance: never touch opencode.json.
    opencode_json = root / "opencode.json"
    print(f"step 6: opencode.json at root: exists={opencode_json.exists()} -- not read, not written, not merged")

    if asks:
        print(f"ASK PENDING for: {', '.join(asks)}")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
```

---

## Run 3 — fresh install (targets absent)

> **Added 2026-12-27, after runs 1/2 above.** Runs 1 and 2 pre-seeded both targets (skip +
> ask/overwrite branches); the instructions' most common branch — *target absent → create parent
> directories + byte-exact write* — was never exercised. Run 3 installs the same bundle into a
> virgin temp root with nothing pre-seeded. Runs 1/2 are history and are kept byte-identical;
> this section is the only addition to the fixture. The two scripts are the Appendix A/B scripts
> above, reconstructed verbatim into `/tmp/opencode/harness-e2e-fresh-scripts/` for this run.

### Environment (run 3)

| | |
|---|---|
| Worktree | `/home/user/src/biz.dfch.AsdSte100Mcp.tree/feat-3-agent-harness-bundle` |
| Branch | `feat-3-agent-harness-bundle` |
| Commit | `38d570aa177e7ea07ecc840786705cb29a0a090a` (`38d570a` — fix(harness): apply post-review follow-up fixes) |
| Date | 2026-12-27, Central European time (UTC+01:00) |
| Environment | Python 3.13.13 via `uv run --frozen` (locked `uv.lock`; working tree clean at start) |
| Bundle route | **MCP resource route (preferred)** — live stdio server spawn + `mcp` SDK client; succeeded on the first invocation; the on-disk fallback was **not** needed. |

### Step R3-1 — Bundle re-fetched via the MCP resource (preferred route)

The client script (Appendix A, reconstructed verbatim) spawned this branch's server over stdio
(`uv run --frozen asdste100-mcp`, cwd = the worktree root), listed resources, and read
`asdste100://harness-bundle`. Unlike runs 1/2 (whose first two client invocations failed on
camelCase attribute names), the reconstructed script already used the mcp 2.0.0 pydantic
snake_case fields (`server_info`, `mime_type`), so the route succeeded on the first invocation.
The resource text parses, both entries' `sha256` values match a recompute over their `content`,
and the resource text is byte-identical to the committed on-disk bundle
(`218ec7c41161bf67a8a883a28cec1d0449cb751895f1d218cf7c594e6f3766c4`).

Command:

```console
$ uv run --frozen python /tmp/opencode/harness-e2e-fresh-scripts/mcp_fetch_bundle.py /tmp/opencode/harness-e2e-fresh-scripts/bundle-from-resource.json; echo "EXIT=$?"
```

Output (verbatim):

```console
initialize: server=asdste100-mcp  protocol=2025-11-25
resource listed: uri=asdste100://harness-bundle name='harness_bundle' mimeType='application/json'
resource listed: uri=asdste100://rules/toc name='rules_toc' mimeType='application/json'
resource listed: uri=asdste100://version name='version' mimeType='application/json'
target mimeType: application/json
contents[0]: mimeType=application/json bytes=50538
json.loads: OK -- top-level keys ['instructions', 'files']
instructions field: 2706 chars, non-empty=True
files: 2 entries
  agent/ste100-rewrite.md: sha256=4c8721a3d4a98c7394fe290af3809284d8249695a0ab86d91d8dc7aeab71fad6 content_sha256_recompute=MATCH content_bytes=10996
  skill/ste100-rewrite/SKILL.md: sha256=7c730304771b42e18f4a7de22bd3a4054000abdfd7b38e982b0c3a71f3319e75 content_sha256_recompute=MATCH content_bytes=35239
on-disk bundle sha256: 218ec7c41161bf67a8a883a28cec1d0449cb751895f1d218cf7c594e6f3766c4
resource  bundle sha256: 218ec7c41161bf67a8a883a28cec1d0449cb751895f1d218cf7c594e6f3766c4
byte-identical to on-disk bundle: True
saved resource text to /tmp/opencode/harness-e2e-fresh-scripts/bundle-from-resource.json
EXIT=0
```

Expected-entry check against the fetched bundle (not the tasking message):
`agent/ste100-rewrite.md` → `4c8721a3d4a98c7394fe290af3809284d8249695a0ab86d91d8dc7aeab71fad6`
and `skill/ste100-rewrite/SKILL.md` →
`7c730304771b42e18f4a7de22bd3a4054000abdfd7b38e982b0c3a71f3319e75`, both
`content_sha256_recompute=MATCH`. `serverInfo.version` remains unpopulated (as in runs 1/2) —
cosmetic only.

### Step R3-2 — Generator sanity check: committed bundle is current

Before installing, the generator was re-run to confirm the committed bundle matches the
canonical `.opencode/` tree at this HEAD. Since runs 1/2 the generator's console markers are
ASCII-safe (the review follow-ups on this branch replaced the `✓`/`⚠` markers), so the summary
below reads `Wrote 2 harness file(s) (50538 bytes) to …` without a checkmark — a cosmetic
marker change only; the bundle bytes are untouched.

Command:

```console
$ uv run --frozen asdste100-mcp harness-bundle; echo "EXIT=$?"; sha256sum src/biz/dfch/asdste100mcp/data/harness_bundle.json; git status --porcelain; echo "STATUS_DONE"
```

Output (verbatim):

```console
Wrote 2 harness file(s) (50538 bytes) to /home/user/src/biz.dfch.AsdSte100Mcp.tree/feat-3-agent-harness-bundle/src/biz/dfch/asdste100mcp/data/harness_bundle.json
EXIT=0
218ec7c41161bf67a8a883a28cec1d0449cb751895f1d218cf7c594e6f3766c4  src/biz/dfch/asdste100mcp/data/harness_bundle.json
STATUS_DONE
```

The regeneration is byte-identical: the sha256 is unchanged (`218ec7c4…`) and
`git status --porcelain` printed nothing between the hash line and `STATUS_DONE` — the
committed bundle is current, and the install below uses it.

### Step R3-3 — Virgin temp harness root (nothing pre-seeded)

Unlike runs 1/2, the root was created empty and **nothing was pre-seeded**: both targets are
absent, so the instructions' step-3 new-file branch applies to both entries.

Commands (verbatim):

```console
$ ROOT=/tmp/opencode/harness-e2e-fresh
$ rm -rf "$ROOT"
$ mkdir -p "$ROOT"
$ echo "--- fresh root:"
--- fresh root:
$ ls -la "$ROOT"
total 0
drwxrwxr-x 2 user user   40 Dec 27 12:14 .
drwxrwxr-x 5 user user 1180 Dec 27 12:14 ..
$ echo "--- files under root (expect none):"
--- files under root (expect none):
$ find "$ROOT" -type f | sort
$ echo "--- opencode.json present? (expect no):"
--- opencode.json present? (expect no):
$ ls "$ROOT/opencode.json" 2>&1 || true
ls: cannot access '/tmp/opencode/harness-e2e-fresh/opencode.json': No such file or directory
```

(The `find` line produced no output — the virgin root contained no files.)

### Step R3-4 — Install per the `instructions` field: create + byte-exact write

The installer (Appendix B, reconstructed verbatim) ran **without** `--approved`: with both
targets absent, no ask can arise. Per instructions step 3, each missing target's parent
directories were created and the `content` written byte-exact; per step 4 each write was
re-read from disk and sha256-verified.

Command:

```console
$ uv run --frozen python /tmp/opencode/harness-e2e-fresh-scripts/e2e_install.py --root /tmp/opencode/harness-e2e-fresh --bundle /tmp/opencode/harness-e2e-fresh-scripts/bundle-from-resource.json; echo "EXIT=$?"
```

Output (verbatim):

```console
root: /tmp/opencode/harness-e2e-fresh
entries: 2 (bundle order: sorted by .opencode/-relative path)
root top-level directories: (none)
entry agent/ste100-rewrite.md: target=/tmp/opencode/harness-e2e-fresh/agent/ste100-rewrite.md expected_sha256=4c8721a3d4a98c7394fe290af3809284d8249695a0ab86d91d8dc7aeab71fad6
  WRITE verified: re-read sha256=4c8721a3d4a98c7394fe290af3809284d8249695a0ab86d91d8dc7aeab71fad6 == expected
REPORT agent/ste100-rewrite.md: installed (byte-exact write; sha256 verified after write: 4c8721a3d4a98c7394fe290af3809284d8249695a0ab86d91d8dc7aeab71fad6)
entry skill/ste100-rewrite/SKILL.md: target=/tmp/opencode/harness-e2e-fresh/skill/ste100-rewrite/SKILL.md expected_sha256=7c730304771b42e18f4a7de22bd3a4054000abdfd7b38e982b0c3a71f3319e75
  WRITE verified: re-read sha256=7c730304771b42e18f4a7de22bd3a4054000abdfd7b38e982b0c3a71f3319e75 == expected
REPORT skill/ste100-rewrite/SKILL.md: installed (byte-exact write; sha256 verified after write: 7c730304771b42e18f4a7de22bd3a4054000abdfd7b38e982b0c3a71f3319e75)
step 6: opencode.json at root: exists=False -- not read, not written, not merged
EXIT=0
```

Result: both entries **installed** (exit 0); no ask, no skip, no overwrite — the virgin-root
path through the protocol. The plural-variant scan found no directories (`root top-level
directories: (none)`), so targets were plain `<root>/<path>`.

### Step R3-5 — Independent per-file sha256 re-verification

Outside the installer:

```console
$ ROOT=/tmp/opencode/harness-e2e-fresh
$ find "$ROOT" -type f | sort
/tmp/opencode/harness-e2e-fresh/agent/ste100-rewrite.md
/tmp/opencode/harness-e2e-fresh/skill/ste100-rewrite/SKILL.md
$ sha256sum "$ROOT/agent/ste100-rewrite.md" "$ROOT/skill/ste100-rewrite/SKILL.md"
4c8721a3d4a98c7394fe290af3809284d8249695a0ab86d91d8dc7aeab71fad6  /tmp/opencode/harness-e2e-fresh/agent/ste100-rewrite.md
7c730304771b42e18f4a7de22bd3a4054000abdfd7b38e982b0c3a71f3319e75  /tmp/opencode/harness-e2e-fresh/skill/ste100-rewrite/SKILL.md
$ ls -la "$ROOT"
total 0
drwxrwxr-x 4 user user   80 Dec 27 12:14 .
drwxrwxr-x 5 user user 1180 Dec 27 12:14 ..
drwxrwxr-x 2 user user   60 Dec 27 12:14 agent
drwxrwxr-x 3 user user   60 Dec 27 12:14 skill
```

Both on-disk sha256 values equal the fetched bundle entries' `sha256`. Byte-exactness re-check
against the fetched bundle content (same check as step 5 above):

```console
$ uv run --frozen python - <<'PY'   # independent byte-exactness re-check against the fetched bundle
import json, pathlib
payload = json.loads(pathlib.Path("/tmp/opencode/harness-e2e-fresh-scripts/bundle-from-resource.json").read_text(encoding="utf-8"))
root = pathlib.Path("/tmp/opencode/harness-e2e-fresh")
for entry in payload["files"]:
    installed = (root / entry["path"]).read_bytes()
    expected = entry["content"].encode("utf-8")
    print(f"{entry['path']}: byte-exact match vs bundle content: {installed == expected} ({len(installed)} bytes)")
    first = installed.decode("utf-8").splitlines()[0]
    print(f"  first line: {first[:100]}")
PY
agent/ste100-rewrite.md: byte-exact match vs bundle content: True (10996 bytes)
  first line: ---
skill/ste100-rewrite/SKILL.md: byte-exact match vs bundle content: True (35239 bytes)
  first line: ---
```

### Per-file report (run 3)

| File (relative to root) | Result | Reason / sha256 evidence |
|---|---|---|
| `agent/ste100-rewrite.md` | **installed** | Target absent → parent directories created, `content` written byte-exact (10,996 bytes); re-read sha256 `4c8721a3d4a98c7394fe290af3809284d8249695a0ab86d91d8dc7aeab71fad6` == bundle `sha256`; verified after write. |
| `skill/ste100-rewrite/SKILL.md` | **installed** | Target absent → parent directories created, `content` written byte-exact (35,239 bytes); re-read sha256 `7c730304771b42e18f4a7de22bd3a4054000abdfd7b38e982b0c3a71f3319e75` == bundle `sha256`; verified after write. |

Both files installed; nothing failed, skipped, or required an ask. `opencode.json` was never
read, written, or merged: the root listing (step R3-3) shows no such file, the installer's step
6 compliance line printed `exists=False -- not read, not written, not merged`, and the final
`ls -la` (step R3-5) confirms none was created.

### Cleanup (run 3)

```console
$ rm -rf /tmp/opencode/harness-e2e-fresh /tmp/opencode/harness-e2e-fresh-scripts
$ ls -la /tmp/opencode/ | grep -c harness-e2e-fresh || echo "0 residual harness-e2e-fresh entries"
0
0 residual harness-e2e-fresh entries
```

(`grep -c` found zero matching entries and exited 1, so the fallback echo ran; both lines
confirm nothing from this run remains under `/tmp/opencode/`.)

### Scope statement (run 3)

Run 3 modified exactly two files in the repository, both uncommitted: this fixture
(`tests/fixtures/harness-bundle/e2e-install-walkthrough.md` — append-only; runs 1/2 and the
appendices are byte-identical to before) and the plan README
(`.specmgr/feat/feat-3-agent-harness-bundle/README.md`, Progress update). No `.opencode/`
content, bundle, source, test, or config file was touched (the step R3-2 regeneration proved
byte-identical); the temp root and all scripts created outside the repo were removed after the
run. Nothing was committed or pushed.

`git status --porcelain` after cleanup:

```console
$ git status --porcelain
 M .specmgr/feat/feat-3-agent-harness-bundle/README.md
 M tests/fixtures/harness-bundle/e2e-install-walkthrough.md
```

### Deviation / observation log (run 3)

- The MCP-client route succeeded on the **first** invocation this time: the Appendix A script
  already used the mcp 2.0.0 pydantic snake_case fields (`server_info`, `mime_type`); the
  camelCase fumbles were specific to runs 1/2's early client attempts (see the log above).
- `serverInfo.version` is still empty in the initialize result — cosmetic only, as in runs 1/2.
- Generator console markers changed since runs 1/2 (ASCII-safe `Wrote N harness file(s)
  (X bytes) to PATH` summary, `warning:` prefix for stray/symlink warnings); noted at step
  R3-2 so the fixture stays internally coherent across the two transcript generations. The
  marker change is cosmetic — the bundle bytes are unchanged (`218ec7c4…` before and after).
- No deviation from the six install steps; no file outside the temp root, this fixture, and the
  plan README was modified.