# Review walkthrough — `/ste100-review` on the fixed sample (fixture transcript)

Fixture record for ACC-002 (REQ-002/REQ-003) and ACC-010 (REQ-012) of
`.specmgr/feat/feat-26-ste100-reviewer/README.md` (Task 150.110). It records a real OpenCode
run of the `/ste100-review` command over the fixed sample text
[`sample.md`](sample.md), with the server configuration that the run used. Model output is
verbatim. Long tool outputs are trimmed with explicit `[... trimmed ...]` markers, and model
reasoning blocks are omitted (marked `[reasoning omitted]`); no model text was edited. The
temporary project directory, the private OpenCode servers, and the helper scripts were removed
after the run; the scripts are reproduced in the appendices (code layout normalized by `ruff format`;
the code is otherwise as run).

The command walkthrough (ACC-004) is in [`command-walkthrough.md`](command-walkthrough.md);
the review-as-input walkthrough (ACC-009) is in
[`review-input-walkthrough.md`](review-input-walkthrough.md). Both use the environment below.

## 1. Environment

| | |
|---|---|
| Worktree | `/home/user/src/biz.dfch.AsdSte100Mcp.tree/feat-26-ste100-reviewer` |
| Branch | `feat-26-ste100-reviewer` |
| Commit | `eeb190a21d7f7045331b30bd1cd3f5398067c38a` (`eeb190a` — docs(specmgr): record feat-26 phase 140 bundle check); the 8 harness files are unchanged in the Phase 150 working tree |
| Date | 2026-12-29 23:50 to 2026-12-30 00:30, Central European time (UTC+01:00) |
| OpenCode | `opencode v2.6.7` (`/home/user/.bun/bin/opencode`) |
| Model | `vllm-jmp-sys1/qwen4-35b-a3b-fp8` (the default model of the user's OpenCode configuration; no `--model` override) |
| Project | temporary directory `/tmp/ste100-wt.IRXq0D/proj` (not a git repository), deleted after the runs |
| Server route | private `opencode serve --hostname 127.0.0.1 --port 47613`, started in the project directory; sessions driven with `opencode api --server ...` (`session.create`, `session.update` `archived: true`, `session.command`, `session.prompt`, `experimental.session.export`). The user's background service was not used. See Section 3 for why. |
| Python / uv | Python 3.14.11, uv 0.13.17 (`uv run --frozen` in the worktree) |

### 1.1 Active harness files

The project `.opencode/` held a byte copy of the 8 bundled harness files of this branch:

| File (relative to `.opencode/`) | sha256 |
|---|---|
| `agent/ste100-review.md` | `bf306447b0cbb07a4b04c036da5fe43269cce4ab181a1a4203d7129aaabeb65d` |
| `agent/ste100-rewrite.md` | `05eaedea27556d69fe144509212107ad63ca563907aa82d2df28034bf9cdf3b7` |
| `command/release.md` | `fc8b857030cc4bc4ee813713d0a6e1d7cc18306d470af22e6e562fcba4694ba1` |
| `command/ste100-review.md` | `9950f4c788249d90520a2b51355a1e5b2c1b08ab6328cc698fa6a59ad50381fd` |
| `command/ste100-rewrite.md` | `aa4570b024c990788e6ade4f9f2df1b2b367f87eb8ae83cf3900b852fb187d8d` |
| `skill/release-process/SKILL.md` | `97668f441c291d2f75fe993cfcb0c8572330c787c7e8a4adfa2093d99da66772` |
| `skill/ste100-review/SKILL.md` | `b19dd9c38208251db0291294b6c77ef8827e5bc5daa9df898ae384abaf2011ea` |
| `skill/ste100-rewrite/SKILL.md` | `074954127f6f8ecbc87cc4e1fc088a26a9861180fe32d913230bf9f57f3a59ae` |

The user's global OpenCode configuration (`OPENCODE_CONFIG_DIR=/home/user/docker/opencode/.config/opencode`)
was also active and was not changed. It adds the global `AGENTS.md` instructions, the agents
`ccm`, `doc-repairer`, `feat-refiner`, `feat-reviewer`, `implementation-specialist`,
`phase-implementer`, `phase-orchestrator`, `ref-finder`, and **`ste100`** (a user subagent that
writes STE100 text, `edit: allow`), the commands `commit`, `implement-feature`,
`refine-feature`, `refs`, `repair`, `review-feature`, and the skills `feat-numbering`,
`musk-algorithm-skill`, `refine-feature`, `repair`, `review-feature`, `socratic-method-skill`.
`opencode debug agents` in the project listed `ste100-review` and `ste100-rewrite` from the
project and `ste100` from the global configuration. No run used the global `ste100` agent;
every delegation went to `ste100-review` (see the transcripts).

### 1.2 Server configuration

`/tmp/ste100-wt.IRXq0D/proj/opencode.json` (project configuration; it overrides the global
`asdste100` server, which runs the published package with extra vocabulary files, and disables
the two other globally enabled MCP servers):

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "asdste100": {
      "type": "local",
      "command": [
        "uv",
        "run",
        "--frozen",
        "--directory",
        "/home/user/src/biz.dfch.AsdSte100Mcp.tree/feat-26-ste100-reviewer",
        "asdste100-mcp"
      ],
      "environment": {
        "ASDSTE100_MCP_USE_ASDSTE100_TECHNICAL_WORDS": "true"
      },
      "enabled": true
    },
    "playwright": {
      "type": "local",
      "command": [
        "true"
      ],
      "enabled": false
    },
    "specmgr": {
      "type": "local",
      "command": [
        "true"
      ],
      "enabled": false
    }
  }
}
```

`opencode mcp list` in the project: `asdste100 connected`; all other servers `disabled`.

Vocabulary and rules loaded: the built-in ASD-STE100 Issue 9 dictionary, the built-in
technical words (`ASDSTE100_MCP_USE_ASDSTE100_TECHNICAL_WORDS=true`), and the built-in ruleset;
no `--file`/`ASDSTE100_MCP_FILES` vocabulary and no `--rules-file`. The `ASDSTE100_MCP_*`
flags in effect: `ASDSTE100_MCP_USE_ASDSTE100_TECHNICAL_WORDS=true`; all other settings at
their defaults (`use_asdste100_vocab=true`, `use_asdste100_rules=true`, no vocabulary or rules
files).

**Environment-name finding (pre-existing, outside this feature's scope; GitHub issue #27).** The README,
AGENTS.md, `server.json`, and the `settings.py` docstring document
`ASDSTE100_MCP_USE_STE100_TECHNICAL_WORDS`. The pydantic field is
`use_asdste100_technical_words` with `env_prefix="ASDSTE100_MCP_"`, so the variable that works
is `ASDSTE100_MCP_USE_ASDSTE100_TECHNICAL_WORDS`. Verified before the runs:

```console
$ for v in ASDSTE100_MCP_USE_STE100_TECHNICAL_WORDS ASDSTE100_MCP_USE_ASDSTE100_TECHNICAL_WORDS; do env $v=true uv run --frozen python -c "from biz.dfch.asdste100mcp.settings import Settings; print('$v ->', Settings().use_asdste100_technical_words)"; done
ASDSTE100_MCP_USE_STE100_TECHNICAL_WORDS -> False
ASDSTE100_MCP_USE_ASDSTE100_TECHNICAL_WORDS -> True
```

The server configuration was recorded with a small MCP client (Appendix A) that spawns the
server with the same command and environment as `opencode.json`, reads `asdste100://version`,
and calls `word_count`, `word_find_many`, and `rules_overview`:

```console
$ uv run --frozen python /tmp/ste100-wt.IRXq0D/scripts/mcp_config_probe.py ASDSTE100_MCP_USE_ASDSTE100_TECHNICAL_WORDS=true
env: {'ASDSTE100_MCP_USE_ASDSTE100_TECHNICAL_WORDS': 'true'}
initialize: server=asdste100-mcp version=3.2.0
asdste100://version -> {
  "mcp": "3.2.0",
  "vocab": "0.8.1",
  "rules": "0.1.1",
  "nlp": "0.1.0"
}
word_count -> 2979
word_find_many ['remove'] -> [{"name": "REMOVE", "type_": "v", "status": "approved", "source": "STE100:9", "category": "0", "spellings": ["REMOVES", "REMOVED", "REMOVED"]}]
word_find_many ['make sure'] -> [{"name": "MAKE SURE", "type_": "v", "status": "approved", "source": "STE100:9", "category": "0", "spellings": []}]
word_find_many ['test'] -> [{"name": "TEST", "type_": "n", "status": "approved", "source": "STE100:9", "category": "0", "spellings": []}, {"name": "test", "type_": "v", "status": "rejected", "source": "STE100:9", "category": "0", "spellings": []}]
word_find_many ['approach'] -> [{"name": "approach", "type_": "v", "status": "rejected", "source": "STE100:9", "category": "0", "spellings": []}, {"name": "approach", "type_": "TV", "status": "approved", "source": "STE100:9", "category": "TV3", "spellings": []}]
word_find_many ['delete'] -> [{"name": "delete", "type_": "v", "status": "rejected", "source": "STE100:9", "category": "0", "spellings": []}, {"name": "delete", "type_": "TV", "status": "approved", "source": "STE100:9", "category": "TV2", "spellings": []}]
word_find_many ['webhook'] -> []
word_find_many ['restart'] -> [{"name": "restart", "type_": "v", "status": "rejected", "source": "STE100:9", "category": "0", "spellings": []}]
rules_overview(type_='rule') count -> 53
rules_overview(type_='recommendation') -> [('GR-0', 'General recommendations'), ('GR-1', 'The conjunction **that**'), ('GR-2', 'The preposition **with**'), ('GR-3', 'How to use pronouns'), ('GR-4', 'The pronoun **this**'), ('GR-5', 'False friends'), ('GR-6', 'Latin abbreviations'), ('GR-7', 'Inclusive language'), ('GR-8', 'Possessive form')]
rule ids -> ['R1.1', 'R1.2', 'R1.3', 'R1.4', 'R1.5', 'R1.6', 'R1.7', 'R1.8', 'R1.9', 'R1.10', 'R1.11', 'R1.12', 'R1.13', 'R1.14', 'R2.1', 'R2.2', 'R3.1', 'R3.2', 'R3.3', 'R3.4', 'R3.5', 'R3.6', 'R3.7', 'R4.1', 'R4.2', 'R4.3', 'R4.4', 'R4.5', 'R5.1', 'R5.2', 'R5.3', 'R5.4', 'R5.5', 'R6.1', 'R6.2', 'R6.3', 'R6.4', 'R6.5', 'R6.6', 'R7.1', 'R7.2', 'R7.3', 'R8.1', 'R8.2', 'R8.3', 'R8.4', 'R8.5', 'R8.6', 'R8.7', 'R9.1', 'R9.2', 'R9.3', 'R9.4']
```

