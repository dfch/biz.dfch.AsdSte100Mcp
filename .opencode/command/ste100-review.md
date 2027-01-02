---
description: Review inline text or one or more files against ASD-STE100 Issue 9 and report what conforms, what does not, and why, with an annotated text (--annotate issues|full|off; --previous <annotation>). Never changes the reviewed text.
---

Review text against ASD-STE100 Issue 9 with the method of the `ste100-review` skill. This command does not change the text. My input: $ARGUMENTS

Follow these steps in order:

1. **Parse my input.** It contains the target and optional flags:
   - The target is inline text, or one or more file paths. A token that is the path of a readable file is a file path; all other input is inline text. If there is no target, ask me for the text or the file path(s), and stop until I reply. If it is not clear if the input is text or a path, ask me.
   - `--annotate issues|full|off` selects the annotation mode (see the skill's "Annotation Modes"). The default is `issues`. Any other value is an error: tell me the permitted values and stop.
   - `--previous <path>` gives a previous annotation of the target (a `*.ste100-review-annotated.md` or a `*.ste100-rewrite-annotated.md`). If the file cannot be read, tell me and stop. With more than one file target, `--previous` is an error: tell me to review one file at a time.
2. **Run the review.**
   - If the `ste100-review` subagent is installed, delegate the review to it with the task or subagent tool (`subagent_type: "ste100-review"`). In the prompt, give the inline text verbatim, or the file path(s); the annotation mode; and the path of the previous annotation, if I gave one. For more than one file, ask for one report and one annotation for each file.
   - If the subagent is not installed, load the `ste100-review` skill and do its review method in this session, with direct MCP tool calls.
   - If neither the subagent nor the skill is available, tell me that the review cannot run, and stop. Do not make up a review method or verdicts.
3. **Relay the report verbatim.** Show me the full report exactly as the subagent or the skill wrote it. Do not summarize, shorten, reorder, or comment on it. A later rewrite needs each finding ID and each quoted span. For a file target, split the subagent's reply before each line `========== ASD-STE100 Review Report ==========` (one part for each file; its "Text reviewed:" line names the file), then split each part before the line `========== ASD-STE100 Annotated Text ==========`: the part before is the report, and the part from that line on is the annotation (keep the line; it is the first line of the annotation file). After the last annotation, the subagent can add one line for each file that it could not review: remove these lines from the annotation before you write it, and tell me about them in chat.
4. **Write the files (file target).** For each file target `<dir>/<name>.<ext>`, write the files of the skill's "Output Files" next to it:
   - `<dir>/<name>.ste100-review.md`: the report;
   - `<dir>/<name>.ste100-review-annotated.md`: the annotation, verbatim (not with `--annotate off`).

   With `--annotate off`, when `<dir>/<name>.ste100-review-annotated.md` exists from an earlier run, do not change or delete it, but tell me that it is from an earlier run and can be out of date.

   Write them without a question, because they are new files. If a file exists, ask me before you overwrite it, and write it only after I confirm. Never change the reviewed file. Then tell me the paths of the files that you wrote. Do not show the full annotation in chat; the report gives its block index.
5. **Inline text.** The report (with the annotated text in its section 3) stays in chat. Ask me if I want to save it to a file. Write a file only after I confirm, and use the path that I confirm. If the file exists, ask before you overwrite it.

Do not rewrite or edit the reviewed text. To change the text, I can run `/ste100-rewrite <file> --review-input <name>.ste100-review.md`. To check a rewritten file, I can run `/ste100-review <name>.ste100-rewrite.md --previous <name>.ste100-rewrite-annotated.md`.
