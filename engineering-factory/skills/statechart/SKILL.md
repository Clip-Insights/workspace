---
name: statechart
description: "Check a TLA+ model with TLC or a Lean 4 proof and draw it as Mermaid: shortest bug paths for TLA+, and plain-English lemma graphs, proof trees, gaps, failing steps, native code, and custom axioms for Lean 4."
---

# Statechart

Draw how a TLA+ system moves between states, or how a Lean 4 proof works, in the user's words. You run the real checker and draw the charts by hand (or with a small script you write) from its output.

Work in a scratch folder outside the repository. If the checker cannot be installed or run, say so. A chart drawn from reading a spec or proof is a sketch, not a check, and must be labelled "unchecked".

## TLA+ models

### Tools

TLC needs Java and `tla2tools.jar` (from the TLA+ project's releases). Ask before installing anything.

```sh
java -cp <path>/tla2tools.jar tlc2.TLC -workers 1 -config SPEC.cfg -dump dot,actionlabels graph.dot SPEC.tla
```

`-workers 1` keeps counterexamples shortest and repeatable. `graph.dot` holds every state and step.

### Write the spec

- Write each rule the user agrees to as an `INVARIANT` (or a temporal `PROPERTY`). Add any variable a rule needs, and never weaken a rule to make it hold.
- Write `Next` as a disjunction of named actions, such as `PressPlay \/ PressStop`, so each step has a name.
- A state with no step out counts as deadlock. For a valid end state add an action such as `Done == phase \in {"paid","failed"} /\ UNCHANGED vars`.
- Keep constants small, or add a `CONSTRAINT`, so the state space is finite.

### Check

1. Run TLC on the config as written and save the output.
2. For each broken rule, copy the numbered trace. To find further breaks, remove that rule from the config and rerun until no rule breaks. List any rule you could not check.

### Draw

Follow [references/drawing.md](references/drawing.md).

### Hand off

Give each chart, its Mermaid text, and the command to regenerate. Add one line per bug: the rule, the user's sentence for it, and the numbered path. State what the model leaves out and which steps you hid.

When the model describes code, replay each bug path against the real code as a test or live repro, one step per action. If the bug does not occur, treat the model as wrong until you prove otherwise.

## Lean 4 proofs

### Check

Use the Lean version the project pins (`lean-toolchain`). Work on a copy of the Lake package so build folders stay out of the checkout.

```sh
lake env lean FILE.lean
```

Then, in a scratch file that imports the theorem, run `#print axioms THEOREM`.

A clean result has no errors, no `sorry`, no open goals, and uses at most `propext`, `Classical.choice`, and `Quot.sound`. Report as a finding: `sorryAx`, a failing step, an open goal, `native_decide` or `Lean.ofReduceBool`, and any custom axiom. A chart explains a proof. It does not replace this check.

### Draw

- **Lemma graph** (`flowchart TD`): the theorem and the lemmas it depends on. Arrows mean "uses". Lead each box with a plain sentence, then the short name. Mark unproven paths with thick arrows. Find dependencies by reading the proof terms (`#print NAME`) and source.
- **Proof tree** (optional): one box per case or block with its claim, new assumptions, lemmas used, and outcome: proven, gap (`sorry`), failing step, open goal, or depends on a gap.

Never hide the target theorem, a gap, a failing step, a custom axiom, a native computation, or anything resting on one. Say how many clean helper lemmas you hid. Because the graph is hand-built, say that the edges are not machine-verified. `#print axioms` is the authoritative list.

## Show the chart

Show charts as `mermaid` code blocks. Render them to images only when asked or when too large to read as text, with whatever Mermaid renderer is available. Do not send private models to an online renderer without permission.
