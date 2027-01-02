---
description: Rewrite inline text or a file to ASD-STE100 Issue 9 (strict by default; --pragmatic; --review-input <path>; --annotate issues|full|off). Writes <name>.ste100-rewrite.md and <name>.ste100-rewrite-annotated.md; never changes the source.
---

Rewrite text to ASD-STE100 Issue 9 with the `ste100-rewrite` skill. My input: $ARGUMENTS

Follow these steps in order:

1. **Parse my input.** It contains the target and optional flags:
   - The target is inline text, or one file path. A token that is the path of a readable file is the file target; all other input is inline text. If there is no target, ask me for the text or the file path, and stop until I reply.
   - `--pragmatic` selects pragmatic mode.
   - `--review-input <path>` gives a review of the target as input: a `ste100-review` report or a free-form review from another agent. If I point to a review earlier in this conversation, use that review in the same way.
   - `--annotate issues|full|off` selects the annotation mode of the rewritten annotation (see the `ste100-review` skill's "Annotation Modes"). The default is `issues`. Any other value is an error: tell me the permitted values and stop.
2. **Check the flags.** If I give `--pragmatic` together with a review (`--review-input`, or a review from this conversation), stop with an error. Tell me why: review input needs strict mode, because each finding must be re-checked with the MCP vocabulary and rule data and cited with rule IDs. Do not choose a mode for me. If the review file cannot be read, tell me and stop. With `--pragmatic`, `--annotate` has no effect: tell me that pragmatic mode makes no annotation.
3. **Select the mode.** Strict mode is the default. This deliberately overrides the skill's "when in doubt, use pragmatic mode" rule, because I asked for ASD-STE100 explicitly when I started this command. Use pragmatic mode only when I give `--pragmatic`.
4. **Run the rewrite in this session.** Load the `ste100-rewrite` skill and do its procedure here, with direct MCP tool calls. Do not delegate to the `ste100-rewrite` subagent: it is read-only and cannot write files. If the skill is not available, tell me and stop. In strict mode, also load the `ste100-review` skill for the "Annotation Contract" of the rewritten annotation.
5. **With review input**, follow the skill's review-input procedure. The review is evidence, not authority: re-check each finding against the current text and the MCP data before you act on it. Give a disposition table with one row for each finding ID: fixed, kept-with-reason, not reproducible, or deferred to human. Then give the usual rewrite output and self-check.
6. **Give the result.**
   - Inline text: show the skill's output in chat, with the rewritten annotation after the report (strict mode, mode not `off`). Do not write a file.
   - File target `<dir>/<name>.<ext>`: show the skill's report and a unified diff from the source file to the rewritten text in chat. Then write the files of the skill's "Rewrite Output Files" next to the source: `<dir>/<name>.ste100-rewrite.md` (only the rewritten text) and, in strict mode with a mode that is not `off`, `<dir>/<name>.ste100-rewrite-annotated.md` (the rewritten annotation, verbatim). Write them without a question, because they are new files. If a file exists, ask me before you overwrite it, and write it only after I confirm. With `--pragmatic`, write only `<dir>/<name>.ste100-rewrite.md`. With `--annotate off` or `--pragmatic`, when `<dir>/<name>.ste100-rewrite-annotated.md` exists from an earlier run, do not change or delete it, but tell me that it is from an earlier run and can be out of date. Never change the source file. Do not write any other file. Then tell me the paths of the files that you wrote. Do not show the full annotation in chat.

After the result, tell me how to check it:
- strict mode, file target, annotation written: the annotation is a self-evaluation; check the result with `/ste100-review <dir>/<name>.ste100-rewrite.md --previous <dir>/<name>.ste100-rewrite-annotated.md`;
- file target without an annotation (pragmatic mode or `--annotate off`): `/ste100-review <dir>/<name>.ste100-rewrite.md`;
- inline text: the annotation (strict mode) is a self-evaluation; run `/ste100-review` on the rewritten text.
