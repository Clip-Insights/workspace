# Prompts worth copying

Swap in real paths and checks. Informal wording works. Start a session with "follow START.md" or name the skill file.

## Understand

- `read <thread>. restate the underlying issue in your own words, in plain english.`
- `sharpen this prompt before I send it: <prompt>`
- `reframe what I'm building: <description>`
- `investigate why <symptom>. give me what we know, what data you used, and your best hypotheses. don't change any code yet.`
- `explain how <subsystem> works, then why it broke recently.`
- `recall my work on <topic> from last week, then read <issue>.`
- `teach me why you implemented it this way and not <other way>. what did you trade off?`
- `take over this branch. read the decision log, find what's done, and continue. don't redo finished work.`

## Build

- Bug: `<symptom>. repro first, then fix and verify.`
- Bug in an app: `repro this with the verify-<app> skill. if it repros on main, fix it and show me proof.`
- Bug with a cheap test: `repro <bug> first. if there's a cheap test path, tdd it.`
- Feature: `add <behavior>. <current output> stays byte-identical. verify both.`
- Refactor: `move <code> into one module, zero behavior change. record the current output first and prove it's unchanged.`
- Perf: `<operation> takes <time> on <fixture>. trace it, fix the measured cause, show me before and after.`

## Design and plan

- `prototype a few options for <feature>. take screenshots for me to compare.`
- `we need <feature>. architect it first, answer open questions with prototypes. let me review before proceeding.`
- `run an arena for a second opinion on this approach.`
- `turn this design into a plan. small verifiable PRs, each with its own verification steps.`

## Review and ship

- `interrogate the whole branch, skeptically. don't change anything. no nitpicks unless it's a real bug.`
- `audit <dir> with no-prose. encode enforceable rules in code and lints, prune the rest by blinded ablation.`
- `formally verify that <property> holds in <module>, even when <steps> interleave or retry.`
- `swarm: check every package under <dir> with its check script. one worker per package. one report.`
- `prepare the PR: small ordered commits, evidence in the description. show it to me before publishing.`
- `get this PR green. ask before pushing.`

## Away and back

- `I'm stepping away. <goal> in a fresh worktree off <base>. done means <checks>. keep a decision log. don't push, merge, or deploy. repeat until done; if truly stuck after a few hours, stop and write up why.`
- `show me your work: what did you do overnight?` Read its Attention section first.
- `catch me up and list every decision waiting on me.`
- `reflect: capture what we learned so the next run doesn't repeat it.` Approve only edits that change a future decision.
