# Eval

**You own the experiment design. Plan, blind, run, synthesize.** Scale the design to the change. Skip full evals for mechanical fixes and use only the controls that can change the merge decision.

**Blinding rules that are never waived.**

- No `eval`, `test`, `judge`, `experiment`, `rubric`, `score`, `compare`, `benchmark`, `candidate` or `arena` in any experiment-specific directory, file or prompt the candidate sees. Keep ordinary project files and existing tests intact.
- The candidate prompt looks like an organic user request. State the goal, not the meta.
- No chain-eliciting cues. Do not ask the candidate to list which skills, principles or files it applied. Ask for design notes generally and grade chain-following from code shape, not self-report.
- Sanitize directory and slug names. Use project-shaped names a user might pick.
- Do not tell the candidate other candidates exist.
- The judge may know it is judging but sees outputs by sanitized label only, never by model name.
- When comparing two variants, one judge scores both sets in a single pass on one scale, blind to which set each output came from. For pairwise judging, swap A/B order across two passes (count order flips as ties) to cancel position bias, and check whether winners are simply longer (verbosity bias).

**Steps.**

1. **Frame and preregister.** Freeze the variants, tasks, grading checks, exclusion rule and promotion threshold before running. Pair the variant against an unmodified control arm on identical task and model cells. Add a negative-control task when the edit could over-trigger or bloat unrelated work. For multi-part edits, run an ablation (minimal subset or leave-one-out) so dead clauses do not ride along. Define deterministic behavioral checks first. Write a 3 to 6 criterion rubric only for subjective dimensions a judge must score, and hold both back from candidates.
2. **Set up sanitized environments.** Give each candidate its own working directory with the variant in place. Plant any context an organic task would have, such as a project skeleton and the skills the candidate would naturally read.
3. **Write organic prompts.** Use what a user would type, with no leakage of what is measured. Pilot the baseline once to rule out ceiling or floor effects before scaling up.
4. **Run the candidates** per `skills/arena/SKILL.md`, in parallel if the host supports it, across different models where available. Each works in its own directory with the same prompt per task and model cell. Run at least two independent trials per cell when random variation could flip the verdict, report the spread or pass rate over all trials, and call gaps inside the noise inconclusive. Each candidate needs a fresh context. If the host cannot provide one, report the eval as blocked.
5. **Grade deterministically first, then use one blinded judge** that is independent of the variant's author, preferably a different model family, or a human. Skip the judge when deterministic checks decide the outcome. The judge sees sanitized labels and the subjective rubric only.
6. **Verify adherence and contamination from transcripts or activity logs, not self-report.** Read only the logs of your own runs, never other projects' sessions, which would expose private work. Confirm treatment opened the variant and control never read sibling variants, git history or other runs. Grade chain-following from the files actually read plus output shape. When there are dropouts or non-adherence, report totals over all assigned runs before any per-protocol slice. If no logs exist, say adherence is unverified.
7. **Read every candidate output yourself** end to end and compare with the judge's verdict. Disagreement means a model is biased or the rubric is ambiguous. When output quality is human-read prose or judgment, include blinded baseline and variant pairs so the operator can judge directly. Then synthesize.

**Reply.** Give the variant under test, checks and rubric, per-candidate notes, the judge's verdict if run, blinded pairs when prose or judgment matters, your synthesis, and a recommendation to promote, trim or reject the variant.
