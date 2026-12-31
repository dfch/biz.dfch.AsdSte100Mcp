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

## Re-run after technical-word precedence (2026-12-31)

The sections above are the historical record of the first run (2026-12-29). Their `delete`
verdict was later reversed by the 2026-12-30 06:33 decision ("prefer the approved dictionary
word"). That decision was then superseded by the 2026-12-31 08:43 decision (REQ-013). Commit
`137ebd8` (feat(harness): technical-word precedence over rejected dictionary words) replaced the
old rule in the `ste100-review` skill, the `ste100-rewrite` skill, and the `ste100-rewrite` agent
with three rules:

- **Technical noun.** A technical-noun entry whose meaning and category match the use takes
  precedence over the rejected dictionary word (R1.6/R1.8, category per R1.5).
- **Technical verb.** A technical-verb entry whose meaning and category match the use takes
  precedence (R1.12). If an approved dictionary verb gives the same instruction just as
  accurately, the review adds an informational R1.12 note that names that verb. The note is not
  a finding, and a rewrite does not change the word because of it.
- **No fit.** If the meaning, category, or context does not fit, the rejected dictionary entry
  decides (R1.1), and the dictionary alternative is the fix.

This section records the ACC-012 re-run of `/ste100-review` on the same [`sample.md`](sample.md)
with the same server configuration as Section 1.2. The rewrite half of the re-run (the saved
report fed into `/ste100-rewrite --review-input`) is in
[`review-input-walkthrough.md`](review-input-walkthrough.md), section "Re-run after
technical-word precedence (2026-12-31)". The transcripts are model output verbatim. Long tool outputs
are trimmed with explicit `[... trimmed ...]` markers, model reasoning blocks are omitted
(`[reasoning omitted]`), and repeated copies of the report body are replaced by a marker that
points to the verbatim report in R.5. The temporary project, the private server, and the
transcript renderer were removed after the run.

### R.1 Environment

| | |
|---|---|
| Worktree | `/home/user/src/biz.dfch.AsdSte100Mcp.tree/feat-26-ste100-reviewer` |
| Branch | `feat-26-ste100-reviewer` |
| Commit | `137ebd8` (feat(harness): technical-word precedence over rejected dictionary words) |
| Date | 2026-12-31 09:40 to 09:51, Central European time (UTC+01:00) |
| OpenCode | `opencode v2.6.7` |
| Model | `vllm-jmp-sys1/qwen4-35b-a3b-fp8` (the default model of the user's OpenCode configuration; no `--model` override) |
| Project | temporary directory `/tmp/ste100-p170.vWnJo3/proj` (not a git repository), deleted after the runs |
| Server route | private `opencode serve --hostname 127.0.0.1 --port 47619`, started in the project directory; driven with `opencode api --server ...` (`session.create`, `session.update` `archived: true`, `session.command`, `session.prompt`, `experimental.session.export`). This OpenCode build prints a per-start server password, and `opencode api` reads it from `OPENCODE_PASSWORD`. The user's background service and global configuration were not used or changed. |

Active harness files (byte copy of the 8 bundled files at `137ebd8`; the 3 files that changed for
REQ-013 are marked):

| File (relative to `.opencode/`) | sha256 |
|---|---|
| `agent/ste100-review.md` | `3a5dc816ef83bcfd110507fc66f0eafeca089db90fd0c095c3bfd2516fcd1d32` |
| `agent/ste100-rewrite.md` (changed) | `3243e125ee15492eaaaa642ccaf0792fe9903704d6f068a7a0ed1c8e352018d4` |
| `command/release.md` | `fc8b857030cc4bc4ee813713d0a6e1d7cc18306d470af22e6e562fcba4694ba1` |
| `command/ste100-review.md` | `97e2601baf7b3628ec0873b3a7e7fa978d02064ab6503359209029084c1ea8d2` |
| `command/ste100-rewrite.md` | `de2c12acf4cdda937f4123a0f8586057aa0a0143273cd266329957ffd54fb0bb` |
| `skill/release-process/SKILL.md` | `97668f441c291d2f75fe993cfcb0c8572330c787c7e8a4adfa2093d99da66772` |
| `skill/ste100-review/SKILL.md` (changed) | `e154d274c4c6770c6022e7595aacd96a20261ceba30196a6dd42fdc080e274ba` |
| `skill/ste100-rewrite/SKILL.md` (changed) | `7e813b63db6e1e22de2805c8bb36973092103e7e9eaf98c729a9373523cccef7` |

Server configuration: the same `opencode.json` as Section 1.2 (this branch's server through
`uv run --frozen --directory <worktree> asdste100-mcp` with
`ASDSTE100_MCP_USE_ASDSTE100_TECHNICAL_WORDS=true`; `playwright` and `specmgr` disabled).
`opencode mcp list` in the project: `asdste100 connected`. The documented name
`ASDSTE100_MCP_USE_STE100_TECHNICAL_WORDS` still has no effect (GitHub issue #27). The
probe of Section 1.2 was not repeated, because the server code did not change. The subagent's own
`word_find_many` call returned the same technical-word entries as the probe:

```json
{"term": "approach", "name": "approach", "type_": "v", "status": "rejected", "source": "STE100:9", "category": "0", "alternatives": ["GO NEAR"]}
{"term": "approach", "name": "approach", "type_": "TV", "status": "approved", "source": "STE100:9", "category": "TV3", "alternatives": []}
{"term": "delete", "name": "delete", "type_": "v", "status": "rejected", "source": "STE100:9", "category": "0", "alternatives": ["ERASE", "REMOVE"]}
{"term": "delete", "name": "delete", "type_": "TV", "status": "approved", "source": "STE100:9", "category": "TV2", "alternatives": []}
```

`sample.md` sha256: `3ac40a6cc64b0546912e9779c5a39c9b649ba3724c8d4d52192c3fc38af58523`
(unchanged by the run).

**Failed first attempt.** At 2026-12-31 08:46, a first attempt (temporary project
`/tmp/ste100-p170.eq5nHg`, session `ses_d34efb15fffejk355wEhJt3BrR`) failed on its first model turn with
`{"type": "provider.transport", "message": "ECONNREFUSED: Unable to connect. Is the computer able to access the url?"}`.
The default model endpoint `http://127.0.0.1:18082/v1` was down. That attempt produced no
model output and is not evidence. The run below started after the endpoint was available again.

### R.2 How the command was run

```console
$ opencode api --server http://127.0.0.1:47619 POST /api/session/ses_d34be0475ffeWiI1L5lwKDXjRZ/command -d '{"name":"ste100-review","text":"sample.md"}'
$ opencode api --server http://127.0.0.1:47619 POST /api/session/ses_d34be0475ffeWiI1L5lwKDXjRZ/prompt -d '{"text":"Yes. Save the report to the proposed path."}'
```

The main session delegated to the `ste100-review` subagent (child session
`ses_d34bde3baffeVaqe3MVMkcmYZE`), relayed the report, and offered to save it. The save was
confirmed, so the report could be the input of the rewrite run. The saved file
`sample.ste100-review.md` (190 lines, 28180 bytes) is byte-identical to the subagent's report
and to the report that the main session relayed (checked with a string comparison of the three).

### R.3 ACC-012 checks (review half)

| ACC-012 item | Result | Evidence (verbatim from R.5) |
|---|---|---|
| A technical verb with matching meaning and category is permitted under R1.12 | PASS | Word table: `delete` "permitted (technical verb; TV2 meaning and category fit the computing use, so it takes precedence over the rejected dictionary entry)", Rule `R1.12`, Finding "—"; rule matrix R1.12 **kept**: ""delete" is a permitted technical verb (category 2, computer processes and applications; meaning fits)" |
| The informational R1.12 note names the approved dictionary verb when it gives the same instruction | PASS | "Informational notes: R1.12 — "delete the queue file" — the approved dictionary verbs ERASE and REMOVE (alternatives of the rejected DELETE entry; ...) give the same instruction just as accurately. The technical-verb use stays permitted; a rewrite does not change the word because of this note. No finding ID." |
| The note is not a finding and not counted as rejected | PASS | No `W-` finding for `delete`; the findings are W-001 to W-007 (old, every, by, approach, test, below, within), R-001 to R-005; summary "7 rejected" = the 7 rejected word-table rows, without `delete` |
| A technical entry with a non-matching meaning is still rejected under R1.1 | PASS | `approach`: "rejected", Rule `R1.1`, W-004: "An approved technical-verb entry also exists (category TV3) ... the navigation use of "approach" ... does not fit this use — a person going near a server rack in a computing text. Per the precedence rules, when the technical entry's category or context does not fit, the rejected dictionary entry decides"; fix "GO NEAR" |
| The report shows the `source` for each verdict | PASS | `STE100:9` for both `delete` and `approach` rows |

Other checks from ACC-002 and ACC-010, repeated on this report: 53 rule-matrix rows, one for
each rule ID that `rules_overview(type_="rule")` returns, with no `*.0` row; recommendations GR-1
to GR-8 (the GR-0 introduction is left out); 12 findings with unique IDs in the `W-`/`R-`
format, each with a rule ID, a quoted span, a location, a reason, and a fix.

### R.4 Observations (honest notes)

1. **W-004 gives one more reason.** The W-004 reason uses the correct no-fit rule (category TV3,
   navigation, does not fit the context). It then adds: "R1.12 also requires an approved
   dictionary verb when it gives the instruction just as accurately, and GO NEAR does." Under
   REQ-013 that sentence is informational only. Here it supports a verdict that the no-fit rule
   already decides, so the verdict is not affected. It is recorded, not judged.
2. **Place of the informational note.** The report contract has a separate "Informational
   notes:" line under the word table. The model put the note as the last bullet of the "Notes:"
   list, with the label "Informational notes:". The content agrees with the contract: R1.12,
   quoted span, the dictionary verbs, no finding ID, and the use stays permitted.
3. **Two dictionary verbs.** The note names both alternatives of the rejected `delete` entry
   (ERASE and REMOVE), not only one verb.
4. **Skills loaded.** The subagent loaded the `ste100-review` skill and also the `ste100-rewrite`
   skill, because the review skill uses sections of the rewrite skill by reference.

### R.5 Report (verbatim)

The saved file `sample.ste100-review.md` (the input of the rewrite run):

````text
========== ASD-STE100 Review Report ==========

Text reviewed: /tmp/ste100-p170.vWnJo3/proj/sample.md
Passages: 1 procedural, 1 descriptive; safety instructions: no
Validation: complete

1. Summary
   Words: 32 permitted, 7 rejected, 0 unresolved word-table rows (39 rows; see section 2)
   Rules: 38 kept, 6 broken, 9 not applicable of 53
   Recommendations: 8 followed, 0 not followed of 8

2. Word Table

Segmentation: Passage 1 = "Description" (descriptive, 2 sentences; sentence 2 contains one semicolon, 3 clauses). Passage 2 = "Procedure" (procedural, 3 numbered work steps). Sentence word counts per R8.4–R8.7: P1-S1 = 11; P1-S2a = 10; P1-S2b = 9; P2-step1 = 13; P2-step2 = 7; P2-step3 = 28 ("ten seconds" counted as one word, number + unit, R8.6).

| Base form | Part of speech | Meaning in text | Occurrences | Entry | Source | Verdict | Rule | Finding |
|---|---|---|---|---|---|---|---|---|
| webhook | noun | callback mechanism of the service | 4 | no entry | no entry | permitted | R1.5 (cat. 19); also R1.6, R1.8 | — |
| service | noun | the webhook service (software service) | 2 | no noun entry (only a rejected verb entry exists) | STE100:9 (verb entry) | permitted | R1.5 (no entry for this part of speech; use fits technical noun category 19, computer science/ICT) | — |
| remove | verb | take entries away from the queue | 1 ("removes") | REMOVE approved | STE100:9 | permitted | R1.1, R1.4 (REMOVES) | — |
| old | adjective | entries no longer needed | 1 | old rejected | STE100:9 | rejected | R1.1 | W-001 |
| entry | noun | a record in the queue | 1 ("entries") | ENTRY approved | STE100:9 | permitted | R1.1 | — |
| queue | noun | ordered set of pending entries | 2 (1 standalone, 1 in "queue file") | no entry | no entry | permitted | R1.5 (cat. 19) | — |
| every | determiner | each | 1 ("every hour") | every rejected | STE100:9 | rejected | R1.1 | W-002 |
| hour | noun | unit of time | 1 | no entry | no entry | permitted | R1.5 (cat. 9; "hour (h)" is a listed category-9 example) | — |
| configuration | noun (modifier) | the settings of the file | 1 (in "configuration file") | configuration approved TN (TN7) | STE100:9 | permitted | R1.5 (cat. 7) | — |
| file | noun | a data file | 2 | file approved TN (TN3, TN19); a rejected verb entry exists but is not used | STE100:9 | permitted | R1.5, R1.6 (cat. 19) | — |
| read | verb (past participle) | the server reads the file | 1 | READ approved | STE100:9 | permitted | R1.1, R1.4 (READ) | — (passive construction cited under R3.6) |
| by | preposition (agent marker) | agent of the passive | 1 | BY approved prep; entry meaning is "Mathematical function word" only | STE100:9 | rejected (different meaning) | R1.3 | W-003 |
| server | noun | the machine that runs the service / reads the file | 2 (1 standalone, 1 in "server rack") | no entry | no entry | permitted | R1.5 (cat. 19) | — |
| startup | noun | the start phase | 1 ("at startup") | no entry | no entry | permitted | R1.5 (cat. 19) | — |
| contain | verb | hold in the file | 1 ("contains") | CONTAIN approved | STE100:9 | permitted | R1.1, R1.4 (CONTAINS) | — |
| address | noun | the network address of the webhook | 1 (in "webhook address") | no entry | no entry | permitted | R1.5 (cat. 19) | — |
| retry | noun (modifier) | an attempt to send again | 1 (in "retry limit") | no entry | no entry | permitted | R1.5 (cat. 19) | — |
| limit | noun | a specified maximum quantity | 1 | LIMIT approved | STE100:9 | permitted | R1.1 | — |
| approach | verb | move near | 1 ("Approach") | approach rejected verb (alternative GO NEAR); approach approved TV (cat. TV3) — category does not fit this context (see W-004) | STE100:9 | rejected | R1.1 | W-004 |
| rack | noun | equipment frame | 1 (in "server rack") | no entry | no entry | permitted | R1.5 (cat. 19; part of multi-word noun "server rack") | — |
| make sure | verb phrase | verify | 1 | MAKE SURE approved | STE100:9 | permitted | R1.1 | — (GR-1: "that" present) |
| power | noun (modifier) | electrical power | 1 (in "power cable") | power approved TN (TN7); a rejected verb entry exists but is not used | STE100:9 | permitted | R1.5 (cat. 7) | — |
| cable | noun | an electrical cable | 1 | cable approved TN (TN1) | STE100:9 | permitted | R1.5 (cat. 1) | — |
| connect | verb (past participle as adjective) | the connected condition of the cable | 1 ("connected") | CONNECT approved | STE100:9 | permitted | R1.1, R1.4 (CONNECTED), R3.3 | — |
| test | verb (imperative) | operate the webhook to check it | 1 ("Test the webhook") | test rejected verb (approved use is noun only) | STE100:9 | rejected | R1.1 | W-005 |
| command | noun | a CLI command | 1 | no entry | no entry | permitted | R1.5 (cat. 19) | — |
| below | adverb | positioned after the text | 1 ("the command below") | below rejected adv (alternatives FOLLOW, THESE); BELOW approved prep (physical position) not applicable — no prepositional object | STE100:9 | rejected | R1.1 | W-006 |
| within | preposition | inside a time limit | 1 ("within ten seconds") | within rejected | STE100:9 | rejected | R1.1 | W-007 |
| send | verb | cause to go | 1 | SEND approved | STE100:9 | permitted | R1.1 | — |
| message | noun | a data message | 1 | no entry | no entry | permitted | R1.5 (cat. 19) | — |
| ten | number | quantity | 1 | no entry | no entry | permitted | R1.5 (cat. 9); counts as one word (R8.6) | — |
| second | noun (unit) | unit of time | 1 ("ten seconds") | no entry | no entry | permitted | R1.5 (cat. 9; "second (s)" is a listed category-9 example) | — |
| push | verb | apply force to the button | 1 | PUSH approved | STE100:9 | permitted | R1.1 | — (entry usage note: "Use this word together with a preposition or an adverb to show direction"; the text has no direction word — observation only, not a finding) |
| test | noun (modifier) | testing | 1 (in "test button") | TEST approved noun | STE100:9 | permitted | R1.1, R1.5 (part of multi-word noun "test button"; cf. cat. 10 "NEXT button", cat. 1) | — |
| button | noun | a pushbutton | 1 | no entry | no entry | permitted | R1.5 (cat. 1 design items / cat. 10) | — |
| panel | noun | a control panel | 1 | no entry | no entry | permitted | R1.5 (cat. 19; cf. STE example "REMOVE THE INDICATOR FROM THE PANEL") | — |
| delete | verb | erase | 1 | delete approved TV (cat. TV2, computer processes and applications); a rejected dictionary verb entry exists (alternatives ERASE, REMOVE) | STE100:9 | permitted (technical verb; TV2 meaning and category fit the computing use, so it takes precedence over the rejected dictionary entry) | R1.12 | — (informational note below) |
| start | verb | begin | 1 | START approved | STE100:9 | permitted | R1.1 | — |
| again | adverb | one more occurrence | 1 | AGAIN approved | STE100:9 | permitted | R1.1 | — |

   Function words: 15 confirmed in batch (the ×15, a, it, and ×2, if, on, at, from, with, that, you, not, be [is], do [does], after). Rejected function words are shown as rows: every (W-002), within (W-007). "by" has an approved entry but a rejected use (different meaning): W-003.
   Notes:
   - Untouchables excluded from the word scan and sentence counts: the title and section headings ("Webhook Service", "Description", "Procedure" — titles/headings, R8.6) and the code block "sudo systemctl restart webhookd" (quoted CLI command, R8.6). List item numbers "1." "2." "3." are list markers.
   - Technical-word entries with another type: none matched. Rejected technical-word entries: none.
   - Rejected dictionary entries for parts of speech not used in the text (no effect on verdicts): service (verb), file (verb), power (verb). The rejected delete (verb) entry is superseded by the approved TV2 fit (see W-004 analysis pattern and the informational note).
   - "service" (noun): the vocabulary holds only a rejected verb entry; handled as "no entry for this part of speech" per the review method. The verdict rests on the category-19 description ("technological concepts, systems, or components in this subject field"); the reasoning is shown here so a human can override it.
   - Informational notes: R1.12 — "delete the queue file" — the approved dictionary verbs ERASE and REMOVE (alternatives of the rejected DELETE entry; e.g., "ERASE THE FLIGHT DATA FROM THE SYSTEM") give the same instruction just as accurately. The technical-verb use stays permitted; a rewrite does not change the word because of this note. No finding ID.

3. Rule Matrix

| Rule ID | Name (from rules_overview) | Verdict | Evidence or reason | Findings |
|---|---|---|---|---|
| R1.1 | Use words that are: Approved in the dictionary / Technical nouns / Technical verbs | broken | 6 rejected dictionary uses (old, every, within, approach, test as verb, below as adverb); all other words are approved, technical nouns, or one technical verb (delete) | W-001, W-002, W-004, W-005, W-006, W-007 |
| R1.2 | Use approved words from the dictionary only as the specified part of speech | kept | No approved word used as a part of speech other than its listed one. "test" as verb has its own rejected verb entry (cited R1.1); noun modifiers in "test button"/"retry limit" are parts of multi-word nouns (R2.1) | — |
| R1.3 | Use approved words only with their approved meanings | broken | "by" used as passive-agent marker; the approved entry gives only the mathematical meaning | W-003 |
| R1.4 | Use only the approved forms of verbs and adjectives | kept | All inflected forms match entry spellings: removes (REMOVES), contains (CONTAINS), connected (CONNECTED), read (READ), does (DOES), is (IS) | — |
| R1.5 | You can use words that you can include in a technical noun category | kept | Technical nouns fit categories: webhook, service, server, rack, queue, startup, address, retry, command, message, panel, button, ten, hour, second (cat. 19/9); power, configuration (cat. 7); cable (cat. 1); test button (cat. 10/1) | — |
| R1.6 | Use a word that is not approved in the dictionary, only when it is a technical noun or part of a technical noun | kept | All no-entry words are used only as technical nouns or noun modifiers (see R1.5 row) | — |
| R1.7 | Do not use words that are technical nouns as verbs | kept | 0 technical nouns used as verbs (all technical nouns appear only as nouns or noun modifiers) | — |
| R1.8 | Use technical nouns that are approved in your company, industry, or subject field | kept | Technical nouns are standard computing/subject-field terms for this text (webhook, server, queue, command, message). Company-glossary approval cannot be verified from the text | — |
| R1.9 | When you must select a technical noun, use one which is short and easy to understand | kept | All technical nouns are short; longest = 2 words (webhook service, server rack, power cable, configuration file, webhook address, retry limit, queue file, test button) | — |
| R1.10 | Do not use regional, slang, or jargon words as technical nouns | kept | 0 regional, slang, or jargon words among the technical nouns | — |
| R1.11 | Do not use different technical nouns for the same item | kept | No confirmed case of two technical nouns for one item. Open question on "webhook service" / "the webhook" / "the service": see Unresolved Issues | — |
| R1.12 | You can use verbs that you can include in a technical verb category | kept | "delete" is a permitted technical verb (category 2, computer processes and applications; meaning fits). No other technical verbs ("approach" TV3 category does not fit this context → W-004). See informational note (ERASE/REMOVE) | — |
| R1.13 | Do not use technical verbs as nouns | kept | 0 technical verbs used as nouns ("delete" appears only as a verb) | — |
| R1.14 | Use American English spelling unless other official directives tell you differently | kept | 0 non-American spellings; all words use the dictionary spellings | — |
| R2.1 | Write multi-word nouns of no more than three words | kept | All multi-word nouns are 2 words; longest = 2 words | — |
| R2.2 | When a technical noun has more than three words, write it in full... | not applicable | The text has no technical noun longer than three words | — |
| R3.1 | Only use the verb forms that are given in the dictionary | kept | All verb forms used are given: removes, contains, connected, read, does, is (spellings verified). The rejected verbs (approach, test) are vocabulary violations (R1.1), not form violations | — |
| R3.2 | Use only these verb forms and tenses of verbs... | kept | Only imperative, simple present, and past participle as adjective are used. The one passive construction is cited under R3.6, the specific voice rule | — |
| R3.3 | Use the past participle form as an adjective | kept | "the power cable is connected" — past participle shows the condition of the cable (R3.3: this is not passive voice) | — |
| R3.4 | Do not use auxiliary verbs to make complex verb constructions | kept | 0 have/has + past-participle constructions in 5 sentences | — |
| R3.5 | Use the -ing form of a verb only as a technical noun or as a modifier in a technical noun | kept | 0 -ing verb forms in the text | — |
| R3.6 | Use the active voice. In descriptive writing, you can use the passive voice only when the agent is unknown | broken | 1 passive in descriptive writing with a known, stated agent ("by the server") | R-001 |
| R3.7 | Use an approved verb to describe an action, not a noun or other parts of speech | kept | Actions described with verbs (removes, delete, start, push, send); no perform/make + action-noun constructions | — |
| R4.1 | Write short and clear sentences | kept | All sentences are clear, direct, non-abstract; procedures use the imperative; each descriptive sentence has one topic. The single length violation (step 3) is cited under R5.1, the specific 20-word rule | — |
| R4.2 | Do not omit words or use contractions to make your sentences shorter | kept | 0 contractions in 5 sentences; no omitted words; "make sure that" keeps the conjunction | — |
| R4.3 | Use a vertical list for complex texts | kept | The procedure uses a vertical numbered list for its three work steps | — |
| R4.4 | Use connecting words and connecting phrases to connect sentences that contain related topics | kept | The two descriptive sentences address distinct aspects (periodic queue maintenance; the configuration file); no logical chain requiring an approved connecting word was found | — |
| R4.5 | When applicable, use an article (the, a, an) or a demonstrative adjective (this, these) before a noun or a multi-word noun | kept | Articles present before specific nouns ("the queue", "the configuration file", "a message"); generic plural correctly has no article ("old entries") | — |
| R5.1 | Write short sentences. Use a maximum of 20 words in each sentence | broken | Procedural maximum = 28 words (step 3) > 20; average = 16 (13, 7, 28) | R-002 |
| R5.2 | Write only one instruction in each sentence unless two or more actions occur at the same time | broken | Steps 1 and 3 each join two sequential instructions with "and"; the actions do not occur at the same time (cf. the rule's non-STE example, which is split into two work steps) | R-003, R-004 |
| R5.3 | Write instructions in the imperative (command) form | kept | All three work steps use the imperative form ("Approach...", "Test...", "delete... and start...") | — |
| R5.4 | When there is a condition that the reader must know about first, start the instruction with a descriptive statement... | kept | Step 3 places the condition first and divides it from the command with a comma: "If the webhook does not send a message..., delete..." | — |
| R5.5 | Write notes only to give information, not instructions | not applicable | The text contains no notes | — |
| R6.1 | Give information gradually | kept | Each descriptive sentence has one subject (the webhook service; the configuration file); information is given gradually | — |
| R6.2 | Use key words and key phrases to give your text a logical structure | kept | Logical structure via title and headings "Description"/"Procedure"; key term "webhook service" in the title and first descriptive sentence | — |
| R6.3 | Write short sentences. Use a maximum of 25 words in each sentence | kept | Descriptive maximum = 11 words (S1), average = 10 (11, 10, 9) ≤ 25 | — |
| R6.4 | Use paragraphs to show related information | kept | Descriptive text is grouped in one paragraph under "Description"; procedure steps are numbered | — |
| R6.5 | Make sure that each paragraph has only one topic | kept | The Description paragraph has one topic (the webhook service); both sentences add information on that topic (cf. the R6.5 example where one topic spans five sentences) | — |
| R6.6 | Make sure that no paragraph has more than six sentences | kept | Longest paragraph has 2 sentences ≤ 6 | — |
| R7.1 | Use an applicable word (for example, warning or caution) to identify the level of risk | not applicable | No safety instructions in the text (no WARNING/CAUTION/NOTE) | — |
| R7.2 | Start a safety instruction with a clear and accurate command or condition | not applicable | No safety instructions in the text | — |
| R7.3 | Give an explanation to show the risk or possible result | not applicable | No safety instructions in the text | — |
| R8.1 | You can use all standard English punctuation marks but not the semicolon (;) | broken | 1 semicolon in 5 sentences | R-005 |
| R8.2 | Use hyphens (-) to connect words that are directly related | kept | 0 phrasal modifiers before nouns needing a hyphen; all multi-word nouns are simple noun+noun compounds (e.g., "power cable", "server rack") | — |
| R8.3 | You can use parentheses (for references, item numbers, work steps, abbreviations, singular and plural forms, explanations, alternatives) | not applicable | The text contains no parentheses | — |
| R8.4 | In a vertical list, a colon (:) has the same effect on word count as a period and shows the end of a sentence | not applicable | The vertical list has no lead-in sentence with a colon | — |
| R8.5 | When you put text in parentheses, it counts as one word in that sentence | not applicable | No text in parentheses | — |
| R8.6 | Count each of these elements as one word: numbers, numbers with units, abbreviations, alphanumeric identifiers, quoted text, titles/headings/labels, proper nouns | kept | Applied in counting: "ten seconds" (number + unit) = 1 word in the step-3 count; the code block (quoted CLI command) excluded as quoted text; headings treated as titles | — |
| R8.7 | Hyphenated words count as one word | not applicable | The text contains no hyphenated words | — |
| R9.1 | Use a different sentence construction to write a sentence when a word-for-word replacement is not sufficient | kept | No word-for-word patchwork in the text; the fixes required by the findings involve restructuring and are described per finding | — |
| R9.2 | Use each approved word correctly | kept | No word finding cites R9.2; all approved words are used within their approved meanings (word table). See the word-table note on PUSH (usage note) | — |
| R9.3 | When you use two words together, do not make phrasal verbs | kept | 0 phrasal verbs; "make sure" and "remove ... from" are dictionary-approved constructions (MAKE SURE, REMOVE entries) | — |
| R9.4 | When you select terminology or wording, always use a consistent style | kept | No synonym rotation found ("removes ... entries" and "delete the queue file" are different actions on different objects). Open naming question — see Unresolved Issues | — |

4. General Recommendations

| Recommendation ID | Name | Verdict | Evidence or reason | Findings |
|---|---|---|---|---|
| GR-1 | The conjunction that | followed | "make sure that the power cable is connected" uses the conjunction "that" (cf. the GR-1 example "Make sure that the valve is open") | — |
| GR-2 | The preposition with | followed | "with the command" uses "with" as means/instrument, one of the approved meaning classes; no ambiguity found | — |
| GR-3 | How to use pronouns | followed | "it" is the dictionary-approved pronoun IT; its antecedent "the configuration file" is clear (sentence topic). Note: the antecedent sits in the same sentence because of the semicolon cited under R8.1 | — |
| GR-4 | The pronoun this | followed | No bare "this" in the text (no occasion) | — |
| GR-5 | False friends | followed | No false friends found | — |
| GR-6 | Latin abbreviations | followed | No Latin abbreviations (e.g., i.e., etc.) in the text | — |
| GR-7 | Inclusive language | followed | Gender-neutral language throughout ("you"; no he/she/man/woman) | — |
| GR-8 | Possessive form | followed | No possessive apostrophe forms in the text (no occasion) | — |

5. Findings

[W-001] R1.1 — "removes old entries from the queue" — Passage 1 (Description), sentence 1
  Reason: "old" is a rejected dictionary adjective (STE100:9). No technical-noun justification applies (used as an adjective, not as a noun).
  Fix or alternatives: The entry's alternatives: REMAINING, USED, EXPIRED (examples: "REMOVE THE REMAINING SEALANT", "DRAIN THE USED OIL INTO A CONTAINER", "MAKE SURE THAT THE SHELF LIFE OF THE MATERIAL IS NOT EXPIRED"). Choose the alternative that matches the intended meaning of the entries; do not invent one.

[W-002] R1.1 — "every hour" — Passage 1 (Description), sentence 1
  Reason: "every" is a rejected dictionary adjective/determiner (STE100:9).
  Fix or alternatives: The entry's alternatives: ALL, EACH, INTERVAL (examples: "REMOVE ALL SAFETY PINS BEFORE FLIGHT", "SET THE BTRY SWITCH TO 'ON' EACH TIME", "DO AN INSPECTION AT INTERVALS OF 20 000 FLIGHT HOURS"). For a periodic action, EACH or INTERVAL fits the entry's examples.

[W-003] R1.3 — "is read by the server" — Passage 1 (Description), sentence 2
  Reason: "by" is an approved dictionary preposition, but the entry gives only the mathematical meaning ("DIVIDE THE VALUE BY TWO", "INCREASE THE TEMPERATURE BY 10 DEGREES"). The text uses it as a passive-agent marker, a different meaning.
  Fix or alternatives: Rewrite the sentence in the active voice (the same fix as finding R-001 under R3.6); the agentive "by" then disappears. Do not use "by" outside the approved meaning.

[W-004] R1.1 — "Approach the server rack" — Passage 2 (Procedure), step 1
  Reason: "approach" has a rejected dictionary verb entry (STE100:9). An approved technical-verb entry also exists (category TV3), but category 3 covers instructions and information for applicable subject fields (engineering/science, medical, civil-military, navigation, automotive/railway, energy/oil/gas); the navigation use of "approach" (paired with descend, land, take off, taxi) does not fit this use — a person going near a server rack in a computing text. Per the precedence rules, when the technical entry's category or context does not fit, the rejected dictionary entry decides; R1.12 also requires an approved dictionary verb when it gives the instruction just as accurately, and GO NEAR does.
  Fix or alternatives: GO NEAR (the entry's alternative; example: "IF IT IS NECESSARY TO GO NEAR THE ENGINE EXHAUST, USE EAR PROTECTION").

[W-005] R1.1 — "Test the webhook" — Passage 2 (Procedure), step 2
  Reason: "test" is used as a verb; the dictionary approves "test" as a noun only ("the procedure where an object or system is operated to make sure that its performance and/or function is correct") and holds a rejected verb entry.
  Fix or alternatives: The entry's alternative: TEST (noun) — use the noun construction, per the entry's example "DO A FUNCTIONAL TEST OF THE SOFTWARE" (non-STE: "Functionally test the software"). DO is an approved verb.

[W-006] R1.1 — "the command below" — Passage 2 (Procedure), step 2
  Reason: "below" is used as an adverb (postmodifier of "command"); the dictionary holds a rejected adverb entry whose non-STE example is exactly this pattern ("Obey the safety precautions below:"). The approved preposition BELOW ("in (or to) a position farther down than something") does not apply — there is no prepositional object here.
  Fix or alternatives: The entry's alternatives: FOLLOW ("OBEY THE SAFETY PRECAUTIONS THAT FOLLOW:") or THESE ("OBEY THESE SAFETY PRECAUTIONS:"). Restructure, e.g., "with the command that follows" or a demonstrative + noun construction.

[W-007] R1.1 — "within ten seconds" — Passage 2 (Procedure), step 3
  Reason: "within" is a rejected dictionary preposition (STE100:9).
  Fix or alternatives: The entry's alternatives: IN; IN ... OR LESS ("LIGHT L4 COMES ON IN 5 SECONDS OR LESS"); IN LESS THAN ("MAKE SURE THAT THE WARNING LIGHT COMES ON IN LESS THAN 3 SECONDS"). The entry's non-STE examples are exactly "within 3/5 seconds" patterns; for this time limit, IN LESS THAN or IN ... OR LESS fits.

[R-001] R3.6 — "The configuration file is read by the server at startup" — Passage 1 (Description), sentence 2
  Reason: Passive voice in descriptive writing. R3.6 permits the passive in descriptive writing only when the agent is unknown; here the agent is known and stated ("by the server").
  Fix or alternatives: Convert to active voice with "the server" as the subject. The word "by" in this span is separately cited under W-003 (R1.3).

[R-002] R5.1 — "If the webhook does not send a message within ten seconds after you push the test button on the panel, delete the queue file and start the service again." — Passage 2 (Procedure), step 3
  Reason: 28 words (with "ten seconds" counted as one word per R8.6) exceeds the 20-word maximum for procedural sentences.
  Fix or alternatives: Split the sentence, for example by separating the condition from the two actions; each resulting sentence must stay within 20 words. (See also R-004: the two coordinated actions are two instructions.)

[R-003] R5.2 — "Approach the server rack and make sure that the power cable is connected." — Passage 2 (Procedure), step 1
  Reason: Two instructions in one sentence; the two actions (go to the rack; verify the power cable) do not occur at the same time. R5.2 permits multiple instructions only when actions occur at the same time; the rule's non-STE example is structurally identical ("Set the TEST switch to the middle position and release the SHORT-CIRCUIT TEST switch.") and is split into two work steps.
  Fix or alternatives: Split into two work steps, one instruction per sentence.

[R-004] R5.2 — "delete the queue file and start the service again" — Passage 2 (Procedure), step 3
  Reason: Two sequential instructions (delete the queue file; start the service) joined with "and" in one sentence; the actions are not simultaneous and have different objects.
  Fix or alternatives: Split into two work steps or instructions.

[R-005] R8.1 — "at startup; it contains" — Passage 1 (Description), sentence 2
  Reason: The semicolon is not permitted in STE (1 semicolon in 5 sentences).
  Fix or alternatives: Write two sentences: replace the semicolon with a period and begin the next sentence ("It contains the webhook address and the retry limit."). The antecedent of "it" remains clear (see GR-3).

6. Unresolved Issues
   - Naming consistency (R1.11 / R9.4, no finding raised): the text names the system "Webhook Service" (title) and "the webhook service" (Description), then uses "the webhook" (steps 2–3) and "the service" (step 3). A human must confirm whether "the webhook" and "the service" denote the same item as "webhook service" (then R1.11/R9.4 apply: one item, one name) or different items (the webhook endpoint that sends messages vs. the service process that is started — then the naming is acceptable but the text should make the distinction unambiguous).
   - Documented judgment (no human decision required to proceed, listed for transparency): the verdict for "service" (noun) rests on the category-19 description because the vocabulary holds only a rejected verb entry for this word (see the word-table row and notes).
   - MCP failures: none. Validation is complete.
````

### R.6 Transcript — main session `/ste100-review sample.md`

Session `ses_d34be0475ffeWiI1L5lwKDXjRZ` (title "feat-26 Phase 170 ACC-012 /ste100-review
sample.md"), 2026-12-31 09:40:28 to 09:47:09. The first `[user]` block is the expanded command
template. The `[synthetic message]` is the subagent's final reply delivered to the main session.
The last `[user]` turn is the save confirmation.

**[user]**

````text
Review text against ASD-STE100 Issue 9 with the method of the `ste100-review` skill. This command does not change the text. My input: sample.md

Follow these steps in order:

1. **Parse my input.** It is inline text, or one or more file paths. A token that is the path of a readable file is a file path; all other input is inline text. If the input is empty, ask me for the text or the file path(s), and stop until I reply. If it is not clear if the input is text or a path, ask me.
2. **Run the review.**
   - If the `ste100-review` subagent is installed, delegate the review to it with the task or subagent tool (`subagent_type: "ste100-review"`). In the prompt, give the inline text verbatim, or the file path(s). For more than one file, ask for one report for each file.
   - If the subagent is not installed, load the `ste100-review` skill and do its review method in this session, with direct MCP tool calls.
   - If neither the subagent nor the skill is available, tell me that the review cannot run, and stop. Do not make up a review method or verdicts.
3. **Relay the report verbatim.** Show me the full report exactly as the subagent or the skill wrote it. Do not summarize, shorten, reorder, or comment on it. A later rewrite needs each finding ID and each quoted span.
4. **Offer to save the report.** After the report, ask me if I want to save it to a file. Propose a path (for a file target: next to the file, with the suffix `.ste100-review.md`). Write the file only after I confirm, and use the path that I confirm. If the file exists, ask before you overwrite it. If I do not confirm, do not write a file.

Do not rewrite or edit the reviewed text. To change the text, I can run `/ste100-rewrite <file> --review-input <saved report>`.
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `shell` (completed):

````json
{"command": "test -f sample.md && test -r sample.md && echo \"readable file: $(wc -l < sample.md) lines, $(wc -c < sample.md) bytes\""}
````

output:

````text
readable file: 15 lines, 546 bytes
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
`sample.md` is a readable file path, so the review target is that file. The `ste100-review` subagent is installed, so the review is delegated to it.
````

tool call `subagent` (completed):

````json
{"agent": "ste100-review", "description": "STE100 review of sample.md", "prompt": "Run an ASD-STE100 Issue 9 conformance review of the file /tmp/ste100-p170.vWnJo3/proj/sample.md (read the raw file yourself). Produce the full review report exactly as your standard method writes it: verdict, per-rule findings with rule citations, each finding with a stable ID, and each quoted span verbatim from the source text. This is a read-only review: do not modify, rewrite, or save the reviewed text, and do not commit anything. Return the complete report in your final response so the caller can relay it verbatim."}
````

output:

````text
The subagent is working in the background (sessionID: ses_d34bde3baffeVaqe3MVMkcmYZE). You will receive a <background-result kind="subagent"> message when it goes idle, and again after each later round of work.
DO NOT sleep, poll, proactively check on its progress, or duplicate this subagent's work.
Work on non-overlapping tasks, or briefly tell the user what you launched and end your response.
To send it follow-ups or change its instructions while it runs, call subagent again with this sessionID.
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
The `ste100-review` subagent is now running the conformance review of `sample.md` in the background. I will relay its full report verbatim as soon as it completes, then ask whether you want it saved to `sample.ste100-review.md` next to the file.
````

_(session idle: outcome `succeeded`)_

**[synthetic message]**

````text
<background-result kind="subagent" sessionID="ses_d34bde3baffeVaqe3MVMkcmYZE" state="completed" description="STE100 review of sample.md">
All data is loaded and verified. Composing the full report now.

[... 190 lines trimmed: the review report body, byte-identical to the verbatim report in this section ...]
</background-result>
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `shell` (completed):

````json
{"command": "ls -la sample.ste100-review.md sample.md.ste100-review.md 2>&1; true"}
````

output:

````text
ls: cannot access 'sample.ste100-review.md': No such file or directory
ls: cannot access 'sample.md.ste100-review.md': No such file or directory
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
[... 190 lines trimmed: the review report body, byte-identical to the verbatim report in this section ...]

---

Do you want me to save this report to a file? I propose the path `/tmp/ste100-p170.vWnJo3/proj/sample.ste100-review.md` (next to `sample.md`; no file currently exists at that path). I will write it only if you confirm.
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
{"path": "/tmp/ste100-p170.vWnJo3/proj/sample.ste100-review.md", "content": "========== ASD-STE100 Review Report ==========\n\nText reviewed: /tmp/ste100-p170.vWnJo3/proj/sample.md\nPassages: 1 procedural, 1 descriptive; safety instructions: no\nValidation: complete\n\n1. Summary\n   Words: 32 permitted, 7 rejected, 0 unresolved word-table rows (39 rows; see section 2)\n   Rules: 38 kept, 6 broken, 9 not applicable of 53\n   Recommendations: 8 followed, 0 not followed of 8\n\n2. Word Table\n\nSegmentation: Passage 1 = \"Description\" (descriptive, 2 sentences; sentence 2 contains one semicolon, 3 clauses). Passage 2 = \"Procedure\" (procedural, 3 numbered work steps). Sentence word counts per R8.4–R8.7: P1-S1 = 11; P1-S2a = 10; P1-S2b = 9; P2-step1 = 13; P2-step2 = 7; P2-step3 = 28 (\"ten seconds\" counted as one word, number + unit, R8.6).\n\n| Base form | Part of speech | Meaning in text | Occurrences | Entry | Source | Verdict | Rule | Finding |\n|---|---|---|---|---|---|---|---|---|\n| webhook | noun | callback mechanism of the service | 4 | no entry | no entry | permitted | R1.5 (cat. 19); also R1.6, R1.8 | — |\n| service | noun | the webhook service (software service) | 2 | no noun entry (only a rejected verb entry exists) | STE100:9 (verb entry) | permitted | R1.5 (no entry for this part of speech; use fits technical noun category 19, computer science/ICT) | — |\n| remove | verb | take entries away from the queue | 1 (\"removes\") | REMOVE approved | STE100:9 | permitt
[... input trimmed: 26983 more characters ...]
````

output:

````text
Created file successfully: sample.ste100-review.md
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `shell` (completed):

````json
{"command": "wc -lc sample.ste100-review.md && head -n 5 sample.ste100-review.md && tail -n 1 sample.ste100-review.md"}
````

output:

````text
  190 28180 sample.ste100-review.md
========== ASD-STE100 Review Report ==========

Text reviewed: /tmp/ste100-p170.vWnJo3/proj/sample.md
Passages: 1 procedural, 1 descriptive; safety instructions: no
Validation: complete
   - MCP failures: none. Validation is complete.
````

**[assistant]** (agent `build`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
The report is saved to `/tmp/ste100-p170.vWnJo3/proj/sample.ste100-review.md` (190 lines, verified complete from the report header through the final "Unresolved Issues" section). `sample.md` was not modified.

For a later rewrite, you can run `/ste100-rewrite sample.md --review-input sample.ste100-review.md`.
````

_(session idle: outcome `succeeded`)_


### R.7 Transcript — subagent child session

Session `ses_d34bde3baffeVaqe3MVMkcmYZE`, agent `ste100-review`, 2026-12-31 09:40:37 to 09:45:41.
The subagent called the MCP tools through OpenCode's `execute` code-mode tool
(`tools.asdste100.*`): `rules_overview` (rules and recommendations), `rules_examples` (R1.5,
R1.12, and rule text), `word_find_many` (3 batches), `word_fuzzy`/`word_synonym`, and more
`rules_examples` calls.

**[user]**

````text
You are a subagent spawned by another session.
Run an ASD-STE100 Issue 9 conformance review of the file /tmp/ste100-p170.vWnJo3/proj/sample.md (read the raw file yourself). Produce the full review report exactly as your standard method writes it: verdict, per-rule findings with rule citations, each finding with a stable ID, and each quoted span verbatim from the source text. This is a read-only review: do not modify, rewrite, or save the reviewed text, and do not commit anything. Return the complete report in your final response so the caller can relay it verbatim.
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

This skill does **not** rewrite the text. It reads the text, calls the MCP
tools, and writes a report. To change the text, use the `ste100-rewrite`
[... 327 more lines trimmed: tool output ...]
````

tool call `skill` (completed):

````json
{"id": "ste100-rewrite"}
````

output:

````text
<skill_content name="ste100-rewrite">
# Skill: ste100-rewrite

# ASD-STE100 Simplified Technical English — Rewriting Guide

Write technical text with the rules of ASD-STE100. This is the controlled
language that aerospace and defense manufacturers use for maintenance
documentation so that a tired reader who is not a native English speaker will
not misread an instruction. The rules remove typical AI-writing signals as
a side effect: long sentences, synonym rotation, hedges, filler clauses, and
decorative adjectives.

[... 789 more lines trimmed: tool output ...]
````

tool call `read` (completed):

````json
{"path": "/tmp/ste100-p170.vWnJo3/proj/sample.md"}
````

output:

````text
Read file /tmp/ste100-p170.vWnJo3/proj/sample.md, lines 1-15
1: # Webhook service
2: 
3: ## Description
4: 
5: The webhook service removes old entries from the queue every hour. The configuration file is read by the server at startup; it contains the webhook address and the retry limit.
6: 
7: ## Procedure
8: 
9: 1. Approach the server rack and make sure that the power cable is connected.
10: 2. Test the webhook with the command below.
11: 3. If the webhook does not send a message within ten seconds after you push the test button on the panel, delete the queue file and start the service again.
12: 
13: ```
14: sudo systemctl restart webhookd
15: ```
````

**[assistant]** (agent `ste100-review`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `execute` (completed):

````json
{"code": "const res = await search({ namespace: \"asdste100\", limit: 50 });\nreturn res;"}
````

output:

````text
{"items":[{"path":"tools.asdste100.rules_by_category","description":"\nSearch for rules in the ruleset by exact category name (case-insensitive).\n\nUse `rules_toc` first if you do not know the exact category names.\n\nParameters\n----------\ncategory:\n    The category name to search for, e.g. ``\"Technical nouns\"``.\n\nReturns\n-------\nlist[Rule]\n    A (possibly empty) list of matching rules.\n","signature":"tools.asdste100.rules_by_category({\n  /** The exact category name to search for, e.g. 'Technical nouns'. @minLength 1 @maxLength 200 */\n  category: string,\n}): Promise<{\n  result: Array<{\n      type_: \"unknown\" | \"rule\" | \"recommendation\" | \"information\",\n      id_: string,\n      ref: string,\n      section: string,\n      category: string,\n      name: string,\n      summary: string,\n      contents?: Array<{\n          type_: \"unknown\" | \"text\" | \"heading\" | \"note\" | \"comment\" | \"example\" | \"ste_example\" | \"nonste_example\" | \"not_recommended\" | \"technical_nouns\" | \"technical_verbs\",\n          data: string,\n          /** @default null */\n          rule_id?: string | null,\n        }>,\n    }>,\n}>"},{"path":"tools.asdste100.rules_by_section","description":"\nSearch for rules in the ruleset by exact section name (case-insensitive).\n\nUse `rules_toc` first if you do not know the exact section names.\n\nParameters\n----------\nsection:\n    The section name to search for, e.g. ``\"Words\"``.\n\nReturns\n-------\nlist[Rule]\n    A (possibly empty) list of matching rules.\n","signature":"tools.asdste100.rules_by_section({\n  /** The exact section name to search for, e.g. 'Words'. @minLength 1 @maxLength 200 */\n  section: string,\n}): Promise<{\n  result: Array<{\n      type_: \"unknown\" | \"rule\" | \"recommendation\" | \"information\",\n      id_: string,\n      ref: string,\n      section: string,\n      category: string,\n      name: string,\n      summary: string,\n      contents?: Array<{\n          type_: \"unkno
[... 26264 more characters trimmed: tool output ...]
````

**[assistant]** (agent `ste100-review`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

tool call `execute` (completed):

````json
{"code": "const rules = await tools[\"asdste100\"].rules_overview({ type_: \"rule\", brief: false });\nconst recs = await tools[\"asdste100\"].rules_overview({ type_: \"recommendation\" });\nreturn { rules: rules.result, recs: recs.result };"}
````

output:

````text
{"rules":[{"id_":"R1.1","type_":"rule","section":"Words","category":"Which words can you use?","name":"Use words that are:  \n - Approved in the dictionary  \n - Technical nouns  \n - Technical verbs.","summary":"Simplified Technical English (STE) has a controlled dictionary (part 2) that gives the words most frequently used in technical writing. You can also use words that are not in the dictionary if you can include them in the specified categories of technical nouns and technical verbs.","example_count":1,"note_count":2,"text_count":2,"has_technical_nouns":false,"has_technical_verbs":false},{"id_":"R1.2","type_":"rule","section":"Words","category":"Part of speech","name":"Use approved words from the dictionary only as the specified part of speech.","summary":"In the dictionary, each approved word has a specified part of speech. When you use an approved word, make sure that you use it only as the specified part of speech.","example_count":13,"note_count":2,"text_count":6,"has_technical_nouns":false,"has_technical_verbs":false},{"id_":"R1.3","type_":"rule","section":"Words","category":"Approved meaning","name":"Use approved words only with their approved meanings.","summary":"Each approved word in the dictionary has a specified approved meaning. Some of these words can have more restricted meanings compared with their meanings in standard English. Always use the approved words only with their approved meanings.","example_count":4,"note_count":0,"text_count":3,"has_technical_nouns":false,"has_technical_verbs":false},{"id_":"R1.4","type_":"rule","section":"Words","category":"Forms of verbs and adjectives","name":"Use only the approved forms of verbs and adjectives.","summary":"The dictionary gives each approved verb together with its approved forms. The dictionary also gives the approved adjectives in their base form, together with their comparative and superlative forms in parentheses where applicable.","example_count":4,"note_count":0,"text_count":4,"has_technical_
[... 26190 more characters trimmed: tool output ...]
````

**[assistant]** (agent `ste100-review`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
Rule set loaded: 53 rules, 8 recommendations (GR-1–GR-8 after removing the GR-0 introduction). Now loading the technical noun and technical verb categories.
````

tool call `execute` (completed):

````json
{"code": "const r15 = await tools[\"asdste100\"].rules_examples({ id_: \"R1.5\", max_results: 100, offset: 0 });\nconst r112 = await tools[\"asdste100\"].rules_examples({ id_: \"R1.12\", max_results: 100, offset: 0 });\nreturn {\n  R15: { total: r15.total, truncated: r15.truncated, results: r15.results },\n  R112: { total: r112.total, truncated: r112.truncated, results: r112.results },\n};"}
````

output:

````text
{"R15":{"total":49,"truncated":false,"results":[{"type_":"text","data":"The dictionary does not include technical nouns because there are too many, and each subject field uses different technical nouns for their texts.","rule_id":"R1.5"},{"type_":"text","data":"You can find many of these technical nouns in your company glossary or terminology database. STE gives you a list of categories, with examples, to help you:  \n - Select technical nouns to put in your company glossary or terminology database.  \n - Use technical nouns correctly.","rule_id":"R1.5"},{"type_":"text","data":"You can use technical nouns in a procedural and descriptive writing if you can include them in or more of these twenty-two categories.","rule_id":"R1.5"},{"type_":"text","data":"1. Official parts information  \n Terms that refer to all design items. For example, technical nouns included in illustrated parts catalogs or engineering drawings.","rule_id":"R1.5"},{"type_":"technical_nouns","data":"bolt, cable, clip, conductor, contact, engine, ferry tank, filter, hatch, hazard lights, indicator, light, logo, oil seal, prelubricated seal, pipe, propeller, retractor link, screw, switch, transceiver","rule_id":"R1.5"},{"type_":"text","data":"2. Vehicles and machines, and locations on them  \n Terms that refer to all types of vehicles and machines, and the locations that are part of these units.","rule_id":"R1.5"},{"type_":"technical_nouns","data":"aircraft, aircraft carrier, airframe, bicycle, cabin, car, cargo compartment, cargo hold, cockpit, deck, engine room, fuselage, helicopter, galley, lifeboat, overhead panel, ship, submarine, tank, train, truck, wing, wing root","rule_id":"R1.5"},{"type_":"text","data":"3. Tools and support equipment, their parts, and locations on them  \n Terms that refer to all types of tools, support equipment, their parts, and locations that are part of these items.","rule_id":"R1.5"},{"type_":"technical_nouns","data":"access ladder, blade, brush, cap, chock, clamp, cov
[... 21380 more characters trimmed: tool output ...]
````

**[assistant]** (agent `ste100-review`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
I've loaded the rule data and categories. Next, I'll run a vocabulary scan on all candidate words (base forms, multi-word phrases first, up to 25 per call).
````

tool call `execute` (completed):

````json
{"code": "const res = await tools[\"asdste100\"].word_find_many({\n  terms: [\"webhook service\", \"server rack\", \"power cable\", \"configuration file\", \"webhook address\", \"retry limit\", \"queue file\", \"test button\", \"make sure\", \"webhook\", \"service\", \"remove\", \"old\", \"entry\", \"queue\", \"hour\", \"configuration\", \"file\", \"read\", \"server\", \"startup\", \"contain\", \"address\", \"retry\", \"limit\"],\n});\nreturn res.result;"}
````

output:

````text
[{"term":"webhook service","results":[]},{"term":"server rack","results":[]},{"term":"power cable","results":[]},{"term":"configuration file","results":[]},{"term":"webhook address","results":[]},{"term":"retry limit","results":[]},{"term":"queue file","results":[]},{"term":"test button","results":[]},{"term":"make sure","results":[{"name":"MAKE SURE","status":"approved","type_":"v","meanings":[{"value":"To verify and/or do the necessary steps","ste_example":["MAKE SURE THAT NO LEAK DETECTION FLUID GOES INTO THE OXYGEN SYSTEM."],"nonste_example":[],"note":null}],"spellings":[],"alternatives":[],"source":"STE100:9","category":"0","ste_example":[],"nonste_example":[],"note":null}]},{"term":"webhook","results":[]},{"term":"service","results":[{"name":"service","status":"rejected","type_":"v","meanings":[],"spellings":[],"alternatives":[{"name":"SERVICING","status":"approved","type_":"n","meanings":[],"spellings":[],"alternatives":[],"source":"STE100:9","category":"0","ste_example":["DO THE SERVICING OF THE FIRE EXTINGUISHERS."],"nonste_example":["Service the fire extinguishers."],"note":null}],"source":"STE100:9","category":"0","ste_example":[],"nonste_example":[],"note":null}]},{"term":"remove","results":[{"name":"REMOVE","status":"approved","type_":"v","meanings":[{"value":"To take or move something away from its initial position","ste_example":["REMOVE THE INDICATOR FROM THE PANEL."],"nonste_example":[],"note":null}],"spellings":["REMOVES","REMOVED","REMOVED"],"alternatives":[],"source":"STE100:9","category":"0","ste_example":[],"nonste_example":[],"note":null}]},{"term":"old","results":[{"name":"old","status":"rejected","type_":"adj","meanings":[],"spellings":[],"alternatives":[{"name":"REMAINING","status":"approved","type_":"adj","meanings":[],"spellings":[],"alternatives":[],"source":"STE100:9","category":"0","ste_example":["REMOVE THE REMAINING SEALANT."],"nonste_example":["Remove the old sealant."],"note":null},{"name":"USED","status":"approved","type_":"adj","
[... 3518 more characters trimmed: tool output ...]
````

**[assistant]** (agent `ste100-review`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
I need to investigate this further. Let me check the details. First batch scan complete. Notable findings: `old` = rejected adjective; `service` = rejected verb only (no noun entry); `file`/`configuration` = approved technical nouns (TN); `hour`/`address`/`retry`/`queue`/`server`/`webhook`/`startup` = no entries. Continuing the scan.
````

tool call `execute` (completed):

````json
{"code": "const res = await tools[\"asdste100\"].word_find_many({\n  terms: [\"approach\", \"rack\", \"power\", \"cable\", \"connect\", \"test\", \"command\", \"below\", \"send\", \"message\", \"push\", \"button\", \"panel\", \"delete\", \"start\", \"again\", \"ten\", \"sure\", \"the\", \"a\", \"an\", \"it\", \"and\", \"if\", \"on\"],\n});\nreturn res.result;"}
````

output:

````text
[{"term":"approach","results":[{"name":"approach","status":"rejected","type_":"v","meanings":[],"spellings":[],"alternatives":[{"name":"GO NEAR","status":"approved","type_":"v","meanings":[],"spellings":[],"alternatives":[],"source":"STE100:9","category":"0","ste_example":["IF IT IS NECESSARY TO GO NEAR THE ENGINE EXHAUST, USE EAR PROTECTION."],"nonste_example":["If it is necessary to approach the engine exhaust, use ear protection."],"note":null}],"source":"STE100:9","category":"0","ste_example":[],"nonste_example":[],"note":null},{"name":"approach","status":"approved","type_":"TV","meanings":[],"spellings":[],"alternatives":[],"source":"STE100:9","category":"TV3","ste_example":[],"nonste_example":[],"note":{"value":"See 'STE100:9' (TV3).","words":[],"ste_example":null,"nonste_example":null}}]},{"term":"rack","results":[]},{"term":"power","results":[{"name":"power","status":"rejected","type_":"v","meanings":[],"spellings":[],"alternatives":[{"name":"SUPPLY","status":"approved","type_":"v","meanings":[],"spellings":[],"alternatives":[],"source":"STE100:9","category":"0","ste_example":["THE BATTERY SUPPLIES POWER TO THE CIRCUITS."],"nonste_example":["The battery powers the circuits."],"note":null}],"source":"STE100:9","category":"0","ste_example":[],"nonste_example":[],"note":null},{"name":"power","status":"approved","type_":"TN","meanings":[],"spellings":[],"alternatives":[],"source":"STE100:9","category":"TN7","ste_example":[],"nonste_example":[],"note":{"value":"See 'STE100:9' (TN7).","words":[],"ste_example":null,"nonste_example":null}}]},{"term":"cable","results":[{"name":"cable","status":"approved","type_":"TN","meanings":[],"spellings":[],"alternatives":[],"source":"STE100:9","category":"TN1","ste_example":[],"nonste_example":[],"note":{"value":"See 'STE100:9' (TN1).","words":[],"ste_example":null,"nonste_example":null}}]},{"term":"connect","results":[{"name":"CONNECT","status":"approved","type_":"v","meanings":[{"value":"To come together or cause to come toge
[... 9967 more characters trimmed: tool output ...]
````

**[assistant]** (agent `ste100-review`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
I need to look into this further. Let me check the details. The second batch is complete. Main findings: `approach` = rejected verb (alternative: GO NEAR) + approved TV3 entry (category fit is needed); `test` = rejected verb (alternative: TEST noun); `below` = rejected adverb (alternatives: FOLLOW, THESE); `delete` = rejected verb + approved TV2 entry (computer-related context — priority applies). Next is the third batch (function words) and follow-up lookups.
````

tool call `execute` (completed):

````json
{"code": "const res = await tools[\"asdste100\"].word_find_many({\n  terms: [\"at\", \"from\", \"with\", \"by\", \"that\", \"every\", \"you\", \"not\", \"be\", \"do\", \"after\", \"within\"],\n});\nconst synService = await tools[\"asdste100\"].word_synonym({ term: \"service\" });\nconst fuzzyStartup = await tools[\"asdste100\"].word_fuzzy({ term: \"startup\" });\nconst fuzzyRetry = await tools[\"asdste100\"].word_fuzzy({ term: \"retry\" });\nreturn {\n  batch: res.result,\n  serviceSynonyms: synService.result.map(e => ({ name: e.name, status: e.status, type: e.type_, source: e.source, category: e.category })),\n  startupFuzzy: fuzzyStartup.result.map(e => ({ name: e.name, status: e.status, type: e.type_, source: e.source })),\n  retryFuzzy: fuzzyRetry.result.map(e => ({ name: e.name, status: e.status, type: e.type_, source: e.source })),\n};"}
````

output:

````text
{"batch":[{"term":"at","results":[{"name":"AT","status":"approved","type_":"prep","meanings":[{"value":"Function word that shows the location, position, direction, or time that something occurs","ste_example":["DISCONNECT THE HOSE AT THE PITOT HEAD.","AT APPROXIMATELY 300 KNOTS, THE LIGHT COMES ON.","WITH THE NOSEWHEEL AT 30 DEG. TO THE CENTER LINE, SET THE LEVER TO “UP.”"],"nonste_example":[],"note":null}],"spellings":[],"alternatives":[],"source":"STE100:9","category":"0","ste_example":[],"nonste_example":[],"note":null}]},{"term":"from","results":[{"name":"FROM","status":"approved","type_":"prep","meanings":[{"value":"Function word that shows a point of departure for movement, time, distance, action, or separation","ste_example":["REMOVE THE PROTECTIVE COVER FROM THE NEW ASSEMBLY."],"nonste_example":[],"note":null}],"spellings":[],"alternatives":[],"source":"STE100:9","category":"0","ste_example":[],"nonste_example":[],"note":null}]},{"term":"with","results":[{"name":"WITH","status":"approved","type_":"prep","meanings":[{"value":"Function word that shows association or relationship, help or sharing, a means or instrument","ste_example":["ALIGN THE MARK WITH THE LONGITUDINAL AXIS.","ATTACH THE FLANGE (10) WITH THE FOUR BOLTS (15).","REMOVE THE VALVE (2) WITH THE EXTRACTOR."],"nonste_example":[],"note":null}],"spellings":[],"alternatives":[],"source":"STE100:9","category":"0","ste_example":[],"nonste_example":[],"note":{"value":"Refer to section 9, GR-2.","words":[],"ste_example":null,"nonste_example":null}}]},{"term":"by","results":[{"name":"BY","status":"approved","type_":"prep","meanings":[{"value":"Mathematical function word","ste_example":["DIVIDE THE VALUE BY TWO.","INCREASE THE TEMPERATURE BY 10 DEGREES."],"nonste_example":[],"note":null}],"spellings":[],"alternatives":[],"source":"STE100:9","category":"0","ste_example":[],"nonste_example":[],"note":null}]},{"term":"that","results":[{"name":"THAT","status":"approved","type_":"conj","meanings":[{"value":"Func
[... 6808 more characters trimmed: tool output ...]
````

**[assistant]** (agent `ste100-review`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
I need to investigate this further. Let me check the details. In the third batch, two more rejected function words were found: `every` (rejected, alternatives: ALL/EACH/INTERVAL) and `within` (rejected, alternatives: IN / IN...OR LESS / IN LESS THAN). Also, `by` only has an approved entry for the mathematical meaning. Next, to finalize the verdict, I'll retrieve the full text of the rules that require judgment (R4.1, R4.4, R5.2, R6.1, R6.5).
````

tool call `execute` (completed):

````json
{"code": "const ids = [\"R4.1\", \"R4.4\", \"R5.2\", \"R6.1\", \"R6.5\"];\nconst out = {};\nfor (const id of ids) {\n  const r = await tools[\"asdste100\"].rules_examples({ id_: id, max_results: 100, offset: 0 });\n  out[id] = { total: r.total, truncated: r.truncated, items: (r.results || []).map(i => `[${i.type_}] ${i.data}`) };\n}\nreturn out;"}
````

output:

````text
{"R4.1":{"total":21,"truncated":false,"items":["[text] In _procedures_, give short and clear instructions directly to the reader (imperative form).","[heading] # Example:","[nonste_example] To remove the cover assembly (9), first remove the four screws (10) that attach the cover (11) to the housing (12), and then, after taking the cover (11) off the housing (12), remove the preformed packing (13) and throw it away.","[ste_example] Remove the cover assembly (9) as follows:  \n A. Remove the four screws (10) that attach the cover (11) to the housing (12).  \n B. Remove the cover (11) from the housing (12).  \n C. Remove and discard the preformed packing (13).","[text] In a _descriptive text_, make sure that each sentence has only one topic (subject or idea) and does not contain the imperative form. Then, in the sentences that follow, gradually give information about that topic.","[heading] # Example:","[nonste_example] The side stay assembly has two folding toggles hinged together and attached with hinges between the main gear strut and the side stay bracket.","[comment] (This sentence contains more than one topic. To make this information clearer, you can write a new sentence for each topic.)","[ste_example] **The side stay assembly** has two folding toggles. **The folding toggles** are attached together with hinges. **These folding toggles** are also attached with hinges between the main gear strut and the side stay bracket.","[comment] (The new text has three sentences, and each sentence has its topic. Refer to the underlined text for the specified subjects in each sentence.)","[text] _For the two types of writing_, always make sure that your text is not abstract. Make sure that it clearly shows how to do a task or how a system operates. Be accurate. Do not give information that is not accurate or can have different meanings.","[heading] # Examples:","[nonste_example] No leaks are permitted.","[comment] (This sentence does not tell the reader about the action.)","[
[... 8104 more characters trimmed: tool output ...]
````

**[assistant]** (agent `ste100-review`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
The full rule text is now clear. R5.2's example confirms that sentences combining two sequential actions with "and" must be split (the non-STE example is structurally identical to Step 1). Next, I'll retrieve the full text of the recommendations in order to determine the recommendations section.
````

tool call `execute` (completed):

````json
{"code": "const ids = [\"GR-1\", \"GR-2\", \"GR-3\", \"GR-4\", \"GR-5\", \"GR-6\", \"GR-7\", \"GR-8\"];\nconst out = {};\nfor (const id of ids) {\n  const r = await tools[\"asdste100\"].rules_examples({ id_: id, max_results: 100, offset: 0 });\n  out[id] = { total: r.total, truncated: r.truncated, items: (r.results || []).map(i => `[${i.type_}] ${i.data}`) };\n}\nreturn out;"}
````

output:

````text
{"GR-1":{"total":9,"truncated":false,"items":["[text] Native English speakers frequently do not use **that** when they speak, and this style also occurs in writing. But this conjunction helps the reader understand where the end of the main clause and the start of the subordinate clause is. Thus, use the conjunction **that** as much as possible to prevent ambiguity.","[text] This conjunction also helps with translation because, in many other languages, it is not possible to omit the equivalent word.","[heading] # Examples:","[not_recommended] Make sure the valve is open.","[ste_example] Make sure **that** the valve is open.","[not_recommended] The manufacturer recommends you prepare the mixture in an area with good airflow.","[ste_example] The manufacturer recommends **that** you prepare the mixture in an area with good airflow.","[not_recommended] The gauge shows the reservoir is full.","[ste_example] The gauge shows **that** the reservoir is full."]},"GR-2":{"total":14,"truncated":false,"items":["[text] In some sentences, this word can cause ambiguity. For example, the sentence: **Install the panel with the green fasteners** can have different meanings:  \n - Install the panel that has green fasteners.  \n - Install the panel together with the green fasteners.  \n - Use the green fasteners to install the panel.","[text] Usually, the context of the sentence will give the reader sufficient information to know which meaning is correct.","[text] But when you use the word **with**, read your sentence again. Make sure that your sentence does not cause ambiguity, that there are no errors, and that the meaning of the sentence does not change.","[heading] # Examples:","[not_recommended] Lift the aircraft at the maximum takeoff weight with passengers.","[ste_example] Lift the aircraft at the maximum takeoff weight (passenger weight included).","[text] The context (or experience) tells you that you will not ask the passengers to help you lift the aircraft. Because the sentenc
[... 5361 more characters trimmed: tool output ...]
````

**[assistant]** (agent `ste100-review`, model `vllm-jmp-sys1/qwen4-35b-a3b-fp8`)

[reasoning omitted]

````text
All data is loaded and verified. Composing the full report now.

[... 190 lines trimmed: the review report body, byte-identical to the verbatim report in this section ...]
````

_(session idle: outcome `succeeded`)_


### R.8 Model turns and cost

Cost and tokens as reported by the OpenCode session export (`info.cost`, `info.tokens`):

| Session | Assistant messages | Input tokens | Output tokens | Reasoning tokens | Cost |
|---|---|---|---|---|---|
| Main `ses_d34be0475ffeWiI1L5lwKDXjRZ` (command, relay, save) | 8 | 197206 | 16109 | 2852 | 0.0292 |
| Subagent `ses_d34bde3baffeVaqe3MVMkcmYZE` (review) | 10 | 757097 | 9456 | 94473 | 0.1277 |
| Total review run | 18 | 954303 | 25565 | 97325 | 0.1569 |
