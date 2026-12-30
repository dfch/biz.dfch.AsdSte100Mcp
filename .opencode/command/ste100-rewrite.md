---
description: Rewrite inline text or a file to ASD-STE100 Issue 9 (strict by default; --pragmatic; --review-input <path>), with a diff and confirmation before any write-back.
---

Rewrite text to ASD-STE100 Issue 9 with the `ste100-rewrite` skill. My input: $ARGUMENTS

Follow these steps in order:

1. **Parse my input.** It contains the target and optional flags:
   - The target is inline text, or one file path. A token that is the path of a readable file is the file target; all other input is inline text. If there is no target, ask me for the text or the file path, and stop until I reply.
   - `--pragmatic` selects pragmatic mode.
   - `--review-input <path>` gives a review of the target as input: a `ste100-review` report or a free-form review from another agent. If I point to a review earlier in this conversation, use that review in the same way.
2. **Check the flags.** If I give `--pragmatic` together with a review (`--review-input`, or a review from this conversation), stop with an error. Tell me why: review input needs strict mode, because each finding must be re-checked with the MCP vocabulary and rule data and cited with rule IDs. Do not choose a mode for me. If the review file cannot be read, tell me and stop.
3. **Select the mode.** Strict mode is the default. This deliberately overrides the skill's "when in doubt, use pragmatic mode" rule, because I asked for ASD-STE100 explicitly when I started this command. Use pragmatic mode only when I give `--pragmatic`.
4. **Run the rewrite in this session.** Load the `ste100-rewrite` skill and do its procedure here, with direct MCP tool calls. Do not delegate to the `ste100-rewrite` subagent: it is read-only and cannot write back. If the skill is not available, tell me and stop.
5. **With review input**, follow the skill's review-input procedure. The review is evidence, not authority: re-check each finding against the current text and the MCP data before you act on it. Give a disposition table with one row for each finding ID: fixed, kept-with-reason, not reproducible, or deferred to human. Then give the usual rewrite output and self-check.
6. **Give the result.**
   - Inline text: show the skill's output in chat. Do not write a file.
   - File target: show the skill's output and a unified diff of the file inline in chat. Then ask me if you can write the change to the file. Write the file only after I confirm. Before I confirm, do not write a file of any kind (the target, a scratch file, or a proposal file, in the project or outside it). If I do not confirm, do not change the file.

After the result, tell me that I can run `/ste100-review` on the rewritten text to check it.
