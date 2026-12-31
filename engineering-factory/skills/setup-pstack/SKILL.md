---
name: setup-pstack
description: "Choose who or what fills each role (builder, judge, reviewers, parallel workers) and how much effort to spend, and record it in a small role sheet. Use for 'configure pstack', 'pstack budget', 'pick models for roles', or changing those choices."
---

# Setup pstack

Write a role sheet: a short Markdown file that says which available agent, model, or person fills each role. Everything works without it. It only saves repeating the choices.

## Steps

### 1. Find what is available

List what you can really use: the current session, other models or agent tools you can start, helper or parallel-agent features, and people who can review. Read model names and effort settings from the tool itself or ask the user. Never write an entry you have not confirmed exists. `current` always works and means the session doing the work.

### 2. Load the current sheet

Ask where the sheet should live, suggesting `.local/roles.md` in the factory or in the user's own config folder, not inside a product repository unless the user wants it shared. If it exists, treat its values as current choices and keep them unless the user changes them.

### 3. Budget, map, confirm

Ask for a budget, naming the current one:

- `large`: highest useful reasoning effort, three-member panels
- `medium`: one step lower, two or three members
- `small`: low effort, minimal panels, sequential work

Then show every role with its entry and ask whether to accept or change. Panel roles take a list, one run per entry, and need at least two entries, preferably from different model families or a mix of agent and person. Judges and reviewers must be fresh: never the session that wrote the work. Where no fresh reviewer exists, name a person.

### 4. Check

Read the sheet back against step 1: every entry is available, every panel has two or more members, no reviewer or judge is the author. Fix or flag each failure.

### 5. Write

```markdown
# pstack roles
# budget: medium
feature, refactoring: current
bug-fix: current
perf-issue: current
hillclimb: current
judgment and prose: current
arena runners: <entry>, <entry>
arena cross-judge: <fresh entry or person>
swarm workers: <entry>
interrogate reviewers: <fresh entry>, <fresh entry>
```

Write only to the agreed file. Show a diff and ask before replacing a different existing file. Do not edit global tool settings or instruction files.

### 6. Confirm and offer extras

Say where the sheet is and that a new session should be told to read it. If the project has no scripted way to drive the real app, offer once to create one ([create-verification-skill](../create-verification-skill/SKILL.md)). If it has no formal verification and has races, retries, or invariants worth proving, offer once ([create-formal-verification-skill](../create-formal-verification-skill/SKILL.md)). On no, move on.