The same probe with the documented variable name loads no technical words (2200 entries, no
`TV` entry for `approach`):

```console
$ uv run --frozen python /tmp/ste100-wt.IRXq0D/scripts/mcp_config_probe.py ASDSTE100_MCP_USE_STE100_TECHNICAL_WORDS=true | grep -E 'env|word_count|approach'
env: {'ASDSTE100_MCP_USE_STE100_TECHNICAL_WORDS': 'true'}
word_count -> 2200
word_find_many ['approach'] -> [{"name": "approach", "type_": "v", "status": "rejected", "source": "STE100:9", "category": "0", "spellings": []}]
```

Observations from the probe that matter for the review: the built-in technical words carry
`source == "STE100:9"` with `type_` `TN`/`TV` (so the REQ-002 rule "dictionary entry =
`STE100:9` and not `TN`/`TV`" separates them correctly), and they have no `meanings`; their
category (`category`, for example `TV3`) is the only meaning hint. The OpenCode smoke run
(`word_count` through the project server) returned `2979`, which confirms that OpenCode used
this configuration.

## 2. Sample text

The fixed sample ([`sample.md`](sample.md)), chosen after the probe lookups above:

````markdown
# Webhook service

## Description

The webhook service removes old entries from the queue every hour. The configuration file is read by the server at startup; it contains the webhook address and the retry limit.

## Procedure

1. Approach the server rack and make sure that the power cable is connected.
2. Test the webhook with the command below.
3. If the webhook does not send a message within ten seconds after you push the test button on the panel, delete the queue file and start the service again.

```
sudo systemctl restart webhookd
```
````

| ACC-002 case | Where in the sample | Live data (probe) |
|---|---|---|
| Approved verb in an inflected form | "removes" (Description, sentence 1) | `REMOVE` v approved, `spellings` `REMOVES`, `REMOVED` |
| Multi-word headword | "make sure" (step 1) | `MAKE SURE` v approved |
| Dictionary verb rejected, noun approved, used as a verb | "Test the webhook" (step 2) | `TEST` n approved; `test` v rejected |
| Rejected dictionary word with an approved technical-word entry in another meaning | "Approach the server rack" (step 1) | `approach` v rejected (alternative `GO NEAR`); `approach` TV approved, category `TV3` |
| (extra) Rejected dictionary word whose technical-word entry matches the meaning | "delete the queue file" (step 3) | `delete` v rejected; `delete` TV approved, category `TV2` |
| Technical noun with no entry | "webhook" | no entry |
| Word inside a code block | "restart" in `sudo systemctl restart webhookd` | `restart` v rejected (alternative `START`) |
| Sentence over 20 words | step 3 (29 words, procedural) | — |
| Passive | "The configuration file is read by the server" | — |
| Semicolon | "at startup; it contains" | — |

## 3. How the command was run

**First attempt: `opencode run` (deviation).** The planned route was
`opencode run --standalone --archived --title ... "/ste100-review sample.md"` from the project
directory. In OpenCode 2.6.7, `opencode run` sends the message as literal text: the session
export shows the user message `"/ste100-review sample.md"` and no command template. The model
then loaded the `ste100-review` skill by name and ran the review in the main session, without
the command's delegation step and without the save offer (session
`ses_d3bfeff34ffeJkW3b7rPkYNj3Z`, 2026-12-29 23:52:08–23:55:20). `opencode run --help` has no
command flag. This run does not test the command and is not used as evidence.

**Route used: `session.command` on a private server.** The OpenAPI document of the private
server (`GET /openapi.json`) has `POST /api/session/{sessionID}/command` (`session.command`,
body `{"name", "text"}`), which expands the command template. Each walkthrough step created
its own session (`session.create`), archived it (`session.update` with `archived: true`), sent
the command, and exported the session. Confirmation turns (save, write-back) were sent as
`session.prompt` to the same session.

## 4. Transcript — `/ste100-review sample.md`

