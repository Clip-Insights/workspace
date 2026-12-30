---
name: show-me-your-work
description: "Keep a reviewable decision trail for long-running or unattended work: a TSV log with one row per decision (what, why, evidence, result). Local by default; commit it when a reviewer needs the trail to trust the result. Use for autonomous or multi-phase runs, or work a human reviews after stepping away."
---

# Show me your work

Keep one canonical log.

## The format

A single TSV file, one row per decision. Cells stay on one line. Evidence is a pointer, not prose.

Start a new log with the header row from [references/decision-log-template.tsv](references/decision-log-template.tsv). Columns:

- **ts.** ISO 8601 UTC timestamp (`date -u +%Y-%m-%dT%H:%M:%SZ`).
- **phase.** Phase or workstream.
- **decision.** What was chosen or done, one line.
- **why.** The reason in plain words.
- **evidence.** A commit SHA, PR number, `file:line`, or artifact path.
- **result.** `tests green`, `reverted`, `pixel-diff 0`, `INCONCLUSIVE`, `open`.

Example (cells are tab-separated):

```
ts	phase	decision	why	evidence	result
2026-05-24T09:02:00Z	frame	counted the work first, about 100 components	wanted the size before a long run	commit 3a9f1c2	5 things to sort out first
2026-05-24T09:40:00Z	harness	screenshotted the old version before changing anything	compare old and new	baseline/	120 reference screenshots
2026-05-24T12:30:00Z	widget	threw out a helper's work, its screenshots were blank	checked the files, not the summary	worktree reset	reverted
```

## Logging a row

Write each entry the way you would tell a teammate. Plain words, concrete actions.

To append by hand or shell, first make each cell safe: replace tabs and newlines with spaces, and prefix a cell that starts with `=`, `+`, `-`, or `@` with a single quote so a spreadsheet does not run it as a formula. This matters for text taken from PR titles, filenames, or generated output. Write the header only when the file is empty, and always append, never overwrite. For example:

```sh
printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$phase" "$decision" "$why" "$evidence" "$result" >> decisions.tsv
```

Log decisions and checkpoints, not every action: a fork chosen, a unit completed with its verification result, a pivot or revert with its trigger, a blocker, a gate fixed. For loops, one row per iteration.

A run is one conversation, including its later turns. A pickup, a replacement agent, or a new chat starts a new run. When a run adds to a log that already has rows, its first row has phase `start`, and so does its first row after another run's `start` row, so read the last rows before appending. A `start` row names the `ts` range of the rows before it that this run did not write, and its evidence names this run. Use phase `start` for nothing else.

## Where it lives

By default the log is a working file, not committed: `decisions.tsv` in the work directory, or `.audit/<task-slug>.tsv` when several efforts run at once. Commit it only when a reviewer needs it to trust the result and the user agrees.

## Rules

- Append-only. A wrong call gets a new row that supersedes it. Never edit or delete history.
- Prefer evidence produced by rerunnable scripts over one-off checks.

## Audit the log before handing back

Walk this run's rows against what actually happened (transcript, command history, git log). This run's rows run from each of its `start` rows, or the first row if it created the log, to the next run's `start`.

- Every row maps to a real decision or action.
- Every evidence pointer resolves and shows what the row claims.
- A fork or abandoned approach that shaped the work but is missing gets added.

Correct by adding superseding rows, never by editing.

## Independent review of the trail

Before handing back, have a fresh reviewer read the log and the transcript or diff: a different model or tool where possible, or a person. Self-review is not a substitute. The reviewer flags, without redoing the work:

- Decisions with weak or absent evidence.
- Verification skipped or claimed without proof.
- Choices that look risky in hindsight.
- Gaps a casual skim would miss.

Every reply for a run with a trail ends with an "Attention" section. First line: `reviewed by <who>`, then each flag pointing to specific rows. "No flags" is valid. If no independent reviewer was available, write `not independently reviewed` and ask the user to review it.

## Reading the trail

Read top to bottom, follow the pointers, spot-check. `column -s$'\t' -t decisions.tsv` renders it in a terminal.
