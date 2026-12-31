---
name: swarm
description: "Split a job into independent work items or competing attempts, run them (in parallel when possible), and return one report. Use for 'swarm this', parallel coverage, races, gauntlets, and exploration."
---

# Swarm

Make a checklist with one entry per phase (Frame, Fan out, Aggregate, Report) before you start.

## Phase A: Frame

1. State the done predicate and the artifact or report to return.
2. Choose the shape. Partition into slices, race N attempts on identical briefs, or mix both. For a race or mixed shape, declare `first pass`, `rank all`, or `best-of` before starting.
3. Choose the workers: helper agents, separate sessions, or people. For a comparison between models or tools, name each arm up front. With no helpers at all, work the slices yourself one at a time from the same written briefs.
4. Give each worker that writes its own output location (separate worktree or directory). When workers verify or measure commits, each brief names the exact commit SHAs. A measurement brief also names the method (sample count, what one sample is, order). The worker records both in its result.

## Phase B: Fan out

Start all workers, in parallel if you can. Every brief stands alone: the goal, scope, exact slice or race arm, how to verify, and what to report. A worker sees none of your conversation. Reports use `PASS`, `ISSUES`, or `BLOCKED` with evidence. A worker that can prove a defect reports `ISSUES` and lists every issue it can prove, not only the first.

Workers do not publish, push, merge, deploy, or write to external systems. If one drops out, continue with the rest and note it.

## Phase C: Aggregate

Read the finished results. Discard a result that does not record the SHAs and method its brief names, and rerun that worker once. After a second miss, record a gap. A gap does not count as a pass. For coverage, every required slice needs a result. For a race, apply the selection rule you declared. Do not paste raw worker output.

## Phase D: Report

Return one report with a result table, one line per issue, gaps or dropouts, and the race rule if used.