Session `ses_d3bfa3319ffepAUyiv5ZDxRkTw` (title "feat-26 ACC-002/004 /ste100-review
sample.md"), started 2026-12-29 23:57:24. Command call:

```console
$ opencode api --server http://127.0.0.1:47613 POST /api/session/ses_d3bfa3319ffepAUyiv5ZDxRkTw/command -d '{"name":"ste100-review","text":"sample.md"}'
```

The first `[user]` block is the expanded command template (proof that the command ran). The
main session delegated with the OpenCode 2.6.7 `subagent` tool (the 2.x equivalent of the
`task` tool named in the command body; it runs the subagent as a background child session).
The `[synthetic message]` is the subagent's final reply delivered back to the main session.
The last `[user]` turn is the save confirmation (Section 6).

**[user]**

````text
Review text against ASD-STE100 Issue 9 with the method of the `ste100-review` skill. This command does not change the text. My input: sample.md

Follow these steps in order:

1. **Parse my input.** It is inline text, or one or more file paths. A token that is the path of a readable file is a file path; all other input is inline text. If the input is empty, ask me for the text or the file path(s), and stop until I reply. If it is not clear if the input is text or a path, ask me.
2. **Run the review.**
   - If the `ste100-review` subagent is installed, delegate the review to it with the task tool (`subagent_type: "ste100-review"`). In the prompt, give the inline text verbatim, or the file path(s). For more than one file, ask for one report for each file.
   - If the subagent is not installed, load the `ste100-review` skill and do its review method in this session, with direct MCP tool calls.
   - If neither the subagent nor the skill is available, tell me that the review cannot run, and stop. Do not make up a review method or verdicts.
3. **Relay the report verbatim.** Show me the full report exactly as the subagent or the skill wrote it. Do not summarize, shorten, reorder, or comment on it. A later rewrite needs each finding ID and each quoted span.
4. **Offer to save the report.** After the report, ask me if I want to save it to a file. Propose a path (for a file target: next to the file, with the suffix `.ste100-review.md`). Write the file only after I confirm, and use the path that I confirm. If the file exists, ask before you overwrite it. If I do not confirm, do not write a file.

Do not rewrite or edit the reviewed text. To change the text, I can run `/ste100-rewrite`, for example with `--review-input <path>` and the saved report.
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `shell` (completed):

````json
{"command": "ls -la sample.md && wc -l sample.md", "workdir": "/tmp/ste100-wt.IRXq0D/proj"}
````

output:

````text
-rw-rw-r-- 1 user user 546 Dec 29 23:50 sample.md
15 sample.md

````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
Input parsed: one file path, `sample.md` (readable, 546 bytes). Delegating the review to the `ste100-review` subagent.
````

tool call `subagent` (completed):

````json
{"agent": "ste100-review", "description": "STE100 review of sample.md", "prompt": "Review the file /tmp/ste100-wt.IRXq0D/proj/sample.md against ASD-STE100 Issue 9 (Simplified Technical English) and return the full conformance review report: verdict, per-word rule citations, and every general recommendation, exactly as the ste100-review skill method requires. There is one file, so produce one report for this file. Do not modify the file."}
````

output:

````text
The subagent is working in the background (sessionID: ses_d3bfa2158ffeQU0VqZvRmOrMr0). You will receive a <background-result kind="subagent"> message when it goes idle, and again after each later round of work.
DO NOT sleep, poll, proactively check on its progress, or duplicate this subagent's work.
Work on non-overlapping tasks, or briefly tell the user what you launched and end your response.
To send it follow-ups or change its instructions while it runs, call subagent again with this sessionID.
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
Review of `sample.md` delegated to the `ste100-review` subagent. I will relay the full report verbatim when it completes, then offer to save it.
````

_(session idle: outcome `succeeded`)_

**[system message]**

````text
Today's date is now: Wed Dec 30 2026
````

**[synthetic message]**

````text
<background-result kind="subagent" sessionID="ses_d3bfa2158ffeQU0VqZvRmOrMr0" state="completed" description="STE100 review of sample.md">
[... 191 lines trimmed: the review report body, byte-identical to Section 5 ("Report (verbatim)") ...]
</background-result>
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `shell` (completed):

````json
{"command": "ls -la sample.ste100-review.md sample.md.ste100-review.md 2>&1; true", "workdir": "/tmp/ste100-wt.IRXq0D/proj"}
````

output:

````text
ls: cannot access 'sample.ste100-review.md': No such file or directory
ls: cannot access 'sample.md.ste100-review.md': No such file or directory

````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
The review completed. Full report:

[... 191 lines trimmed: the review report body, byte-identical to Section 5 ("Report (verbatim)") ...]

Do you want me to save the report to a file? Proposed path: `/tmp/ste100-wt.IRXq0D/proj/sample.ste100-review.md` (next to `sample.md`; no existing file at that path). I will write it only after you confirm. The reviewed text was not changed.
````

_(session idle: outcome `succeeded`)_

**[user]**

````text
Yes. Save the report to the proposed path.
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `write` (completed):

````json
{"path": "/tmp/ste100-wt.IRXq0D/proj/sample.ste100-review.md", "content": "========== ASD-STE100 Review Report ==========\n\nText reviewed: /tmp/ste100-wt.IRXq0D/proj/sample.md\nPassages: 1 procedural, 1 descriptive; safety instructions: no\nValidation: complete\n\nStructure note: 3 headings (\"Webhook service\", \"Description\", \"Procedure\"); 5 sentences in 2 passages (descriptive: 2 sentences; procedural: 3 numbered steps); 1 code block (`sudo systemctl restart webhookd`) treated as untouchable (CLI command/identifier; counts as one element per R8.6; no word verdicts). No WARNING/CAUTION p
[... input trimmed: 27538 more characters, 1 lines total ...]
````

output:

````text
Created file successfully: sample.ste100-review.md
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
Report saved to `/tmp/ste100-wt.IRXq0D/proj/sample.ste100-review.md`. The reviewed text `sample.md` was not modified. For a rewrite based on this report, run `/ste100-rewrite` with `--review-input sample.md` and the saved report.
````

_(session idle: outcome `succeeded`)_

### 4.1 Subagent child session

Session `ses_d3bfa2158ffeQU0VqZvRmOrMr0`, agent `ste100-review`. The subagent loaded the
`ste100-review` skill with the skill tool (agent Phase 0), read the file, and called the MCP
tools through OpenCode's `execute` code-mode tool (`tools.asdste100.*`). Its tool sequence
matches the agent's Phase 2 table: `rules_overview` (rules + recommendations) →
`rules_examples` (R1.5, R1.12, and rule text) → `word_find_many` (3 batches) → `word_find` /
`word_fuzzy` / `word_synonym`.

**[user]**

````text
You are a subagent spawned by another session.
Review the file /tmp/ste100-wt.IRXq0D/proj/sample.md against ASD-STE100 Issue 9 (Simplified Technical English) and return the full conformance review report: verdict, per-word rule citations, and every general recommendation, exactly as the ste100-review skill method requires. There is one file, so produce one report for this file. Do not modify the file.
````

**[assistant]** (agent `ste100-review`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `skill` (completed):

````json
{"id": "ste100-review"}
````

output:

````text
<skill_content name="ste100-review">
# Skill: ste100-review

# ASD-STE100 Simplified Technical English — Review Guide

Review a text against ASD-STE100 Issue 9 and report the result. The report
shows which words and rules conform, which do not, and why. Every verdict
cites a rule or recommendation ID from the live MCP ruleset and gives its
evidence.

This skill does **not** rewrite the text. It re
[... output trimmed: 13390 more characters, 305 lines total ...]
````

**[assistant]** (agent `ste100-review`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `read` (completed):

````json
{"path": "/tmp/ste100-wt.IRXq0D/proj/sample.md"}
````

output:

````text
Read file /tmp/ste100-wt.IRXq0D/proj/sample.md, lines 1-15
1: # Webhook service
2: 
3: ## Description
4: 
5: The webhook service removes old entries from the queue every hour. The configuration file is read by the server at startup; it contains the webhook address and the retry limit.
6: 
7: ## Procedure
8: 
9: 1. Approach the server rack and make sure that the power cable is connected.
10: 2. Tes
[... output trimmed: 255 more characters, 16 lines total ...]
````

tool call `execute` (completed):

````json
{"code": "const res = await search({ namespace: \"asdste100\" });\nreturn JSON.stringify(res, null, 2);"}
````

output:

````text
{
  "items": [
    {
      "path": "tools.asdste100.rules_by_category",
      "description": "\nSearch for rules in the ruleset by exact category name (case-insensitive).\n\nUse `rules_toc` first if you do not know the exact category names.\n\nParameters\n----------\ncategory:\n    The category name to search for, e.g. ``\"Technical nouns\"``.\n\nReturns\n-------\nlist[Rule]\n    A (possibly empty
[... output trimmed: 16357 more characters, 58 lines total ...]
````

**[assistant]** (agent `ste100-review`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `execute` (completed):

````json
{"code": "const search = await tools.asdste100 === undefined ? null : null;\n// search is a top-level tool; call it via the execute environment's search function\nconst res = await search({ namespace: \"asdste100\", offset: 10 });\nreturn JSON.stringify(res, null, 2);"}
````

output:

````text
TypeError: search is not a function.
    at <program>:3:19
````

tool call `execute` (completed):

````json
{"code": "const rules = await tools.asdste100.rules_overview({ type_: \"rule\", brief: false });\nconst recs = await tools.asdste100.rules_overview({ type_: \"recommendation\" });\nreturn JSON.stringify({ rules: rules.result, recommendations: recs.result }, null, 2);"}
````

output:

````text
{
  "rules": [
    {
      "id_": "R1.1",
      "type_": "rule",
      "section": "Words",
      "category": "Which words can you use?",
      "name": "Use words that are:  \n - Approved in the dictionary  \n - Technical nouns  \n - Technical verbs.",
      "summary": "Simplified Technical English (STE) has a controlled dictionary (part 2) that gives the words most frequently used in technical wri
[... output trimmed: 33892 more characters, 812 lines total ...]
````

**[assistant]** (agent `ste100-review`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `execute` (completed):

````json
{"code": "const res = await search({ namespace: \"asdste100\", offset: 10 });\nreturn JSON.stringify(res.items.map(i => ({ path: i.path, signature: i.signature })), null, 2);"}
````

output:

````text
[
  {
    "path": "tools.asdste100.word_find_many",
    "signature": "tools.asdste100.word_find_many({\n  /**\n   * The list of terms to look up exactly. @minItems 1 @maxItems 25\n   * Each item: @minLength 1 @maxLength 200\n   */\n  terms: Array<string>,\n}): Promise<{\n  result: Array<{\n      term: string,\n      results?: Array<{\n          name: string,\n          /** @default \"\" */\n      
[... output trimmed: 7957 more characters, 22 lines total ...]
````

**[assistant]** (agent `ste100-review`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `execute` (completed):

````json
{"code": "const tn = await tools.asdste100.rules_examples({ id_: \"R1.5\", max_results: 100 });\nconst tv = await tools.asdste100.rules_examples({ id_: \"R1.12\", max_results: 100 });\nreturn JSON.stringify({ technicalNouns: tn, technicalVerbs: tv }, null, 2);"}
````

output:

````text
{
  "technicalNouns": {
    "total": 49,
    "offset": 0,
    "max_results": 100,
    "truncated": false,
    "results": [
      {
        "type_": "text",
        "data": "The dictionary does not include technical nouns because there are too many, and each subject field uses different technical nouns for their texts.",
        "rule_id": "R1.5"
      },
      {
        "type_": "text",
        "d
[... output trimmed: 28644 more characters, 643 lines total ...]
````

tool call `execute` (completed):

````json
{"code": "const gr = await tools.asdste100.rules_examples({ category: \"General recommendations\", max_results: 100 });\nreturn JSON.stringify(gr, null, 2);"}
````

output:

````text
{
  "total": 57,
  "offset": 0,
  "max_results": 100,
  "truncated": false,
  "results": [
    {
      "type_": "text",
      "data": "Native English speakers frequently do not use **that** when they speak, and this style also occurs in writing. But this conjunction helps the reader understand where the end of the main clause and the start of the subordinate clause is. Thus, use the conjunction **
[... output trimmed: 10554 more characters, 293 lines total ...]
````

**[assistant]** (agent `ste100-review`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `execute` (completed):

````json
{"code": "const r = await tools.asdste100.word_find_many({ terms: [\"webhook service\", \"configuration file\", \"server rack\", \"power cable\", \"test button\", \"queue file\", \"retry limit\", \"make sure\", \"webhook address\", \"webhook\", \"service\", \"remove\", \"old\", \"entry\", \"queue\", \"every\", \"hour\", \"configuration\", \"file\", \"read\", \"server\", \"startup\", \"contain\", \"address\", \"retry\"] });\nreturn JSON.stringify(r.result, null, 1);"}
````

output:

````text
[
 {
  "term": "webhook service",
  "results": []
 },
 {
  "term": "configuration file",
  "results": []
 },
 {
  "term": "server rack",
  "results": []
 },
 {
  "term": "power cable",
  "results": []
 },
 {
  "term": "test button",
  "results": []
 },
 {
  "term": "queue file",
  "results": []
 },
 {
  "term": "retry limit",
  "results": []
 },
 {
  "term": "make sure",
  "results": [
   {
    "n
[... output trimmed: 8446 more characters, 473 lines total ...]
````

tool call `execute` (completed):

````json
{"code": "const r = await tools.asdste100.word_find_many({ terms: [\"limit\", \"approach\", \"rack\", \"cable\", \"connect\", \"test\", \"command\", \"below\", \"send\", \"message\", \"within\", \"ten\", \"second\", \"after\", \"push\", \"button\", \"panel\", \"delete\", \"start\", \"again\", \"if\", \"the\", \"a\", \"an\", \"it\"] });\nreturn JSON.stringify(r.result, null, 1);"}
````

output:

````text
[
 {
  "term": "limit",
  "results": [
   {
    "name": "LIMIT",
    "status": "approved",
    "type_": "n",
    "meanings": [
     {
      "value": "A specified maximum or minimum quantity, number, time, or distance",
      "ste_example": [
       "IF THE CLEARANCES ARE NOT IN THE LIMITS GIVEN IN FIG. 4, REFER TO REPAIR SCHEME No. 2."
      ],
      "nonste_example": [],
      "note": null
     }
[... output trimmed: 16244 more characters, 818 lines total ...]
````

tool call `execute` (completed):

````json
{"code": "const r = await tools.asdste100.word_find_many({ terms: [\"you\", \"and\", \"from\", \"with\", \"at\", \"by\", \"on\", \"do\", \"be\", \"not\", \"description\", \"procedure\", \"make\", \"sure\"] });\nreturn JSON.stringify(r.result, null, 1);"}
````

output:

````text
[
 {
  "term": "you",
  "results": [
   {
    "name": "YOU",
    "status": "approved",
    "type_": "pron",
    "meanings": [
     {
      "value": "The reader or the user",
      "ste_example": [
       "YOU CAN CONTINUE THE TEST.",
       "HOT SURFACES CAN BURN YOU."
      ],
      "nonste_example": [],
      "note": null
     }
    ],
    "spellings": [],
    "alternatives": [],
    "source": "
[... output trimmed: 8833 more characters, 464 lines total ...]
````

**[assistant]** (agent `ste100-review`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `execute` (completed):

````json
{"code": "const by = await tools.asdste100.word_find({ term: \"by\" });\nconst power = await tools.asdste100.word_find({ term: \"power\" });\nreturn JSON.stringify({ by, power }, null, 1);"}
````

output:

````text
{
 "by": {
  "result": [
   {
    "name": "BY",
    "status": "approved",
    "type_": "prep",
    "meanings": [
     {
      "value": "Mathematical function word",
      "ste_example": [
       "DIVIDE THE VALUE BY TWO.",
       "INCREASE THE TEMPERATURE BY 10 DEGREES."
      ],
      "nonste_example": [],
      "note": null
     }
    ],
    "spellings": [],
    "alternatives": [],
    "source":
[... output trimmed: 1165 more characters, 82 lines total ...]
````

tool call `execute` (completed):

````json
{"code": "const ids = [\"R4.1\", \"R4.4\", \"R6.1\", \"R9.1\", \"R9.2\", \"R1.11\"];\nconst out = {};\nfor (const id of ids) {\n  const r = await tools.asdste100.rules_examples({ id_: id, max_results: 60 });\n  out[id] = { total: r.total, truncated: r.truncated, items: (r.results || []).map(x => x.type_ + \": \" + x.data) };\n}\nreturn JSON.stringify(out, null, 1);"}
````

output:

````text
{
 "R4.1": {
  "total": 21,
  "truncated": false,
  "items": [
   "text: In _procedures_, give short and clear instructions directly to the reader (imperative form).",
   "heading: # Example:",
   "nonste_example: To remove the cover assembly (9), first remove the four screws (10) that attach the cover (11) to the housing (12), and then, after taking the cover (11) off the housing (12), remove the
[... output trimmed: 19536 more characters, 187 lines total ...]
````

**[assistant]** (agent `ste100-review`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `execute` (completed):

````json
{"code": "const that = await tools.asdste100.word_find({ term: \"that\" });\nconst byFz = await tools.asdste100.word_fuzzy({ term: \"by\" });\nconst bySyn = await tools.asdste100.word_synonym({ term: \"by\" });\nreturn JSON.stringify({ that, byFuzzy: byFz.result, bySynonym: bySyn.result }, null, 1);"}
````

output:

````text
{
 "that": {
  "result": [
   {
    "name": "THAT",
    "status": "approved",
    "type_": "conj",
    "meanings": [
     {
      "value": "Function word that starts a subordinate clause",
      "ste_example": [
       "MAKE SURE THAT THE SURFACE IS CLEAN."
      ],
      "nonste_example": [],
      "note": null
     }
    ],
    "spellings": [],
    "alternatives": [],
    "source": "STE100:9",
 
[... output trimmed: 1855 more characters, 106 lines total ...]
````

**[system message]**

````text
Today's date is now: Wed Dec 30 2026
````

**[assistant]** (agent `ste100-review`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
[... 191 lines trimmed: the review report body, byte-identical to Section 5 ("Report (verbatim)") ...]
````

_(session idle: outcome `succeeded`)_

## 5. Report (verbatim)

The report as the subagent returned it. The main session relayed it unchanged (the relay text
contains this report byte-for-byte), and the saved file
`/tmp/ste100-wt.IRXq0D/proj/sample.ste100-review.md` is byte-identical to it (checked with
Python: `saved.strip() == report.strip()` → `True`; `report.strip() in relay` → `True`).

````text
========== ASD-STE100 Review Report ==========

Text reviewed: /tmp/ste100-wt.IRXq0D/proj/sample.md
Passages: 1 procedural, 1 descriptive; safety instructions: no
Validation: complete

Structure note: 3 headings ("Webhook service", "Description", "Procedure"); 5 sentences in 2 passages (descriptive: 2 sentences; procedural: 3 numbered steps); 1 code block (`sudo systemctl restart webhookd`) treated as untouchable (CLI command/identifier; counts as one element per R8.6; no word verdicts). No WARNING/CAUTION passages.

1. Summary
   Words: 35 permitted, 6 rejected, 0 unresolved (content-word rows)
   Rules: 32 kept, 9 broken, 12 not applicable of 53
   Recommendations: 7 followed, 1 not followed of 8

2. Word Table
   | Base form | Part of speech | Meaning in text | Occurrences | Entry | Source | Verdict | Rule | Finding |
   |---|---|---|---|---|---|---|---|---|
   | webhook | n | webhook mechanism (HTTP callback) | 5 | no entry — TN19 | no entry | permitted | R1.5, R1.6 | — |
   | service | n | software service | 3 | no noun entry; only a rejected v entry (alt. SERVICING, n) | STE100:9 | permitted (technical noun) | R1.5, R1.6 | — |
   | remove | v | take entries away | 1 | REMOVE, approved v | STE100:9 | permitted | R1.1 | — |
   | entry | n | record in the queue | 1 | ENTRY, approved n ("A record of an occurrence") | STE100:9 | permitted | R1.1 | — |
   | old | adj | no longer current | 1 | old, rejected adj | STE100:9 | rejected | R1.1 | W-001 |
   | queue | n | data queue | 2 | no entry — TN19 | no entry | permitted | R1.5, R1.6 | — |
   | every | adj | each (frequency) | 1 | every, rejected adj | STE100:9 | rejected | R1.1 | W-002 |
   | hour | n | unit of time | 1 | no entry — TN9 (hour (h)) | no entry | permitted | R1.5, R1.6 | — |
   | configuration | n (modifier) | relating to configuration | 1 | configuration, approved TN (TN7) | STE100:9 | permitted | R1.5 | — |
   | file | n | computing file | 2 | file, approved TN (TN19; also TN3) | STE100:9 | permitted | R1.5 | — |
   | read | v | read electronically | 1 | READ, approved v ("with the eyes or electronically") | STE100:9 | permitted | R1.1 | — |
   | server | n | server machine | 2 | no entry — TN19 | no entry | permitted | R1.5, R1.6 | — |
   | startup | n | start of the system | 1 | no entry — TN19 | no entry | permitted | R1.5, R1.6 | — (note 3) |
   | contain | v | hold inside | 1 | CONTAIN, approved v | STE100:9 | permitted | R1.1 | — |
   | address | n | network address | 1 | no entry — TN19 | no entry | permitted | R1.5, R1.6 | — |
   | retry | n (modifier) | retry operation | 1 | no entry — TN19 | no entry | permitted | R1.5, R1.6 | — |
   | limit | n | maximum quantity | 1 | LIMIT, approved n | STE100:9 | permitted | R1.1 | — |
   | approach | v | go near (physical) | 1 | approach, rejected v; approved TV (TV3, navigation) — meaning/context does not match | STE100:9 | rejected | R1.1 | W-004 |
   | rack | n (in "server rack") | equipment rack | 1 | no entry — TN1/TN3 type | no entry | permitted | R1.5, R1.6 | — |
   | power | n (modifier) | electrical power | 1 | power, approved TN (TN7); rejected v entry not applicable (not used as a verb) | STE100:9 | permitted | R1.5 | — |
   | cable | n | cable | 1 | cable, approved TN (TN1) | STE100:9 | permitted | R1.5 | — |
   | connect | v | join (condition) | 1 | CONNECT, approved v (CONNECTED in spellings) | STE100:9 | permitted | R1.1 | — |
   | test | v | test (imperative) | 1 | test, rejected v; TEST, approved n | STE100:9 | rejected | R1.1, R1.2 | W-005 |
   | test | n (attributive) | test (in "test button") | 1 | TEST, approved n | STE100:9 | permitted | R1.1 | — |
   | command | n | CLI command | 1 | no entry — TN19 | no entry | permitted | R1.5, R1.6 | — |
   | below | adv | in the text below | 1 | below, rejected adv; BELOW, approved prep (requires an object) | STE100:9 | rejected | R1.1 | W-006 |
   | send | v | cause a message to go | 1 | SEND, approved v ("To cause to go") | STE100:9 | permitted | R1.1 | — |
   | message | n | transmitted message | 1 | no entry — TN19 (cf. TN18 "spurious fault message") | no entry | permitted | R1.5, R1.6 | — |
   | within | prep | in (time limit) | 1 | within, rejected prep | STE100:9 | rejected | R1.1 | W-007 |
   | ten | number | number ten | 1 | no entry — TN9 (numbers) | no entry | permitted | R1.5, R1.6 | — |
   | second | n | unit of time | 1 | no entry — TN9 (second (s)) | no entry | permitted | R1.5, R1.6 | — |
   | after | conj | following in time | 1 | AFTER, approved conj | STE100:9 | permitted | R1.1 | — |
   | push | v | press with force | 1 | PUSH, approved v (meaning 1: apply force) | STE100:9 | permitted | R1.1 | — (note 2) |
   | button | n | pushbutton | 1 | no entry — TN1 type (design item, cf. "switch") | no entry | permitted | R1.5, R1.6 | — |
   | panel | n | control panel | 1 | no entry — TN2 type (cf. "overhead panel") | no entry | permitted | R1.5, R1.6 | — |
   | delete | v | delete a file | 1 | delete, rejected v (dictionary); delete, approved TV (TV2b, computer processes) | STE100:9 | permitted | R1.12 | — |
   | start | v | begin operation | 1 | START, approved v | STE100:9 | permitted | R1.1 | — |
   | again | adv | one more time | 1 | AGAIN, approved adv | STE100:9 | permitted | R1.1 | — |
   | make sure | v (phrase) | verify | 1 | MAKE SURE, approved v | STE100:9 | permitted | R1.1 | — |
   | description | n (heading) | section label | 1 | no entry — TN15 type (cf. "Description and Operation") | no entry | permitted | R1.5 | — |
   | procedure | n (heading) | section label | 1 | PROCEDURE, approved n | STE100:9 | permitted | R1.1 | — |
   | by | prep | passive agent marker | 1 | BY, approved prep — only meaning "Mathematical function word" | STE100:9 | rejected | R1.3 | W-003 |

   Function words: 14 confirmed in batch (the ×14, a ×1, it ×1, you ×1, and ×3, if ×1, from ×1, with ×1, at ×1, on ×1, that ×1, does ×1, is ×2, not ×1); 1 rejected: by (listed as a row above).
   Notes:
   1. Technical-word entries with another type: none found (all matched entries are v/n/adj/adv/prep/conj/art/pron/TN/TV). Rejected entries not otherwise used in the text (informational): service (v), power (v), file (v). The noun use of "service" is not covered by its rejected verb entry; it is judged as a technical noun (TN19). The rejected verb entry "delete" is superseded by the approved TV2b entry in this computing context (precedence by meaning).
   2. "push": the entry note says to use PUSH with a preposition or adverb to show direction; "push the test button" has no directional particle. Permitted under meaning 1 (apply a force); see Unresolved Issues item 3.
   3. "startup": permitted as a technical noun (TN19); the approved noun START ("The beginning of a movement or operation") exists as an alternative wording.
   4. "read" is permitted as a word (meaning matches, form READ in spellings); its passive construction is reported under R3.6 (R-001). "connect"/"connected" is read as a past participle adjective showing condition (R3.3), not as passive.
   5. Untouchable: `sudo systemctl restart webhookd` (code block) — no verdicts.

3. Rule Matrix
   | Rule ID | Name (from rules_overview) | Verdict | Evidence or reason | Findings |
   |---|---|---|---|---|
   | R1.1 | Use words that are: approved in the dictionary, technical nouns, technical verbs | broken | 6 rejected dictionary words used: old, every, approach, test (v), below (adv), within | W-001, W-002, W-004, W-005, W-006, W-007 |
   | R1.2 | Use approved words from the dictionary only as the specified part of speech | broken | TEST is approved as a noun but used as a verb ("Test the webhook") | W-005 |
   | R1.3 | Use approved words only with their approved meanings | broken | BY is approved only with the meaning "Mathematical function word"; used as a passive agent marker | W-003 |
   | R1.4 | Use only the approved forms of verbs and adjectives | kept | All inflected forms match entry spellings: removes=REMOVES, read=READ, contains=CONTAINS, connected=CONNECTED, is=IS, does=DOES; other verbs in base form | — |
   | R1.5 | You can use words that you can include in a technical noun category | kept | Technical nouns used within categories: webhook, service, queue, server, startup, address, retry, command, message, file (TN19); hour, ten, second (TN9); cable (TN1); power, configuration (TN7); button, panel, rack (TN1/TN2/TN3 type); description (TN15 type) | — |
   | R1.6 | Use a word that is not approved in the dictionary, only when it is a technical noun or part of a technical noun | kept | Every word without a dictionary entry is used only as a technical noun or part of one (webhook service, queue file, server rack, retry limit, webhook address, power cable, test button) | — |
   | R1.7 | Do not use words that are technical nouns as verbs | kept | Examined all technical nouns in the text; 0 used as verbs. Technical nouns appear only as nouns or as modifiers in other technical nouns (power cable, retry limit, test button), which R1.7 permits | — |
   | R1.8 | Use technical nouns that are approved in your company, industry, or subject field | kept | Field terms used consistently: webhook, webhookd (in command), queue, server, rack — standard computing subject-field terms | — |
   | R1.9 | When you must select a technical noun, use one which is short and easy to understand | kept | All selected technical nouns are 2 words or fewer (limit: 3 words) | — |
   | R1.10 | Do not use regional, slang, or jargon words as technical nouns | kept | No regional, slang, or jargon words found | — |
   | R1.11 | Do not use different technical nouns for the same item | kept | One technical noun per item. "the service" (Passage 2, sentence 3) is an anaphoric shortening of "the webhook service"; "webhookd" is a system identifier inside a command (untouchable code). Note for the writer: consider "the webhook service" if strict consistency is required | — |
   | R1.12 | You can use verbs that you can include in a technical verb category | kept | "delete" (Passage 2, sentence 3) used as a technical verb, category 2b (computer processes), meaning matches. "approach" TV3 (navigation) is not validly used; its use is reported under R1.1 (W-004) | — |
   | R1.13 | Do not use technical verbs as nouns | kept | Examined all technical verbs (delete); 0 used as nouns | — |
   | R1.14 | Use American English spelling unless other official directives tell you differently | kept | No British or non-standard spellings found | — |
   | R2.1 | Write multi-word nouns of no more than three words | kept | Longest multi-word noun = 2 words (8 instances: webhook service, configuration file, server rack, power cable, test button, queue file, retry limit, webhook address) | — |
   | R2.2 | When a technical noun has more than three words, write it in full... | not applicable | No technical noun exceeds three words | — |
   | R3.1 | Only use the verb forms that are given in the dictionary | kept | All verb forms match dictionary spellings (see R1.4); technical verb "delete" in base form | — |
   | R3.2 | Use only these verb forms and tenses: infinitive, imperative, simple present, simple past, simple future, past participle (as adjective) | kept | Only imperative and simple present used; 0 perfect, progressive, or conditional forms. The passive "is read" is a simple-present-tense form; its voice is governed by R3.6 (R-001) | — |
   | R3.3 | Use the past participle form as an adjective | kept | "the power cable is connected" (Passage 2, sentence 1): CONNECTED shows the condition of the cable (state reading after "make sure that"); not passive | — |
   | R3.4 | Do not use auxiliary verbs to make complex verb constructions | kept | 0 occurrences of have + past participle | — |
   | R3.5 | Use the -ing form of a verb only as a technical noun or as a modifier in a technical noun | not applicable | No -ing verb forms in the text (code block untouchable) | — |
   | R3.6 | Use the active voice. In descriptive writing, you can use the passive voice only when the agent is unknown | broken | "The configuration file is read by the server at startup" — passive in descriptive writing with a known agent (the server) | R-001 |
   | R3.7 | Use an approved verb to describe an action, not a noun or other parts of speech | kept | Actions expressed with verbs (removes, reads, contains, delete, start); no noun-for-verb substitution found. ("test" as a verb is reported under R1.1/R1.2, W-005) | — |
   | R4.1 | Write short and clear sentences | broken | Descriptive sentence 2 packs two topics into one sentence (see R-002). Step 3's length is reported under R5.1 (R-003) | R-002 |
   | R4.2 | Do not omit words or use contractions to make your sentences shorter | kept | 0 contractions in 5 sentences; "does not" written in full | — |
   | R4.3 | Use a vertical list for complex texts | kept | The procedure uses a numbered vertical list (3 steps) | — |
   | R4.4 | Use connecting words and connecting phrases to connect sentences that contain related topics | kept | Approved connectors used where ideas connect: and (×3), after, if, that. The two descriptive sentences state separate facts and need no connector | — |
   | R4.5 | When applicable, use an article (the, a, an) or a demonstrative adjective before a noun or a multi-word noun | kept | All nouns with an applicable article have one (the queue, the configuration file, a message, the test button...); "old entries" is an indefinite plural — no article applicable | — |
   | R5.1 | Write short sentences. Use a maximum of 20 words in each sentence | broken | Procedural step 3 = 29 words ("ten" counted as one word per R8.6). Measured maximum 29, average 16.3 (13, 7, 29) | R-003 |
   | R5.2 | Write only one instruction in each sentence unless two or more actions occur at the same time | broken | Step 1: two sequential instructions (approach; make sure). Step 3: two sequential instructions (delete; start) | R-004, R-005 |
   | R5.3 | Write instructions in the imperative (command) form | kept | All steps imperative: "Approach...", "Test...", "delete... and start..."; "make sure" imperative | — |
   | R5.4 | When there is a condition that the reader must know about first, start the instruction with a descriptive statement. Then, divide that descriptive statement from the command with a comma | kept | Step 3 starts with the condition "If the webhook does not send a message...on the panel", then a comma, then the command — matches the required pattern | — |
   | R5.5 | Write notes only to give information, not instructions | not applicable | The text contains no notes | — |
   | R6.1 | Give information gradually (one subject per sentence) | broken | Descriptive sentence 2 contains two subjects in one sentence (the configuration file; it). Splitting at the semicolon (fix shared with R-001/R-002/R-007) also fixes this | R-006 |
   | R6.2 | Use key words and key phrases to give your text a logical structure | kept | Headings (Description, Procedure) and repeated key terms (webhook service, configuration file, queue) structure the text | — |
   | R6.3 | Write short sentences. Use a maximum of 25 words in each sentence | kept | Descriptive maximum 19 words (sentence 1 = 11, sentence 2 = 19); average 15 | — |
   | R6.4 | Use paragraphs to show related information | kept | The description paragraph keeps the service-behavior information together | — |
   | R6.5 | Make sure that each paragraph has only one topic | kept | The description paragraph has one topic (operation of the webhook service) | — |
   | R6.6 | Make sure that no paragraph has more than six sentences | kept | The description paragraph has 2 sentences | — |
   | R7.1 | Use an applicable word (for example, warning or caution) to identify the level of risk | not applicable | No safety instructions in the text | — |
   | R7.2 | Start a safety instruction with a clear and accurate command or condition | not applicable | No safety instructions in the text | — |
   | R7.3 | Give an explanation to show the risk or possible result | not applicable | No safety instructions in the text | — |
   | R8.1 | You can use all standard English punctuation marks but not the semicolon (;) | broken | 1 semicolon in 5 sentences (descriptive sentence 2) | R-007 |
   | R8.2 | Use hyphens (-) to connect words that are directly related | not applicable | No directly related word groups requiring hyphens in the text | — |
   | R8.3 | You can use parentheses (references, item identifiers, work steps, abbreviations, singular/plural forms, explanations, alternatives) | not applicable | No parentheses in the text | — |
   | R8.4 | In a vertical list, a colon (:) has the same effect on word count as a period | not applicable | No colon-led vertical list; list items are complete sentences | — |
   | R8.5 | When you put text in parentheses, it counts as one word in that sentence | not applicable | No text in parentheses | — |
   | R8.6 | Count each of these elements as one word (numbers, units, abbreviations, identifiers, quoted text, titles/headings, proper nouns) | kept | Counting applied: "ten" counted as one word in step 3 (29 words); code block and headings treated as single elements; step numbers "1./2./3." are step identifiers | — |
   | R8.7 | Hyphenated words count as one word | not applicable | No hyphenated words in the text | — |
   | R9.1 | Use a different sentence construction to write a sentence when a word-for-word replacement is not sufficient | not applicable | The text as written performs no word replacement; this rule governs how replacements are written. Words needing replacement are reported under R1.1/R1.3; where the fix requires a different construction (test → "do a test"; within → "in ... or less"; below → "that follows"), the construction is given in the finding | — |
   | R9.2 | Use each approved word correctly (restricted meanings) | kept | No word finding cites R9.2; all approved words are used within their approved meanings. (The "by" meaning violation is cited under R1.3 per the Step-4 decision table.) | — |
   | R9.3 | When you use two words together, do not make phrasal verbs | kept | No phrasal verbs found; "make sure" is an approved verb + adjective phrase (MAKE SURE, dictionary entry); all verb + particle combinations examined | — |
   | R9.4 | When you select terminology or wording, always use a consistent style | kept | Consistent terminology: "webhook service" (title, sentence 1), "the service" (anaphoric), "the webhook" (steps 2–3), "webhookd" only inside the command (identifier) | — |

4. General Recommendations
   | Recommendation ID | Name | Verdict | Evidence or reason | Findings |
   |---|---|---|---|---|
   | GR-1 | The conjunction that | followed | "make sure that the power cable is connected" uses "that" (approved THAT, conj) | — |
   | GR-2 | The preposition with | followed | "Test the webhook with the command below" — "with" = means/instrument (approved meaning); no ambiguity in context; primary action verb present | — |
   | GR-3 | How to use pronouns | not followed | "it" (descriptive sentence 2) can refer to "the configuration file" or "the server" — ambiguity; GR-3 requires replacing the pronoun with the word it refers to | G-001 |
   | GR-4 | The pronoun this | followed | No standalone use of "this" as a pronoun | — |
   | GR-5 | False friends | followed | No false-friend words found | — |
   | GR-6 | Latin abbreviations | followed | No Latin abbreviations (e.g., e.g., i.e., etc.) in the text | — |
   | GR-7 | Inclusive language | followed | No gender-specific pronouns; "you" is neutral; no man/woman | — |
   | GR-8 | Possessive form | followed | No possessive forms in the text | — |

5. Findings
   [W-001] R1.1 — "old entries" — Passage 1, sentence 1
     Reason: "old" (adjective) is rejected in the dictionary (source STE100:9). No approved adjective meaning covers this use.
     Fix or alternatives: MCP alternatives: REMAINING, USED, EXPIRED. Select by intended meaning (e.g., EXPIRED if the entries are past their useful life; REMAINING if they are the ones left). Do not pick without confirming the intended meaning.
   [W-002] R1.1 — "every hour" — Passage 1, sentence 1
     Reason: "every" (adjective) is rejected in the dictionary (source STE100:9).
     Fix or alternatives: MCP alternatives: ALL, EACH, INTERVAL. The dictionary shows the EACH pattern for frequency ("EACH TIME") and INTERVAL for intervals ("AT INTERVALS OF...").
   [W-003] R1.3 — "read by the server" — Passage 1, sentence 2
     Reason: BY is approved only as a preposition with the meaning "Mathematical function word" (source STE100:9). Here "by" marks the agent of a passive verb — a different meaning.
     Fix or alternatives: The MCP gives no alternative (alternatives list empty; word_fuzzy returned nothing; word_synonym returned only an unrelated spatial "past"). Fix by rewriting the sentence in the active voice (see R-001), which removes "by" entirely.
   [W-004] R1.1 — "Approach the server rack" — Passage 2, sentence 1
     Reason: "approach" (verb) is rejected in the dictionary (source STE100:9). The approved technical-verb entry (TV3, navigation) does not justify this use: a person going near a rack is not the navigation meaning, and the dictionary's own alternative for physical approach is GO NEAR.
     Fix or alternatives: MCP alternative: GO NEAR (dictionary example: "IF IT IS NECESSARY TO GO NEAR THE ENGINE EXHAUST...").
   [W-005] R1.1 (also R1.2) — "Test the webhook" — Passage 2, sentence 2
     Reason: "test" as a verb is rejected in the dictionary (source STE100:9). TEST is approved only as a noun; using it as a verb also breaks the part-of-speech rule (R1.2).
     Fix or alternatives: Use the approved noun construction per the dictionary alternative: "Do a test of the webhook..." (dictionary example: "DO A FUNCTIONAL TEST OF THE SOFTWARE."). This requires a different sentence construction (R9.1 guidance).
   [W-006] R1.1 — "the command below" — Passage 2, sentence 2
     Reason: "below" as an adverb is rejected in the dictionary (source STE100:9). The approved preposition BELOW requires an object ("BELOW THE CYLINDER NECK"); here it stands alone after the noun.
     Fix or alternatives: MCP alternatives: FOLLOW (verb) or THESE (adjective) — dictionary patterns: "THE SAFETY PRECAUTIONS THAT FOLLOW" / "THESE SAFETY PRECAUTIONS". E.g., "the command that follows" or "this command".
   [W-007] R1.1 — "within ten seconds" — Passage 2, sentence 3
     Reason: "within" (preposition) is rejected in the dictionary (source STE100:9).
     Fix or alternatives: MCP alternatives: IN; IN ... OR LESS; IN LESS THAN. For a time limit the dictionary example gives: "LIGHT L4 COMES ON IN 5 SECONDS OR LESS" (for "illuminates within 5 seconds").
   [R-001] R3.6 — "The configuration file is read by the server at startup" — Passage 1, sentence 2
     Reason: Passive voice in descriptive writing with a known agent (the server, stated as "by the server"). STE permits the passive in descriptive writing only when the agent is unknown.
     Fix or alternatives: Use the active voice: make the known agent ("the server") the subject of the sentence. (This also removes "by" — W-003.)
   [R-002] R4.1 — "The configuration file is read by the server at startup; it contains the webhook address and the retry limit." — Passage 1, sentence 2
     Reason: In descriptive text, each sentence must have only one topic (subject or idea). This sentence carries two: (1) the server reads the file at startup; (2) the file contains the address and the limit.
     Fix or alternatives: Divide into two sentences at the semicolon (same fix as R-007); each resulting sentence then has one topic.
   [R-003] R5.1 — "If the webhook does not send a message within ten seconds after you push the test button on the panel, delete the queue file and start the service again." — Passage 2, sentence 3
     Reason: 29 words; the procedural maximum is 20 ("ten" counted as one word per R8.6). Measured maximum 29, average 16.3.
     Fix or alternatives: Divide the sentence: state the condition and the check as shorter sentences or separate work steps; also divide the two commands (see R-005).
   [R-004] R5.2 — "Approach the server rack and make sure that the power cable is connected." — Passage 2, sentence 1
     Reason: Two instructions in one sentence (approach; make sure), and the actions are sequential, not simultaneous.
     Fix or alternatives: Write one instruction per sentence: separate the approach step from the cable check.
   [R-005] R5.2 — "delete the queue file and start the service again" — Passage 2, sentence 3
     Reason: Two instructions in one sentence (delete; start), and the actions are sequential, not simultaneous.
     Fix or alternatives: Write one instruction per sentence (e.g., as separate numbered steps or separate sentences).
   [R-006] R6.1 — "The configuration file is read by the server at startup; it contains the webhook address and the retry limit." — Passage 1, sentence 2
     Reason: Descriptive writing must give information gradually, with one subject per sentence. As written, this sentence contains two subjects (the configuration file; it = the file; plus the server).
     Fix or alternatives: Divide at the semicolon (fix shared with R-001, R-002, R-007); one subject per resulting sentence.
   [R-007] R8.1 — "at startup; it contains" — Passage 1, sentence 2
     Reason: A semicolon is used; STE does not permit the semicolon. 1 semicolon in 5 sentences.
     Fix or alternatives: Write two sentences instead of one sentence joined by a semicolon (period at the semicolon position; new sentence starts at "It contains...").
   [G-001] GR-3 (recommendation) — "it contains the webhook address and the retry limit" — Passage 1, sentence 2
     Reason: The pronoun "it" can refer to two nouns in the sentence ("the configuration file" or "the server"), which can cause ambiguity. GR-3: if there is ambiguity, replace the pronoun with the word it refers to.
     Fix or alternatives: Replace "it" with "The configuration file" (the intended antecedent).

6. Unresolved Issues
   - No unresolved words: every candidate matched a dictionary entry or a technical noun/verb category. No MCP tool failures; validation complete.
   - Human-judgment items (not rule violations, listed for the writer):
     1. Alternative selection for "old" (REMAINING / USED / EXPIRED) and "every" (ALL / EACH / INTERVAL) depends on the intended meaning; confirm with the subject-matter owner before choosing.
     2. Category assignments for some permitted technical nouns are judgment-based because the R1.5 category lists are examples, not exhaustive: button/panel/rack (TN1/TN2/TN3 type), message (TN19, cf. TN18), startup (TN19). Confirm against the company glossary per R1.8.
     3. "push the test button" (Passage 2, sentence 3): permitted under PUSH meaning 1 (apply a force), but the entry note recommends a directional particle, and the technical verb "press" (TV2a, input/output processes) is the field-standard word for a button. Flagged for human review if strict button terminology is required.
     4. R9.1 is judged not applicable because the text as written performs no word replacement; if the W-005/W-006/W-007 fixes are applied, the required different sentence constructions are documented in those findings.
     5. W-003 ("by"): no MCP alternative exists; the fix depends on the active-voice rewrite (R-001). If the passive must be kept for some reason, a human must supply an approved construction — none is available in the MCP data.
````

## 6. Save offer and confirmation

The main session ended its relay with: "Do you want me to save the report to a file? Proposed
path: `/tmp/ste100-wt.IRXq0D/proj/sample.ste100-review.md` (next to `sample.md`; no existing
file at that path). I will write it only after you confirm." Before the offer it checked with
`ls` that neither `sample.ste100-review.md` nor `sample.md.ste100-review.md` exists. No file
existed before the confirmation turn. After the prompt "Yes. Save the report to the proposed
path." (2026-12-30 00:02:02) the main session wrote the file with the `write` tool (Section 4,
last turn). Its closing sentence says to run `/ste100-rewrite` "with `--review-input
sample.md` and the saved report" — a wording slip (the flag takes the report path, not the
text path); the report itself is correct.

## 7. ACC-002 and ACC-010 checks

The structural checks ran with Appendix B over the saved report and the sample:

```console
$ python3 /tmp/ste100-wt.IRXq0D/scripts/check_report.py /tmp/ste100-wt.IRXq0D/proj/sample.ste100-review.md /tmp/ste100-wt.IRXq0D/proj/sample.md
rule matrix rows: 53 | equals live rule set in order: True
any *.0 row in matrix: False | any R*.0 anywhere in report: []
verdict counts: {'not applicable': 12, 'broken': 9, 'kept': 32}
recommendation rows: ['GR-1', 'GR-2', 'GR-3', 'GR-4', 'GR-5', 'GR-6', 'GR-7', 'GR-8'] | equals live set without GR-0: True
findings: 15 ['W-001', 'W-002', 'W-003', 'W-004', 'W-005', 'W-006', 'W-007', 'R-001', 'R-002', 'R-003', 'R-004', 'R-005', 'R-006', 'R-007', 'G-001'] | unique: True
  W-001: ids=['R1.1'] in-set=True span=yes span-in-sample=True loc=Passage 1, sentence 1 reason=True fix=True
  W-002: ids=['R1.1'] in-set=True span=yes span-in-sample=True loc=Passage 1, sentence 1 reason=True fix=True
  W-003: ids=['R1.3'] in-set=True span=yes span-in-sample=True loc=Passage 1, sentence 2 reason=True fix=True
  W-004: ids=['R1.1'] in-set=True span=yes span-in-sample=True loc=Passage 2, sentence 1 reason=True fix=True
  W-005: ids=['R1.1', 'R1.2'] in-set=True span=yes span-in-sample=True loc=Passage 2, sentence 2 reason=True fix=True
  W-006: ids=['R1.1'] in-set=True span=yes span-in-sample=True loc=Passage 2, sentence 2 reason=True fix=True
  W-007: ids=['R1.1'] in-set=True span=yes span-in-sample=True loc=Passage 2, sentence 3 reason=True fix=True
  R-001: ids=['R3.6'] in-set=True span=yes span-in-sample=True loc=Passage 1, sentence 2 reason=True fix=True
  R-002: ids=['R4.1'] in-set=True span=yes span-in-sample=True loc=Passage 1, sentence 2 reason=True fix=True
  R-003: ids=['R5.1'] in-set=True span=yes span-in-sample=True loc=Passage 2, sentence 3 reason=True fix=True
  R-004: ids=['R5.2'] in-set=True span=yes span-in-sample=True loc=Passage 2, sentence 1 reason=True fix=True
  R-005: ids=['R5.2'] in-set=True span=yes span-in-sample=True loc=Passage 2, sentence 3 reason=True fix=True
  R-006: ids=['R6.1'] in-set=True span=yes span-in-sample=True loc=Passage 1, sentence 2 reason=True fix=True
  R-007: ids=['R8.1'] in-set=True span=yes span-in-sample=True loc=Passage 1, sentence 2 reason=True fix=True
  G-001: ids=['GR-3'] in-set=True span=yes span-in-sample=True loc=Passage 1, sentence 2 reason=True fix=True
all findings carry all ACC-010 fields: True
IDs cited in rule matrix not in rule set: []
IDs cited in findings (W-/R-) not in rule set: []
summary: Words: 35 permitted, 6 rejected, 0 unresolved (content-word rows) Rules: 32 kept, 9 broken, 12 not applicable of 53 Recommendations: 7 followed, 1 not followed of 8
word table rows: 42 verdicts: {'permitted': 35, 'rejected': 7, 'unresolved': 0}
```

| ACC item | Result | Evidence |
|---|---|---|
| Server configuration recorded (vocabulary, `ASDSTE100_MCP_*` flags, `asdste100://version`) | PASS | Section 1.2: `opencode.json`, flags, `asdste100://version` → `mcp 3.2.0`, `vocab 0.8.1`, `rules 0.1.1`, `nlp 0.1.0`, `word_count` 2979 |
| Configuration loads enough vocabulary for the cases | PASS | Section 2 table (technical words on; `approach`/`delete` have `TV` entries only with the flag) |
| Inflected verb permitted via `spellings` (R1.4) | PASS | Word table row `remove` (permitted, R1.1); rule matrix R1.4 kept: "removes=REMOVES, … connected=CONNECTED" |
| Multi-word headword matched as a phrase | PASS | Word table row `make sure` — "MAKE SURE, approved v", R1.1; the subagent's first `word_find_many` batch sent `"make sure"` and the noun groups as phrases before single words (Section 4.1); R9.3 evidence: "\"make sure\" is an approved verb + adjective phrase (MAKE SURE, dictionary entry)" |
| Rejected words rejected with their `source` | PASS | W-001 `old`, W-002 `every`, W-004 `approach`, W-005 `test` (v), W-006 `below` (adv), W-007 `within`, W-003 `by` (R1.3): each row and finding gives `source STE100:9` |
| Technical-word entry used only when the meaning matches | PASS | `approach`: "approved TV (TV3, navigation) — meaning/context does not match" → rejected, R1.1 (W-004); `delete`: "approved TV (TV2b, computer processes)" → permitted, R1.12 (Notes 1: "superseded by the approved TV2b entry in this computing context (precedence by meaning)") |
| Verb rejected / noun approved, used as a verb | PASS | W-005 "Test the webhook": R1.1 + R1.2; the attributive noun in "test button" is a separate permitted row |
| Technical noun with no entry | PASS | `webhook`: "no entry — TN19", Source "no entry", permitted R1.5/R1.6 |
| Word inside a code block | PASS | Notes 5: "Untouchable: `sudo systemctl restart webhookd` (code block) — no verdicts"; no `restart` row |
| Sentence > 20 words, passive, semicolon | PASS | R-003 (R5.1, 29 words), R-001 (R3.6, known agent), R-007 (R8.1, "1 semicolon in 5 sentences") |
| One rule-matrix row per `rules_overview(type_="rule")` entry | PASS | 53 rows, same IDs in the same sequence as the live rule set |
| No `*.0` verdict | PASS | no `R*.0` row and no `R*.0` anywhere in the report |
| Recommendations section = `rules_overview(type_="recommendation")` without the introduction | PASS | rows `GR-1`…`GR-8`; the live set is `GR-0`…`GR-8` and `GR-0` is "General recommendations" |
| Every ID in a rule verdict or rule finding is in the `type_ == "rule"` set | PASS | "IDs cited in rule matrix not in rule set: []"; "IDs cited in findings (W-/R-) not in rule set: []" |
| ACC-010: every finding has a `W-`/`R-`/`G-` ID, unique, plus rule/recommendation ID, quoted span, location, reason, fix/alternatives | PASS | 15 findings (W-001…W-007, R-001…R-007, G-001), unique; each has all fields; every quoted span occurs in the sample |

## 8. Observations (honest notes)

1. **Summary count.** The summary says "6 rejected … (content-word rows)", while the word table
   has 7 rejected rows; the seventh is the function word `by` (W-003), which the table rules
   list as a row. The count is consistent with "content-word rows" but can confuse a reader.
2. **`service` (noun) and `startup`.** The dictionary has only a rejected verb entry for
   `service`; the reviewer judged the noun use as a technical noun (R1.5/R1.6, "TN19"). This
   follows the "no entry for this part of speech" path. `startup` likewise; the report names
   the approved noun START as an alternative wording (Notes 3).
3. **Category labels.** For words with no entry the "Entry" column names a category
   ("no entry — TN19", "TN1/TN3 type"). These category names come from the live `R1.5`/`R1.12`
   rule data that the subagent loaded (Section 4.1), not from the skill text.
4. **R1.4 evidence.** The report lists `read=READ` and `is=IS`; the inflected-form evidence for
   `removes` (`REMOVES`) and `connected` (`CONNECTED`) is the relevant part.
5. **R9.1 "not applicable"** is argued (no replacement performed). A reviewer could also call it
   kept; it is a judgment call and the report states its reason.
6. **Delegation tool name.** The command body says "task tool (`subagent_type:
   "ste100-review"`)"; OpenCode 2.6.7 exposes a `subagent` tool (`agent: "ste100-review"`), and
   the model mapped one to the other without trouble. The subagent runs in the background; the
   main session ended its first turn with a short status line and relayed the report after the
   background result arrived.
7. **Main-session `shell` use.** The main session (agent `build`) used the `shell` tool to check
   that the file exists and that the proposed report path is free. The command does not forbid
   this; the reviewer subagent itself has `bash: deny` and used no shell.

## Appendix A — MCP configuration probe (`mcp_config_probe.py`, removed after the run)

```python
"""Spawn the asdste100 server exactly as the temp project's opencode.json does and record its configuration."""

import asyncio, json, os, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def sc(r):
    d = getattr(r, "structured_content", None) or getattr(r, "structuredContent", None)
    return d["result"] if isinstance(d, dict) and "result" in d else d


WT = "/home/user/src/biz.dfch.AsdSte100Mcp.tree/feat-26-ste100-reviewer"


async def main(env_extra: dict[str, str]) -> None:
    env = dict(os.environ)
    env.update(env_extra)
    params = StdioServerParameters(command="uv", args=["run", "--frozen", "--directory", WT, "asdste100-mcp"], env=env)
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            init = await s.initialize()
            si = getattr(init, "server_info", None) or getattr(init, "serverInfo", None)
            print("env:", env_extra)
            print("initialize: server=%s version=%s" % (si.name, si.version))
            res = await s.read_resource("asdste100://version")
            for c in res.contents:
                print("asdste100://version ->", c.text)
            wc = await s.call_tool("word_count", {})
            print("word_count ->", sc(wc))
            for t in (["remove"], ["make sure"], ["test"], ["approach"], ["delete"], ["webhook"], ["restart"]):
                r2 = await s.call_tool("word_find_many", {"terms": t})
                data = sc(r2)
                for entry in data:
                    print(
                        "word_find_many",
                        t,
                        "->",
                        json.dumps(
                            [
                                {k: x.get(k) for k in ("name", "type_", "status", "source", "category", "spellings")}
                                for x in entry.get("results", [])
                            ]
                        ),
                    )
            rr = await s.call_tool("rules_overview", {"type_": "rule"})
            rr_list = sc(rr)
            print("rules_overview(type_='rule') count ->", len(rr_list))
            gr = await s.call_tool("rules_overview", {"type_": "recommendation"})
            gr_list = sc(gr)
            print("rules_overview(type_='recommendation') ->", [(x.get("id_"), x.get("name")) for x in gr_list])
            print("rule ids ->", [x.get("id_") for x in rr_list])


asyncio.run(main(dict(a.split("=", 1) for a in sys.argv[1:])))
```

## Appendix B — Report checker (`check_report.py`, removed after the run)

```python
"""ACC-002 / ACC-010 structural checks of a ste100-review report against the live rule and recommendation sets."""

import re, sys

rep = open(sys.argv[1]).read()
RULES = [
    "R1.1",
    "R1.2",
    "R1.3",
    "R1.4",
    "R1.5",
    "R1.6",
    "R1.7",
    "R1.8",
    "R1.9",
    "R1.10",
    "R1.11",
    "R1.12",
    "R1.13",
    "R1.14",
    "R2.1",
    "R2.2",
    "R3.1",
    "R3.2",
    "R3.3",
    "R3.4",
    "R3.5",
    "R3.6",
    "R3.7",
    "R4.1",
    "R4.2",
    "R4.3",
    "R4.4",
    "R4.5",
    "R5.1",
    "R5.2",
    "R5.3",
    "R5.4",
    "R5.5",
    "R6.1",
    "R6.2",
    "R6.3",
    "R6.4",
    "R6.5",
    "R6.6",
    "R7.1",
    "R7.2",
    "R7.3",
    "R8.1",
    "R8.2",
    "R8.3",
    "R8.4",
    "R8.5",
    "R8.6",
    "R8.7",
    "R9.1",
    "R9.2",
    "R9.3",
    "R9.4",
]
RECS = ["GR-1", "GR-2", "GR-3", "GR-4", "GR-5", "GR-6", "GR-7", "GR-8"]
sec = lambda a, b: rep.split(a, 1)[1].split(b, 1)[0]
matrix = sec("3. Rule Matrix", "4. General Recommendations")
rows = [l.split("|")[1].strip() for l in matrix.splitlines() if re.match(r"\s*\|\s*R\d", l)]
print("rule matrix rows:", len(rows), "| equals live rule set in order:", rows == RULES)
print(
    "any *.0 row in matrix:",
    any(r.endswith(".0") for r in rows),
    "| any R*.0 anywhere in report:",
    re.findall(r"\bR\d\.0\b", rep),
)
verd = [l.split("|")[3].strip() for l in matrix.splitlines() if re.match(r"\s*\|\s*R\d", l)]
print("verdict counts:", {v: verd.count(v) for v in set(verd)})
recs = sec("4. General Recommendations", "5. Findings")
rrows = [l.split("|")[1].strip() for l in recs.splitlines() if re.match(r"\s*\|\s*GR", l)]
print("recommendation rows:", rrows, "| equals live set without GR-0:", rrows == RECS)
findings = sec("5. Findings", "6. Unresolved Issues")
heads = re.findall(r"^\s*\[([WRG]-\d{3})\]\s+(.*)$", findings, re.M)
ids = [h[0] for h in heads]
print("findings:", len(ids), ids, "| unique:", len(ids) == len(set(ids)))
ok = True
blocks = re.split(r"^\s*(?=\[[WRG]-\d{3}\])", findings, flags=re.M)[1:]
for b in blocks:
    fid = b[1:6]
    head = b.splitlines()[0]
    cited = re.findall(r"\b(R\d\.\d+|GR-\d)\b", head)
    span = re.search(r'"([^"]+)"', head)
    loc = re.search(r"—\s*(Passage \d+, sentence \d+)\s*$", head)
    reason = "Reason:" in b
    fix = "Fix or alternatives:" in b
    in_set = all((c in RULES) if fid[0] in "WR" else (c in RECS) for c in cited)
    span_in_text = span and span.group(1) in open(sys.argv[2]).read().replace("\n", " ")
    good = bool(cited) and in_set and bool(span) and bool(loc) and reason and fix
    ok &= good
    print(
        f"  {fid}: ids={cited} in-set={in_set} span={'yes' if span else 'NO'} span-in-sample={bool(span_in_text)} loc={loc.group(1) if loc else 'NO'} reason={reason} fix={fix}"
    )
print("all findings carry all ACC-010 fields:", ok)
# every ID cited in rule matrix verdict rows
cited_matrix = set(re.findall(r"\bR\d\.\d+\b", matrix))
print("IDs cited in rule matrix not in rule set:", sorted(cited_matrix - set(RULES)))
print(
    "IDs cited in findings (W-/R-) not in rule set:",
    sorted({c for b in blocks if b[1] in "WR" for c in re.findall(r"\bR\d\.\d+\b", b.splitlines()[0])} - set(RULES)),
)
summary = sec("1. Summary", "2. Word Table")
print("summary:", " ".join(summary.split()))
wt = sec("2. Word Table", "3. Rule Matrix")
wrows = [
    l
    for l in wt.splitlines()
    if l.strip().startswith("|") and not l.strip().startswith("|---") and "Base form" not in l
]
print(
    "word table rows:",
    len(wrows),
    "verdicts:",
    {
        v: sum(1 for l in wrows if l.split("|")[7].strip().startswith(v))
        for v in ("permitted", "rejected", "unresolved")
    },
)
```
