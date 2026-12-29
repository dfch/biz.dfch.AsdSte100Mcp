---
description: Review inline text or one or more files against ASD-STE100 Issue 9 and report what conforms, what does not, and why. Read-only.
---

Review text against ASD-STE100 Issue 9 with the method of the `ste100-review` skill. This command does not change the text. My input: $ARGUMENTS

Follow these steps in order:

1. **Parse my input.** It is inline text, or one or more file paths. A token that is the path of a readable file is a file path; all other input is inline text. If the input is empty, ask me for the text or the file path(s), and stop until I reply. If it is not clear if the input is text or a path, ask me.
2. **Run the review.**
   - If the `ste100-review` subagent is installed, delegate the review to it with the task tool (`subagent_type: "ste100-review"`). In the prompt, give the inline text verbatim, or the file path(s). For more than one file, ask for one report for each file.
   - If the subagent is not installed, load the `ste100-review` skill and do its review method in this session, with direct MCP tool calls.
   - If neither the subagent nor the skill is available, tell me that the review cannot run, and stop. Do not make up a review method or verdicts.
3. **Relay the report verbatim.** Show me the full report exactly as the subagent or the skill wrote it. Do not summarize, shorten, reorder, or comment on it. A later rewrite needs each finding ID and each quoted span.
4. **Offer to save the report.** After the report, ask me if I want to save it to a file. Propose a path (for a file target: next to the file, with the suffix `.ste100-review.md`). Write the file only after I confirm, and use the path that I confirm. If the file exists, ask before you overwrite it. If I do not confirm, do not write a file.

Do not rewrite or edit the reviewed text. To change the text, I can run `/ste100-rewrite`, for example with `--review-input <path>` and the saved report.
